"""docs/API.md i docs/DATABASE_SPEC.md sa generowane z kodu (audyt 2026-12-09) —
pisane recznie nie znaly polowy aplikacji. Nowa trasa / tabela / kolumna bez
`python scripts/generuj_dokumentacje.py` = czerwony test."""
import importlib.util
from pathlib import Path

from app import app

KORZEN = Path(__file__).resolve().parent.parent


def _generator():
    spec = importlib.util.spec_from_file_location(
        'generuj_dokumentacje', KORZEN / 'scripts' / 'generuj_dokumentacje.py')
    assert spec and spec.loader
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


KOMUNIKAT = 'nieaktualny — uruchom: python scripts/generuj_dokumentacje.py'


def test_api_md_aktualne():
    g = _generator()
    assert g.PLIK_API.read_text(encoding='utf-8') == g.generuj_api(app), f'docs/API.md {KOMUNIKAT}'


def test_database_spec_aktualne():
    g = _generator()
    assert g.PLIK_BAZY.read_text(encoding='utf-8') == g.generuj_baze(), \
        f'docs/DATABASE_SPEC.md {KOMUNIKAT}'


def test_kazda_trasa_poza_logowaniem_ma_kontrole_dostepu():
    """Bez dekoratora trasa jest publiczna — dozwolone tylko logowanie i jego otoczenie."""
    publiczne_dozwolone = {'auth.index', 'auth.favicon', 'auth.login'}
    tresc = _generator().generuj_api(app)
    publiczne = {w.split('|')[3].strip(' `') for w in tresc.splitlines()
                 if w.startswith('| ') and w.split('|')[4].strip() == 'publiczny'}
    assert publiczne <= publiczne_dozwolone, publiczne - publiczne_dozwolone
