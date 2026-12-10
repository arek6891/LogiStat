# SARA (LogiStat) — schemat bazy danych

<!-- PLIK GENEROWANY: python scripts/generuj_dokumentacje.py — nie edytuj recznie; opisy pochodza z docstringow. -->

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
`db:` = `server_default`. Liczba tabel: **36**.

## `activity`

Model `Activity` (`logistat/models/zmiany.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `name` | VARCHAR(100) | NOT NULL, UNIQUE |  |
| `sort_order` | INTEGER |  | py: `0` |
| `is_active` | BOOLEAN |  | py: `True` |

## `activity_assignment`

Model `ActivityAssignment` (`logistat/models/zmiany.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `shift_id` | INTEGER | NOT NULL, FK → `shift.id` |  |
| `user_id` | INTEGER | NOT NULL, FK → `user.id` |  |
| `activity_id` | INTEGER | NOT NULL, FK → `activity.id` |  |
| `is_suggestion` | BOOLEAN |  | py: `False` |
| `assigned_by` | INTEGER | FK → `user.id` |  |
| `assigned_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |

## `akcja_dekoracji`

Model `AkcjaDekoracji` (`logistat/models/dekoracje.py`). Akcja — nadrzedna nad reszta modulu. `zakonczona_at` ustawione = w historii (znika z Gantta); przywrocenie czysci je.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `nazwa` | VARCHAR(150) | NOT NULL |  |
| `data_od` | DATE | NOT NULL |  |
| `data_do` | DATE | NOT NULL |  |
| `zakonczona_at` | TIMESTAMP WITHOUT TIME ZONE | INDEX |  |
| `zakonczyl_id` | INTEGER | FK → `user.id` |  |
| `utworzyl_id` | INTEGER | FK → `user.id` |  |
| `utworzono_at` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `typ_dostawy` | VARCHAR(20) |  |  |

## `app_setting`

Model `AppSetting` (`logistat/models/ustawienia.py`). Generic key/value store for app-wide configurable settings.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `key` | VARCHAR(100) | PK |  |
| `value` | VARCHAR(500) |  |  |

## `cena_zwrotow`

Model `CenaZwrotow` (`logistat/models/zwroty.py`). Price czynnosci Invoice specification w miesiacu (EUR) — ustawia admin.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `rok` | INTEGER | PK |  |
| `miesiac` | INTEGER | PK |  |
| `czynnosc` | VARCHAR(30) | PK |  |
| `cena` | FLOAT | NOT NULL |  |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |

## `cost_mapping`

Model `CostMapping` (`logistat/models/rozliczenie.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `year` | INTEGER | NOT NULL |  |
| `month` | INTEGER | NOT NULL |  |
| `rates_data` | TEXT |  | py: `'{}'` |
| `created_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |
| `updated_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `updated_by` | INTEGER | FK → `user.id` |  |

- UNIQUE (year, month) `uq_cost_mapping_ym`

## `country_mapping`

Model `CountryMapping` (`logistat/models/rozliczenie.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `country` | VARCHAR(150) | NOT NULL |  |
| `innenauftrag` | VARCHAR(100) | NOT NULL |  |

## `czynnosc_dodatkowa`

Model `CzynnoscDodatkowa` (`logistat/models/zadania.py`). Pozycja listy Supervisor → Czynności dodatkowe. Uzyta w zadaniu → tylko wylaczenie / zmiana nazwy (jak listy zwrotow i Dekoracji).

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `nazwa` | VARCHAR(100) | NOT NULL, UNIQUE |  |
| `kolejnosc` | INTEGER | NOT NULL | py: `0` |
| `aktywna` | BOOLEAN | NOT NULL | py: `True` |

## `daily_stat`

Model `DailyStat` (`logistat/models/zmiany.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `shift_id` | INTEGER | NOT NULL, FK → `shift.id` |  |
| `user_id` | INTEGER | NOT NULL, FK → `user.id` |  |
| `activity_id` | INTEGER | NOT NULL, FK → `activity.id` |  |
| `quantity` | INTEGER |  | py: `0` |
| `note` | VARCHAR(300) |  |  |
| `entered_by` | INTEGER | FK → `user.id` |  |
| `entered_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |
| `modified_by` | INTEGER | FK → `user.id` |  |
| `modified_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |

- UNIQUE (shift_id, user_id, activity_id) `uq_stat_shift_user_activity`

## `etap_akcji`

Model `EtapAkcji` (`logistat/models/dekoracje.py`). Kamien milowy akcji (2026-10-29): termin od–do etapu z `ETAPY_AKCJI` (`etap` = klucz). Wiersz powstaje przy pierwszym wpisaniu terminu; brak wiersza = etap bez terminu. Daty wewnatrz dat akcji (pilnuje API).

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `akcja_id` | INTEGER | NOT NULL, FK → `akcja_dekoracji.id`, INDEX |  |
| `etap` | VARCHAR(30) | NOT NULL |  |
| `data_od` | DATE |  |  |
| `data_do` | DATE |  |  |
| `nie_dotyczy` | BOOLEAN | NOT NULL | py: `False` |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |

- UNIQUE (akcja_id, etap) `uq_etap_akcji`

## `forecast`

Model `Forecast` (`logistat/models/rozliczenie.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `date` | DATE | NOT NULL, UNIQUE |  |
| `quantity` | INTEGER |  | py: `0` |
| `notes` | VARCHAR(500) |  |  |
| `created_by` | INTEGER | FK → `user.id` |  |
| `created_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |
| `updated_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `updated_by` | INTEGER | FK → `user.id` |  |

## `general_stat`

Model `GeneralStat` (`logistat/models/rozliczenie.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `loading_date` | DATE | NOT NULL |  |
| `week_number` | INTEGER | NOT NULL |  |
| `list_id` | VARCHAR(100) | NOT NULL |  |
| `country_of_destination` | VARCHAR(150) |  |  |
| `country_ledger` | VARCHAR(150) | NOT NULL |  |
| `amounts` | INTEGER |  | py: `0` |
| `category_data` | TEXT |  | py: `'{}'` |
| `double_rate_category_data` | TEXT |  | py: `'{}'` |
| `category_source` | VARCHAR(10) |  | py: `'manual'` |
| `created_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |
| `updated_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `updated_by` | INTEGER | FK → `user.id` |  |

- UNIQUE (list_id, country_ledger, loading_date) `uq_general_stat`

## `historia_celu`

Model `HistoriaCelu` (`logistat/models/czas_pracy.py`). Cel szt./h obowiazujacy od dnia `dzien` (do nastepnego wpisu).

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `dzien` | DATE | PK |  |
| `wartosc` | INTEGER | NOT NULL |  |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |

## `ilosc_miesiaca_zwrotow`

Model `IloscMiesiacaZwrotow` (`logistat/models/zwroty.py`). Reczna liczba miesiaca: ilosc czynnosci Invoice specification (klucz z KLUCZE_FAKTURY) albo POS processed z Sorting Data (KLUCZ_POS).

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `rok` | INTEGER | PK |  |
| `miesiac` | INTEGER | PK |  |
| `klucz` | VARCHAR(30) | PK |  |
| `wartosc` | INTEGER |  |  |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |

## `imported_carton`

Model `ImportedCarton` (`logistat/models/paczki.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `barcode` | VARCHAR(100) | NOT NULL, UNIQUE |  |
| `land` | VARCHAR(150) |  |  |
| `stueckzahl` | INTEGER |  | py: `0` |
| `kategorie` | VARCHAR(100) |  |  |
| `ziel_datum` | DATE |  |  |
| `data_pliku` | DATE |  |  |
| `uebergabe_nr` | VARCHAR(100) |  |  |
| `country_mapping_id` | INTEGER | FK → `country_mapping.id` |  |
| `imported_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |
| `imported_by` | INTEGER | FK → `user.id` |  |
| `processed_by` | INTEGER | FK → `user.id` |  |
| `processed_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `double_rate` | BOOLEAN |  | py: `False` |
| `scan_start_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `scan_start_by` | INTEGER | FK → `user.id` |  |
| `scan_end_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `scan_end_by` | INTEGER | FK → `user.id` |  |
| `added_manually` | BOOLEAN |  | py: `False` |
| `modified_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `modified_by` | INTEGER | FK → `user.id` |  |
| `scan_category_data` | TEXT |  | py: `'{}'` |
| `tabela_ilosci` | TEXT |  |  |
| `roznica` | BOOLEAN | NOT NULL | py: `False` |
| `roznica_potwierdzona_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `roznica_potwierdzona_przez` | INTEGER | FK → `user.id` |  |

## `index_dekoracji`

Model `IndexDekoracji` (`logistat/models/dekoracje.py`). Index akcji = szablon / zestaw displaya. Haki razem = stojaki × haki na stojak (liczone, nie zapisywane). Produktywnosc w sztukach na osobogodzine.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `akcja_id` | INTEGER | NOT NULL, FK → `akcja_dekoracji.id`, INDEX |  |
| `nazwa` | VARCHAR(150) | NOT NULL |  |
| `kolejnosc` | INTEGER | NOT NULL | py: `0` |
| `ilosc_stojakow` | INTEGER |  |  |
| `typ_id` | INTEGER | FK → `slownik_dekoracji.id` |  |
| `model_id` | INTEGER | FK → `slownik_dekoracji.id` |  |
| `haki_na_stojak` | INTEGER |  |  |
| `strony_na_stojak` | INTEGER |  |  |
| `rgd` | INTEGER |  |  |
| `displays` | INTEGER |  |  |
| `akcesoria` | INTEGER |  |  |
| `pos` | INTEGER |  |  |
| `prod_hakowania` | FLOAT |  |  |
| `prod_dekorowania` | FLOAT |  |  |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |

## `karton_beeline`

Model `KartonBeeline` (`logistat/models/dekoracje.py`). Karton z dostawy Beeline (2026-10-29) — skan kodu z numerem kartonu. Ten sam numer w akcji tylko raz (unikalne, 409 z kto / kiedy).

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `akcja_id` | INTEGER | NOT NULL, FK → `akcja_dekoracji.id`, INDEX |  |
| `numer` | VARCHAR(50) | NOT NULL |  |
| `kiedy` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `kto_id` | INTEGER | FK → `user.id` |  |

- UNIQUE (akcja_id, numer) `uq_karton_beeline`

## `kontener_dostawy`

Model `KontenerDostawy` (`logistat/models/dekoracje.py`). Dostawa kontenerowa akcji (2026-10-29) = jeden kontener; zaklada go pierwszy wiersz wpisany na stanowisku, ten sam numer drugi raz dopisuje do niego. Pusty (ostatni wiersz usuniety) znika.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `akcja_id` | INTEGER | NOT NULL, FK → `akcja_dekoracji.id`, INDEX |  |
| `numer` | VARCHAR(50) | NOT NULL |  |
| `utworzono_at` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `utworzyl_id` | INTEGER | FK → `user.id` |  |

- UNIQUE (akcja_id, numer) `uq_kontener_dostawy`

## `licencja_zwrotow`

Model `LicencjaZwrotow` (`logistat/models/zwroty.py`). Wiersz Sorting Data: licencja (boxes built) albo wysylka (boxes shipped).

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `rodzaj` | VARCHAR(10) | NOT NULL |  |
| `nazwa` | VARCHAR(100) | NOT NULL |  |
| `kolejnosc` | INTEGER | NOT NULL | py: `0` |
| `aktywna` | BOOLEAN | NOT NULL | py: `True` |

- UNIQUE (rodzaj, nazwa) `uq_licencja_zwrotow_nazwa`

## `pos_dekoracji`

Model `PosDekoracji` (`logistat/models/dekoracje.py`). Numer POS z listy do etykiet (Dekoracje → Etykiety POS, 2026-10-28). Import z Excela dodaje nowe i aktualizuje istniejace po `numer`; `import_at` = ostatni import, ktory ten wiersz zawieral (druk „z ostatniego importu”). `post_processing` NULL = nie ustalono.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `numer` | VARCHAR(50) | NOT NULL, UNIQUE |  |
| `post_processing` | BOOLEAN |  |  |
| `utworzono_at` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `utworzyl_id` | INTEGER | FK → `user.id` |  |
| `import_at` | TIMESTAMP WITHOUT TIME ZONE | INDEX |  |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |

## `pozycja_dostawy`

Model `PozycjaDostawy` (`logistat/models/dekoracje.py`). Wiersz dostawy kontenerowej: artykul, kartony, PU. Ten sam artykul moze byc w kilku wierszach — sumuje sie. `token` z ekranu stanowiska: ponowienie tego samego zapisu (podwojny Enter, siec) nie dodaje drugiego wiersza.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `kontener_id` | INTEGER | NOT NULL, FK → `kontener_dostawy.id`, INDEX |  |
| `artykul` | VARCHAR(50) | NOT NULL |  |
| `kartony` | INTEGER | NOT NULL |  |
| `pu` | INTEGER | NOT NULL |  |
| `token` | VARCHAR(64) | UNIQUE |  |
| `kiedy` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `kto_id` | INTEGER | FK → `user.id` |  |

## `proba_logowania`

Model `ProbaLogowania` (`logistat/models/uzytkownicy.py`). Nieudana proba logowania (2026-10-19) — do limitu `zablokowane_logowanie()`. Login zapisany malymi literami; udane logowanie kasuje proby tego loginu.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `login` | VARCHAR(100) | NOT NULL, INDEX |  |
| `kiedy` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL, INDEX | py: `teraz_utc()` |
| `adres_ip` | VARCHAR(64) |  |  |

## `przydzial_zwrotow`

Model `PrzydzialZwrotow` (`logistat/models/zwroty.py`). Osoba na stanowisku zwrotow (konto roli `stanowisko`) albo jako Support przy nim (`support` — bez paczek i statystyk, od 2026-10-29; wczesniej Support bez stolu, `stanowisko_id` NULL) — od `od` do `do` (NULL = trwa). Przeniesienie = zamkniecie + nowy wiersz w tej samej chwili; historii sie nie poprawia. Najwyzej jeden otwarty wiersz na osobe (indeks czesciowy).

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `shift_id` | INTEGER | NOT NULL, FK → `shift.id`, INDEX |  |
| `user_id` | INTEGER | NOT NULL, FK → `user.id` |  |
| `stanowisko_id` | INTEGER | FK → `user.id` |  |
| `support` | BOOLEAN | NOT NULL | py: `False` |
| `od` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL, INDEX | py: `teraz_utc()` |
| `do` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `przydzielil_id` | INTEGER | FK → `user.id` |  |

- UNIQUE INDEX `uq_przydzial_zwrotow_otwarty` (user_id) WHERE "do" IS NULL

## `ruch_stojaka`

Model `RuchStojaka` (`logistat/models/dekoracje.py`). Zmiana strefy stojaka: skan na stanowisku albo poprawka lidera w tabeli (`recznie`). `z_strefy_id` NULL = pierwsze odlozenie.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `stojak_id` | INTEGER | NOT NULL, FK → `stojak_dekoracji.id`, INDEX |  |
| `z_strefy_id` | INTEGER | FK → `slownik_dekoracji.id` |  |
| `do_strefy_id` | INTEGER | NOT NULL, FK → `slownik_dekoracji.id` |  |
| `kiedy` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `kto_id` | INTEGER | FK → `user.id` |  |
| `recznie` | BOOLEAN | NOT NULL | py: `False` |

## `shift`

Model `Shift` (`logistat/models/zmiany.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `date` | DATE | NOT NULL |  |
| `shift_number` | INTEGER | NOT NULL |  |
| `created_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |

- UNIQUE (date, shift_number) `uq_shift_date_number`

## `shift_attendance`

Model `ShiftAttendance` (`logistat/models/zmiany.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `shift_id` | INTEGER | NOT NULL, FK → `shift.id` |  |
| `user_id` | INTEGER | NOT NULL, FK → `user.id` |  |
| `scanned_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |
| `pierwotny_skan` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `poprawione_przez` | INTEGER | FK → `user.id` |  |
| `poprawione_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |

- UNIQUE (shift_id, user_id) `uq_attendance_shift_user`

## `slownik_dekoracji`

Model `SlownikDekoracji` (`logistat/models/dekoracje.py`). Pozycja listy z Supervisor → Listy Dekoracji: typ stojaka (Twin, Solo…) albo model stojaka (Gondola…). Uzyta w indexie → tylko wylaczenie / nazwa.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `rodzaj` | VARCHAR(20) | NOT NULL |  |
| `nazwa` | VARCHAR(100) | NOT NULL |  |
| `kolejnosc` | INTEGER | NOT NULL | py: `0` |
| `aktywna` | BOOLEAN | NOT NULL | py: `True` |

- UNIQUE (rodzaj, nazwa) `uq_slownik_dekoracji_nazwa`

## `sorting_data`

Model `SortingDataWpis` (`logistat/models/zwroty.py`). Cartons / Pallets jednej licencji lub wysylki w miesiacu.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `licencja_id` | INTEGER | PK, FK → `licencja_zwrotow.id` |  |
| `rok` | INTEGER | PK |  |
| `miesiac` | INTEGER | PK |  |
| `cartons` | INTEGER |  |  |
| `pallets` | INTEGER |  |  |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |

## `stojak_dekoracji`

Model `StojakDekoracji` (`logistat/models/dekoracje.py`). Gotowy stojak / display w stocku = nosnik (Dekoracje, 2026-10-28). Zaklada go pierwszy skan nosnika na stanowisku; POS (z listy Etykiet POS) i akcje przypisuje lider. Strefa = gdzie stoi teraz; ruchy w `ruch_stojaka`.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `nosnik` | VARCHAR(50) | NOT NULL, UNIQUE |  |
| `pos_id` | INTEGER | FK → `pos_dekoracji.id`, INDEX |  |
| `akcja_id` | INTEGER | FK → `akcja_dekoracji.id`, INDEX |  |
| `strefa_id` | INTEGER | FK → `slownik_dekoracji.id`, INDEX |  |
| `utworzono_at` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `utworzyl_id` | INTEGER | FK → `user.id` |  |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |

## `szkolenie_czynnosci`

Model `SzkolenieCzynnosci` (`logistat/models/zmiany.py`). Osoba przeszkolona w czynnosci (2026-10-13, operacje) — tylko wtedy mozna ja do tej czynnosci przydzielic. Wiersz = przeszkolony; brak wiersza = nie (nowa osoba i nowa czynnosc startuja bez szkolen). Istniejacych w dniu wdrozenia zaznacza raz `zaznacz_wszystkich_przeszkolonych()`.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `user_id` | INTEGER | PK, FK → `user.id` |  |
| `activity_id` | INTEGER | PK, FK → `activity.id` |  |
| `dodano_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |
| `dodal_id` | INTEGER | FK → `user.id` |  |

## `udzial_paczki`

Model `UdzialPaczki` (`logistat/models/paczki.py`). Udzial jednej osoby w paczce, gdy pracuje przy niej wiecej niz jedna (2026-10-13).

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `carton_id` | INTEGER | NOT NULL, FK → `imported_carton.id`, INDEX |  |
| `user_id` | INTEGER | NOT NULL, FK → `user.id`, INDEX |  |
| `rodzaj` | VARCHAR(20) | NOT NULL |  |
| `start_at` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL |  |
| `end_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
| `ilosci` | TEXT |  | py: `'{}'` |
| `tabela` | TEXT |  |  |
| `zamkniete_przez` | INTEGER | FK → `user.id` |  |

## `user`

Model `User` (`logistat/models/uzytkownicy.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `username` | VARCHAR(100) | NOT NULL, UNIQUE |  |
| `display_name` | VARCHAR(150) | NOT NULL |  |
| `barcode_id` | VARCHAR(100) | UNIQUE |  |
| `password_hash` | VARCHAR(200) |  |  |
| `role` | VARCHAR(20) |  | py: `'operator'` |
| `is_active_user` | BOOLEAN |  | py: `True` |
| `created_at` | TIMESTAMP WITHOUT TIME ZONE |  | py: `teraz_utc()` |
| `worker_type_id` | INTEGER | FK → `user_option.id` |  |
| `shift_group_id` | INTEGER | FK → `user_option.id` |  |
| `is_trainer` | BOOLEAN | NOT NULL | py: `False` |

## `user_option`

Model `UserOption` (`logistat/models/uzytkownicy.py`). Pozycja listy rozwijanej na koncie uzytkownika — tresc ustala admin.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `kind` | VARCHAR(30) | NOT NULL |  |
| `name` | VARCHAR(100) | NOT NULL |  |
| `sort_order` | INTEGER |  | py: `0` |

- UNIQUE (kind, name) `uq_user_option_kind_name`

## `worker_time_event`

Model `WorkerTimeEvent` (`logistat/models/czas_pracy.py`). —

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `user_id` | INTEGER | NOT NULL, FK → `user.id` |  |
| `shift_id` | INTEGER | NOT NULL, FK → `shift.id` |  |
| `event_type` | VARCHAR(20) | NOT NULL |  |
| `timestamp` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `recorded_by` | INTEGER | FK → `user.id` |  |
| `is_manual` | BOOLEAN |  | py: `False` |
| `note` | VARCHAR(300) |  |  |
| `training_lead_id` | INTEGER | FK → `user.id` |  |

- INDEX `ix_wte_user_shift` (user_id, shift_id)

## `zadanie_dodatkowe`

Model `ZadanieDodatkowe` (`logistat/models/zadania.py`). Wiersz ekranu Zadania dodatkowe: osoba na zmianie, dzial (`DZIALY` w logistat/zadania.py), czas od–do (naive UTC), czynnosc dodatkowa (NULL = brak) i komentarz. Kilka wierszy na osobe i zmiane.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `shift_id` | INTEGER | NOT NULL, FK → `shift.id`, INDEX |  |
| `user_id` | INTEGER | NOT NULL, FK → `user.id`, INDEX |  |
| `dzial` | VARCHAR(20) | NOT NULL |  |
| `od` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL |  |
| `do` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL |  |
| `czynnosc_id` | INTEGER | FK → `czynnosc_dodatkowa.id` |  |
| `komentarz` | VARCHAR(300) |  |  |
| `wpisal_id` | INTEGER | FK → `user.id` |  |
| `wpisano_at` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL | py: `teraz_utc()` |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |

## `zwrot_paczki`

Model `ZwrotPaczki` (`logistat/models/zwroty.py`). Jeden przyjety zwrot (Magazyn → Przyjęcie zwrotu, 2026-10-27) = jeden wiersz raportu Zwroty Paczek. Brand / kurier / Verpackungsvorschrift jako TEKST z chwili przyjecia — zmiana nazwy w Ustawieniach nie przepisuje historii raportu klienta. Date / Monat / Woche liczone z `przyjeto_at`.

| Kolumna | Typ | Ograniczenia | Domyslnie |
|---|---|---|---|
| `id` | INTEGER | PK |  |
| `paketnummer` | VARCHAR(100) | NOT NULL, INDEX |  |
| `brand` | VARCHAR(100) | NOT NULL |  |
| `pos_nummer` | VARCHAR(50) | NOT NULL |  |
| `kurier` | VARCHAR(100) | NOT NULL |  |
| `retoure` | INTEGER | NOT NULL |  |
| `defekt` | INTEGER | NOT NULL | py: `0` |
| `neuwarenueberschuss` | INTEGER | NOT NULL | py: `0` |
| `silber` | INTEGER | NOT NULL | py: `0` |
| `defektes_silber` | INTEGER | NOT NULL | py: `0` |
| `reduzierte_ware` | INTEGER | NOT NULL | py: `0` |
| `verpackungsvorschrift` | VARCHAR(100) | NOT NULL |  |
| `przyjeto_at` | TIMESTAMP WITHOUT TIME ZONE | NOT NULL, INDEX | py: `teraz_utc()` |
| `przyjal_id` | INTEGER | FK → `user.id` |  |
| `token` | VARCHAR(64) | NOT NULL, UNIQUE |  |
| `zmienil_id` | INTEGER | FK → `user.id` |  |
| `zmieniono_at` | TIMESTAMP WITHOUT TIME ZONE |  |  |
