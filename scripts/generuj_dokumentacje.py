"""Generuje docs/API.md i docs/DATABASE_SPEC.md z kodu (audyt 2026-12-09).

Pisane recznie rozjechaly sie z kodem — nie znaly Zwrotow, Dekoracji ani Zadan
dodatkowych. Teraz zrodlem sa: `app.url_map` + docstringi i dekoratory tras
(API) oraz metadane modeli ORM + docstringi klas (baza). `tests/test_dokumentacja.py`
sprawdza, ze pliki w repo = wynik generatora, wiec nowa trasa / kolumna bez
uruchomienia skryptu = czerwony test.

    python scripts/generuj_dokumentacje.py          # zapisuje oba pliki
    python scripts/generuj_dokumentacje.py --check  # kod 1, gdy nieaktualne

Opis trasy / tabeli poprawia sie w docstringu, nie w wygenerowanym pliku.
Nie laczy sie z baza (create_app() jej nie dotyka).
"""
import ast
import inspect
import os
import sys
from pathlib import Path

KORZEN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KORZEN))

PLIK_API = KORZEN / 'docs' / 'API.md'
PLIK_BAZY = KORZEN / 'docs' / 'DATABASE_SPEC.md'

UWAGA = ('<!-- PLIK GENEROWANY: python scripts/generuj_dokumentacje.py — nie edytuj recznie; '
         'opisy pochodza z docstringow. -->')

DOSTEP = {
    'admin_required': 'admin',
    'leader_required': 'leader+',
    'magazyn_required': 'stanowisko+',
    'login_required': 'zalogowany',
}

WSTEP_API = """# SARA (LogiStat) — API i trasy

{uwaga}

Wszystkie trasy aplikacji, wygenerowane z `app.url_map`. **Adresy i metody sa
kontraktem** (JS, stanowiska skanerow, zakladki) — pilnuje ich `tests/test_trasy.py`
z `tests/mapa_adresow.txt`.

- **Dostep** — dekorator trasy: `admin` (`@admin_required`), `leader+`
  (`@leader_required`: leader i admin), `stanowisko+` (`@magazyn_required`: kazda rola
  z logowaniem), `zalogowany` (`@login_required`), `publiczny` (bez dekoratora —
  logowanie, favicon, przekierowania). Do tego kafelki roli: trasa spoza wszystkich
  kafelkow roli → strona `/start`, API 403 (`pilnuj_obszaru()`).
- **Kafelki** — `logistat/obszary.py`; `wspolne` = dostepne zawsze po zalogowaniu.
- **Opis** — pierwszy akapit docstringu funkcji trasy (`—` = brak docstringu).

## Format bledow

Bledy na `/api/` wracaja jako **JSON** `{{"error": "komunikat"}}` (takze 404/405) —
front czyta `data.error`. API bez sesji → **401**, bez roli → **403**, zapis
(POST/PUT/PATCH/DELETE) z obcej strony (`Sec-Fetch-Site` inne niz `same-origin`/`none`)
→ **403**. `400` zle wejscie, `409` konflikt (duplikat, paczka zajeta, nieaktualna
`wersja`), `413` plik wiekszy niz `MAX_UPLOAD_MB`. Zadanie bez ciala / ze zlym
`Content-Type` = puste `{{}}` → `400` z nazwa brakujacego pola.

Liczba tras: **{liczba}**.
"""

WSTEP_BAZY = """# SARA (LogiStat) — schemat bazy danych

{uwaga}

**PostgreSQL 16, wylacznie** (`DATABASE_URL` wymagany, SQLite usuniety 2026-09).
Schemat tworzy `db.create_all()` z modeli w `logistat/models/` — **ORM jest jedynym
zrodlem prawdy**, recznego pliku DDL nie ma i nie zakladamy (stary wpisywal JSONB
i `DEFAULT NOW()` w czasie lokalnym). Ten plik jest generowany z tych samych modeli.

- Nowa **tabela**: `create_all()` przy starcie. Nowa **kolumna** w istniejacej
  tabeli: **musi** isc do `MIGRACJE_KOLUMN` w `logistat/baza.py` + przypadek
  w `tests/test_migracje.py` (`create_all()` nie dokłada kolumn).
- Czasy `TIMESTAMP WITHOUT TIME ZONE` = **naive UTC** (`teraz_utc()`), wyswietlane
  Europe/Warsaw. JSON w `TEXT` (JSONB zakazany), zawsze przez akcesory `get_…`/`set_…`.
- `"user"` to slowo zastrzezone — w SQL w cudzyslowie.
- Pierwszy start serializowany `pg_advisory_lock` (`init_db()`), jednorazowe migracje
  danych ze znacznikami w `app_setting`.

Kolumna **Domyslnie**: `py:` = wartosc z Pythona przy INSERT (nie w bazie),
`db:` = `server_default`. Liczba tabel: **{liczba}**.
"""


def _akapit(tekst):
    """Pierwszy akapit docstringu w jednej linii (do komorki tabeli)."""
    if not tekst:
        return '—'
    akapit = inspect.cleandoc(tekst).split('\n\n')[0]
    return ' '.join(akapit.split()).replace('|', '\\|')


def _dekoratory_modulu(modul):
    """{nazwa funkcji: [nazwy dekoratorow]} z kodu zrodlowego modulu."""
    drzewo = ast.parse(Path(modul.__file__).read_text(encoding='utf-8'))
    wynik = {}
    for wezel in drzewo.body:
        if isinstance(wezel, ast.FunctionDef):
            nazwy = []
            for d in wezel.decorator_list:
                cel = d.func if isinstance(d, ast.Call) else d
                nazwy.append(cel.attr if isinstance(cel, ast.Attribute) else getattr(cel, 'id', ''))
            wynik[wezel.name] = nazwy
    return wynik


def generuj_api(app):
    from logistat.obszary import OBSZARY, WSPOLNE, obszary_endpointu

    dekoratory = {}
    wiersze_bp = {}
    reguly = sorted((r for r in app.url_map.iter_rules() if r.endpoint != 'static'),
                    key=lambda r: (r.rule, sorted(r.methods or ())))
    for regula in reguly:
        widok = app.view_functions[regula.endpoint]
        modul = sys.modules[widok.__module__]
        if modul.__name__ not in dekoratory:
            dekoratory[modul.__name__] = _dekoratory_modulu(modul)
        dek = dekoratory[modul.__name__].get(widok.__name__, [])
        dostep = next((DOSTEP[d] for d in dek if d in DOSTEP), 'publiczny')
        metody = ', '.join(m for m in sorted(regula.methods or ()) if m not in ('HEAD', 'OPTIONS'))
        if regula.endpoint in WSPOLNE:
            kafelki = 'wspolne'
        else:
            kafelki = ', '.join(sorted(OBSZARY[o]['nazwa'] for o in obszary_endpointu(regula.endpoint)))
        bp = regula.endpoint.split('.')[0]
        wiersze_bp.setdefault(bp, []).append(
            f'| {metody} | `{regula.rule}` | `{regula.endpoint}` | {dostep} | {kafelki or "—"} '
            f'| {_akapit(widok.__doc__)} |')

    czesci = [WSTEP_API.format(uwaga=UWAGA, liczba=len(reguly))]
    for bp in sorted(wiersze_bp):
        modul = f'logistat/web/{bp}.py'
        czesci.append(f'## {bp}\n\nPlik: `{modul}`\n\n'
                      '| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |\n'
                      '|---|---|---|---|---|---|\n' + '\n'.join(wiersze_bp[bp]) + '\n')
    return '\n'.join(czesci)


def _domyslnie(kolumna):
    if kolumna.server_default is not None:
        arg = getattr(kolumna.server_default, 'arg', kolumna.server_default)
        return f'db: `{getattr(arg, "text", arg)}`'
    if kolumna.default is not None:
        arg = kolumna.default.arg
        if callable(arg):
            return f'py: `{getattr(arg, "__name__", "funkcja")}()`'
        return f'py: `{arg!r}`'
    return ''


def generuj_baze():
    from sqlalchemy.dialects import postgresql

    from logistat.extensions import db
    import logistat.models  # noqa: F401  # pyright: ignore[reportUnusedImport] — rejestruje modele

    dialekt = postgresql.dialect()
    klasy = {m.class_.__table__.name: m.class_ for m in db.Model.registry.mappers
             if hasattr(m.class_, '__table__')}
    tabele = sorted(db.metadata.tables.values(), key=lambda t: t.name)
    czesci = [WSTEP_BAZY.format(uwaga=UWAGA, liczba=len(tabele))]
    for tabela in tabele:
        klasa = klasy.get(tabela.name)
        naglowek = f'## `{tabela.name}`'
        if klasa is not None:
            plik = klasa.__module__.replace('.', '/') + '.py'
            naglowek += f'\n\nModel `{klasa.__name__}` (`{plik}`). {_akapit(klasa.__doc__)}'
        wiersze = ['| Kolumna | Typ | Ograniczenia | Domyslnie |', '|---|---|---|---|']
        for k in tabela.columns:
            ogr = []
            if k.primary_key:
                ogr.append('PK')
            if not k.nullable and not k.primary_key:
                ogr.append('NOT NULL')
            if k.unique:
                ogr.append('UNIQUE')
            for fk in sorted(k.foreign_keys, key=lambda f: f.target_fullname):
                ogr.append(f'FK → `{fk.target_fullname}`'
                           + (f' ON DELETE {fk.ondelete}' if fk.ondelete else ''))
            if k.index:
                ogr.append('INDEX')
            wiersze.append(f'| `{k.name}` | {k.type.compile(dialect=dialekt)} | '
                           f'{", ".join(ogr)} | {_domyslnie(k)} |')
        dodatkowe = []
        for o in sorted(tabela.constraints, key=lambda c: str(c.name or '')):
            kolumny = [c.name for c in getattr(o, 'columns', [])]
            if type(o).__name__ == 'UniqueConstraint' and len(kolumny) > 1:
                dodatkowe.append(f'- UNIQUE ({", ".join(kolumny)})' + (f' `{o.name}`' if o.name else ''))
        for ind in sorted(tabela.indexes, key=lambda i: str(i.name)):
            kolumny = [c.name for c in ind.columns]
            if len(kolumny) == 1 and not ind.unique and not ind.dialect_options['postgresql'].get('where'):
                continue  # pojedynczy zwykly indeks widac jako INDEX w tabeli
            gdzie = ind.dialect_options['postgresql'].get('where')
            opis = f'- {"UNIQUE " if ind.unique else ""}INDEX `{ind.name}` ({", ".join(kolumny)})'
            if gdzie is not None:
                opis += f' WHERE {gdzie}'
            dodatkowe.append(opis)
        czesci.append(naglowek + '\n\n' + '\n'.join(wiersze)
                      + ('\n\n' + '\n'.join(dodatkowe) if dodatkowe else '') + '\n')
    return '\n'.join(czesci)


def aplikacja_bez_bazy():
    """create_app() bez bazy i bez sekretu produkcyjnego — tylko do odczytu tras."""
    os.environ.setdefault('DATABASE_URL', 'postgresql+psycopg2://dok:dok@127.0.0.1:1/dok')
    os.environ.setdefault('SECRET_KEY', 'generator-dokumentacji-' + 'x' * 32)
    from logistat.aplikacja import create_app
    return create_app()


def main(argv):
    app = aplikacja_bez_bazy()
    pliki = {PLIK_API: generuj_api(app), PLIK_BAZY: generuj_baze()}
    if '--check' in argv:
        stare = [p.name for p, tresc in pliki.items()
                 if not p.exists() or p.read_text(encoding='utf-8') != tresc]
        if stare:
            print('Nieaktualne: ' + ', '.join(stare)
                  + ' — uruchom python scripts/generuj_dokumentacje.py')
            return 1
        print('Dokumentacja aktualna.')
        return 0
    for plik, tresc in pliki.items():
        plik.write_text(tresc, encoding='utf-8')
        print(f'Zapisano {plik.relative_to(KORZEN)}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
