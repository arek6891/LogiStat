# SARA (LogiStat) — API i trasy

<!-- PLIK GENEROWANY: python scripts/generuj_dokumentacje.py — nie edytuj recznie; opisy pochodza z docstringow. -->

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

Bledy na `/api/` wracaja jako **JSON** `{"error": "komunikat"}` (takze 404/405) —
front czyta `data.error`. API bez sesji → **401**, bez roli → **403**, zapis
(POST/PUT/PATCH/DELETE) z obcej strony (`Sec-Fetch-Site` inne niz `same-origin`/`none`)
→ **403**. `400` zle wejscie, `409` konflikt (duplikat, paczka zajeta, nieaktualna
`wersja`), `413` plik wiekszy niz `MAX_UPLOAD_MB`. Zadanie bez ciala / ze zlym
`Content-Type` = puste `{}` → `400` z nazwa brakujacego pola.

Liczba tras: **176**.

## admin

Plik: `logistat/web/admin.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/admin/activities` | `admin.admin_activities` | admin | Supervisor | — |
| GET | `/admin/category-labels` | `admin.admin_category_labels` | admin | Supervisor | — |
| GET | `/admin/cost-mapping` | `admin.admin_cost_mapping` | admin | Supervisor | — |
| GET | `/admin/country-mapping` | `admin.admin_country_mapping` | admin | Supervisor | — |
| GET | `/admin/panel` | `admin.admin_panel` | admin | Supervisor | — |
| GET | `/admin/settings` | `admin.admin_settings` | admin | Supervisor | — |
| GET | `/admin/user-options` | `admin.admin_user_options` | admin | Supervisor | — |
| GET | `/admin/users` | `admin.admin_users` | leader+ | Pracownicy | — |
| GET | `/api/activities` | `admin.api_activities` | leader+ | Pracownicy, Supervisor | — |
| POST | `/api/activities` | `admin.api_activity_create` | admin | Supervisor | — |
| DELETE | `/api/activities/<int:activity_id>` | `admin.api_activity_delete` | admin | Supervisor | — |
| PUT | `/api/activities/<int:activity_id>` | `admin.api_activity_update` | admin | Supervisor | — |
| POST | `/api/activities/reorder` | `admin.api_activities_reorder` | admin | Supervisor | — |
| PUT | `/api/category-labels` | `admin.api_category_labels_update` | admin | Supervisor | Polskie nazwy kategorii widziane przez pracownika (koniec paczki, ✎ Ilości, cennik). Pusta nazwa = powrot do domyslnej. Angielskiej czesci nie da sie zmienic — to klucz rozliczenia i naglowki eksportu. |
| GET | `/api/cost-mapping/<int:year>/<int:month>` | `admin.api_cost_mapping_get` | admin | Supervisor | — |
| POST, PUT | `/api/cost-mapping/<int:year>/<int:month>` | `admin.api_cost_mapping_save` | admin | Supervisor | — |
| GET | `/api/country-mappings` | `admin.api_country_mappings` | admin | Supervisor | — |
| POST | `/api/country-mappings` | `admin.api_country_mapping_create` | admin | Supervisor | — |
| DELETE | `/api/country-mappings/<int:mapping_id>` | `admin.api_country_mapping_delete` | admin | Supervisor | — |
| PUT | `/api/country-mappings/<int:mapping_id>` | `admin.api_country_mapping_update` | admin | Supervisor | — |
| PUT | `/api/settings` | `admin.api_settings_update` | admin | Supervisor | — |
| GET | `/api/user-options` | `admin.api_user_options` | leader+ | Pracownicy, Supervisor | — |
| POST | `/api/user-options` | `admin.api_user_option_create` | admin | Supervisor | — |
| DELETE | `/api/user-options/<int:option_id>` | `admin.api_user_option_delete` | admin | Supervisor | — |
| PUT | `/api/user-options/<int:option_id>` | `admin.api_user_option_update` | admin | Supervisor | — |
| GET | `/api/users` | `admin.api_users` | leader+ | Pracownicy | — |
| POST | `/api/users` | `admin.api_user_create` | leader+ | Pracownicy | — |
| DELETE | `/api/users/<int:user_id>` | `admin.api_user_delete` | leader+ | Pracownicy | — |
| PUT | `/api/users/<int:user_id>` | `admin.api_user_update` | leader+ | Pracownicy | — |

## auth

Plik: `logistat/web/auth.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/` | `auth.index` | publiczny | wspolne | — |
| GET | `/favicon.ico` | `auth.favicon` | publiczny | wspolne | — |
| GET, POST | `/login` | `auth.login` | publiczny | wspolne | — |
| POST | `/logout` | `auth.logout` | zalogowany | wspolne | — |
| GET, POST | `/profile` | `auth.profile` | zalogowany | wspolne | — |
| GET | `/start` | `auth.kafelki` | zalogowany | wspolne | Ekran startowy: kafelki-grupy roli (operacja 2026-10-28), a z `?grupa=` kafelki tej grupy. Grupa z jednym kafelkiem roli = od razu do niego; rola z jedna grupa (stanowisko) = od razu ekran tej grupy. Nieznana grupa albo spoza roli → ekran glowny. |
| POST | `/start/<obszar>` | `auth.wybierz_obszar` | zalogowany | wspolne | — |

## czas_pracy

Plik: `logistat/web/czas_pracy.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| POST | `/api/time/scan` | `czas_pracy.api_time_scan` | stanowisko+ | Zmiany | — |
| GET | `/api/time/training/aktywne` | `czas_pracy.api_training_aktywne` | stanowisko+ | Zmiany | Trwajace dzis szkolenia — druga stacja moze przejac dowolne z nich. |
| POST | `/api/time/training/koniec` | `czas_pracy.api_training_koniec` | stanowisko+ | Zmiany | Krok 3: koniec szkolenia — szkolacy i wszyscy szkoleni naraz. |
| POST | `/api/time/training/szkolony` | `czas_pracy.api_training_szkolony` | stanowisko+ | Zmiany | Krok 2: skan osoby szkolonej. Pierwsza zaczyna szkolenie. |
| POST | `/api/time/training/trener` | `czas_pracy.api_training_trener` | stanowisko+ | Zmiany | Krok 1: skan szkolacego. Niczego nie zapisuje. |
| GET | `/api/worker-times` | `czas_pracy.api_worker_times` | leader+ | Pracownicy | Jeden dzien (`date`, wszyscy) albo jedna osoba w zakresie dni (`user_id` + `date_from` / `date_to`, filtr po osobie — 2026-10-23). |
| POST | `/api/worker-times/event` | `czas_pracy.api_time_event_create` | leader+ | Pracownicy | — |
| DELETE | `/api/worker-times/event/<int:event_id>` | `czas_pracy.api_time_event_delete` | leader+ | Pracownicy | — |
| PUT | `/api/worker-times/event/<int:event_id>` | `czas_pracy.api_time_event_update` | leader+ | Pracownicy | — |
| PUT | `/api/worker-times/wejscie/<int:attendance_id>` | `czas_pracy.api_wejscie_update` | leader+ | Pracownicy | Korekta godziny wejscia (skan na zmianie) z osi czasu. Wejscie musi zostac w dniu zmiany i przed pierwszym zdarzeniem czasu pracy osoby — inaczej przerwa / koniec pracy wypadlyby przed poczatkiem pracy. |
| GET | `/time-tracking` | `czas_pracy.time_tracking` | stanowisko+ | Zmiany | — |
| GET | `/worker-times` | `czas_pracy.worker_times` | leader+ | Pracownicy | — |

## dashboard

Plik: `logistat/web/dashboard.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/api/dashboard` | `dashboard.api_dashboard` | leader+ | Post-Process | — |
| GET | `/api/dashboard/loading-dates` | `dashboard.api_dashboard_loading_dates` | leader+ | Post-Process | Zakladka „Per Loading date": plan pliku per data pliku z zakresu. Bez dat — biezacy miesiac do dzis. |
| GET | `/api/dashboard/plik` | `dashboard.api_dashboard_plik` | leader+ | Post-Process | Plan dnia dla wybranej daty pliku (`?date=`, domyslnie dzis). |
| GET | `/api/dashboard/shifts` | `dashboard.api_dashboard_shifts` | leader+ | Post-Process | Per-shift daily breakdown for a chosen date. |
| GET | `/api/dashboard/zalegle` | `dashboard.api_dashboard_zalegle` | leader+ | Post-Process | Podsumowanie (niezrobione per data pliku) z opcjonalnym zakresem `date_from` / `date_to` po dacie pliku. Puste = wszystkie dni. |
| GET | `/dashboard` | `dashboard.dashboard` | leader+ | Post-Process | — |

## displays

Plik: `logistat/web/displays.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/admin/dekoracje` | `displays.admin_slownik` | admin | Supervisor | — |
| POST | `/admin/dekoracje/strefy/etykiety` | `displays.strefy_etykiety` | admin | Supervisor | Etykiety aktywnych stref (do powieszenia w hali) — ten sam arkusz co POS. |
| POST | `/api/dekoracje/akcje` | `displays.api_akcja_dodaj` | leader+ | Dekoracje | — |
| PUT | `/api/dekoracje/akcje/<int:akcja_id>` | `displays.api_akcja_zmien` | leader+ | Dekoracje | {nazwa, od, do} — nazwa i daty razem (jeden autozapis naglowka). |
| POST | `/api/dekoracje/akcje/<int:akcja_id>/beeline` | `displays.api_beeline` | stanowisko+ | Dekoracje | {numer} — skan kartonu z dostawy Beeline. Ten sam karton w akcji drugi raz → 409 z tym, kto i kiedy go zeskanowal. |
| GET | `/api/dekoracje/akcje/<int:akcja_id>/dostawy` | `displays.api_dostawy` | leader+ | Dekoracje | — |
| PUT | `/api/dekoracje/akcje/<int:akcja_id>/etapy/<etap>` | `displays.api_etap_zmien` | leader+ | Dekoracje | {od, do} — obie daty razem (albo obie puste = bez terminu), wewnatrz dat akcji; {nie_dotyczy: bool} — tylko etap opcjonalny (Picking). |
| POST | `/api/dekoracje/akcje/<int:akcja_id>/indexy` | `displays.api_index_dodaj` | leader+ | Dekoracje | „+ Index” — pusty index z nazwa „Index N” (nazwe i reszte wpisuje sie potem). |
| GET | `/api/dekoracje/akcje/<int:akcja_id>/kontener` | `displays.api_kontener` | stanowisko+ | Dekoracje | Krok stanowiska: kontener i wiersze juz w nim wpisane. |
| POST | `/api/dekoracje/akcje/<int:akcja_id>/kontener` | `displays.api_kontener_wiersz` | stanowisko+ | Dekoracje | {kontener, artykul, kartony, pu, token} — wiersz dostawy kontenerowej. Ten sam `token` drugi raz → 200 bez nowego wiersza (podwojny Enter). |
| PUT | `/api/dekoracje/akcje/<int:akcja_id>/status` | `displays.api_akcja_status` | leader+ | Dekoracje | {zakonczona: true} — „Zakończ akcję” (do historii); false — „Przywróć”. |
| PUT | `/api/dekoracje/akcje/<int:akcja_id>/typ-dostawy` | `displays.api_akcja_typ_dostawy` | leader+ | Dekoracje | {typ_dostawy} — zmiana tylko, dopoki akcja nie ma wpisow dostawy. Wiersz akcji zablokowany: pierwszy skan na stanowisku czeka na ten sam zamek. |
| DELETE | `/api/dekoracje/dostawy/beeline/<int:karton_id>` | `displays.api_karton_beeline_usun` | leader+ | Dekoracje | — |
| DELETE | `/api/dekoracje/dostawy/pozycje/<int:pozycja_id>` | `displays.api_pozycja_dostawy_usun` | leader+ | Dekoracje | Pomylka na stanowisku. Ostatni wiersz kontenera usuwa tez kontener. |
| DELETE | `/api/dekoracje/indexy/<int:index_id>` | `displays.api_index_usun` | leader+ | Dekoracje | — |
| PUT | `/api/dekoracje/indexy/<int:index_id>` | `displays.api_index_zmien` | leader+ | Dekoracje | Czesciowy zapis — zmienia tylko podane pola (dwie osoby na roznych polach jednego indexu nie nadpisuja sobie nawzajem). |
| GET | `/api/dekoracje/nosnik` | `displays.api_nosnik` | stanowisko+ | Dekoracje | Krok 1 stanowiska: co wiadomo o nosniku (nowy = zalozy go zapis). |
| DELETE | `/api/dekoracje/pos/<int:pos_id>` | `displays.api_pos_usun` | leader+ | Dekoracje | — |
| POST | `/api/dekoracje/pos/import` | `displays.api_pos_import` | leader+ | Dekoracje | Plik .xlsx: kolumna POS (wymagana) i Post Processing (opcjonalna). |
| POST | `/api/dekoracje/skan` | `displays.api_skan` | stanowisko+ | Dekoracje | {nosnik, strefa} — nosnik odlozony w strefie. Nieznany nosnik zaklada stojak; zmiana strefy zapisuje ruch (ta sama strefa → bez ruchu). |
| POST | `/api/dekoracje/slownik` | `displays.api_slownik_dodaj` | admin | Supervisor | — |
| DELETE | `/api/dekoracje/slownik/<int:poz_id>` | `displays.api_slownik_usun` | admin | Supervisor | — |
| PUT | `/api/dekoracje/slownik/<int:poz_id>` | `displays.api_slownik_zmien` | admin | Supervisor | {nazwa} / {aktywna} / {przesun: -1\|1} — jak listy Sorting Data. |
| DELETE | `/api/dekoracje/stojaki/<int:stojak_id>` | `displays.api_stojak_usun` | leader+ | Dekoracje | Pomylkowy skan — stojak znika razem z historia ruchow. |
| PUT | `/api/dekoracje/stojaki/<int:stojak_id>` | `displays.api_stojak_zmien` | leader+ | Dekoracje | Czesciowy zapis: {pos: numer \| ''} (tylko z listy Etykiet POS), {akcja_id: id \| null} (niezakonczona albo obecna), {strefa_id} (ruch „recznie”). |
| GET | `/api/dekoracje/stojaki/<int:stojak_id>/ruchy` | `displays.api_stojak_ruchy` | leader+ | Dekoracje | — |
| GET | `/dekoracje/dostawy` | `displays.dostawy_stanowisko` | stanowisko+ | Dekoracje | — |
| GET | `/dekoracje/skan` | `displays.skan_stojakow` | stanowisko+ | Dekoracje | — |
| GET | `/displays` | `displays.displays` | leader+ | Dekoracje | — |
| GET | `/displays/akcje/<int:akcja_id>` | `displays.akcja` | leader+ | Dekoracje | — |
| GET | `/displays/akcje/<int:akcja_id>/dostawy/export` | `displays.dostawy_export` | leader+ | Dekoracje | Dostawa produktow akcji do Excela (tez dla zakonczonej akcji). |
| GET | `/displays/historia` | `displays.historia` | leader+ | Dekoracje | — |
| GET | `/displays/pos` | `displays.pos` | leader+ | Dekoracje | — |
| POST | `/displays/pos/etykiety` | `displays.pos_etykiety` | leader+ | Dekoracje | Arkusz etykiet (PDF w nowej karcie). Formularz: `zakres` = wszystkie \| import (ostatni) \| wybrane (+ `id`), `kopie` kazdej etykiety. |
| GET | `/displays/pos/export` | `displays.pos_export` | leader+ | Dekoracje | Lista do poprawki w Excelu — ten sam uklad wczytuje import (klucz = POS). |
| GET | `/displays/stock` | `displays.stock` | leader+ | Dekoracje | — |

## forecast

Plik: `logistat/web/forecast.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/api/forecast/chart-data` | `forecast.api_forecast_chart_data` | leader+ | Post-Process | — |
| GET | `/api/forecast/export` | `forecast.api_forecast_export` | leader+ | Post-Process | — |
| POST | `/api/forecast/save` | `forecast.api_forecast_save` | leader+ | Post-Process | — |
| GET | `/forecast` | `forecast.forecast_page` | leader+ | Post-Process | — |

## imports

Plik: `logistat/web/imports.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| POST | `/api/import-csv` | `imports.api_import_csv` | leader+ | Post-Process | — |
| POST | `/api/import/excel` | `imports.api_import_excel` | leader+ | Post-Process | — |
| GET | `/api/imports` | `imports.api_imports` | leader+ | Post-Process | Lista importow do grupowej poprawy daty pliku. |
| POST | `/api/imports/zmien-date` | `imports.api_imports_zmien_date` | leader+ | Post-Process | Grupowa zmiana daty pliku dla wybranych importow. |
| GET | `/import-csv` | `imports.import_csv_page` | leader+ | Post-Process | — |

## normy

Plik: `logistat/web/normy.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/api/stats/overview` | `normy.api_stats_overview` | leader+ | Post-Process | — |
| PUT | `/api/stats/target` | `normy.api_stats_target_update` | leader+ | Post-Process | Docelowa wydajnosc (szt./h) wpisywana przez lidera na ekranie Statystyk. |
| GET | `/api/stats/user/<int:user_id>` | `normy.api_stats_user` | leader+ | Post-Process | Get per-user statistics, grouped by day and month. |
| GET | `/stats` | `normy.stats` | leader+ | Post-Process | — |

## paczki

Plik: `logistat/web/paczki.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| POST | `/api/packages` | `paczki.api_package_create` | leader+ | Post-Process | Manually add a single package (for packages missing from CSV imports). |
| PUT | `/api/packages/<int:carton_id>` | `paczki.api_package_update` | leader+ | Post-Process | Edit a manually-added package; recompute affected GeneralStat lines. |
| PUT | `/api/packages/<int:carton_id>/assign` | `paczki.api_package_reassign` | leader+ | Post-Process | — |
| PUT | `/api/packages/<int:carton_id>/categories` | `paczki.api_package_categories_update` | leader+ | Post-Process | Korekta ilosci per kategoria — takze dla paczek z importu. |
| PUT | `/api/packages/<int:carton_id>/double-rate` | `paczki.api_package_double_rate` | leader+ | Post-Process | — |
| POST | `/api/packages/<int:carton_id>/potwierdz-roznice` | `paczki.api_package_potwierdz_roznice` | leader+ | Post-Process | Lider potwierdza ❗ (rozmowa z pracownikiem / przeliczenie kartonu). |
| PUT | `/api/packages/<int:carton_id>/tabela` | `paczki.api_package_tabela_update` | leader+ | Post-Process | Lider poprawia tabele ilosci („✎ Ilosci" na /paczki). |
| POST | `/api/packages/<int:carton_id>/unlock-scan` | `paczki.api_package_unlock_scan` | leader+ | Post-Process | Zdejmij blokade z paczki rozpoczetej i nigdy nie zakonczonej. |
| POST | `/api/packages/<int:carton_id>/zamknij-zespol` | `paczki.api_package_zamknij_zespol` | leader+ | Post-Process | Lider zamyka paczke zespolowa, gdy ktos nie wbil konca (poszedl do domu): pozostale otwarte udzialy koncza sie teraz, bez ilosci (i poza normami). |
| GET | `/paczki` | `paczki.paczki_view` | leader+ | Post-Process | — |

## przydzial

Plik: `logistat/web/przydzial.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/api/assignment/data` | `przydzial.api_assignment_data` | leader+ | Przydzielanie | Get all assignment data for a given date and shift. |
| POST | `/api/assignment/save` | `przydzial.api_assignment_save` | leader+ | Przydzielanie | Save drag & drop assignments. |
| GET | `/api/assignment/suggestions` | `przydzial.api_assignment_suggestions` | leader+ | Przydzielanie | Generate AI-based assignment suggestions based on user statistics. |
| GET | `/api/daily-stats` | `przydzial.api_daily_stats_get` | leader+ | Post-Process | Get stats for a given date and shift. |
| POST | `/api/daily-stats` | `przydzial.api_daily_stats_save` | leader+ | Post-Process | Save or update daily statistics. |
| PUT | `/api/daily-stats/<int:stat_id>` | `przydzial.api_daily_stat_update` | leader+ | Post-Process | Update a single daily stat (mistake correction). |
| GET | `/assignment` | `przydzial.assignment` | leader+ | Przydzielanie | — |

## rozliczenie

Plik: `logistat/web/rozliczenie.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/api/general-stats` | `rozliczenie.api_general_stats` | admin | Post-Process | Lista linii rozliczeniowych. Opcjonalne `date_from` / `date_to` (YYYY-MM-DD) — bez nich zwraca wszystko, jak dotad. |
| PUT | `/api/general-stats/<int:stat_id>` | `rozliczenie.api_general_stat_update` | admin | Post-Process | — |
| POST | `/api/general-stats/<int:stat_id>/use-scan` | `rozliczenie.api_general_stat_use_scan` | admin | Post-Process | Swiadome przelaczenie linii z ilosci recznych na sume skanow. |
| GET | `/general-stats` | `rozliczenie.general_stats_page` | leader+ | Post-Process | — |
| GET | `/general-stats/export` | `rozliczenie.general_stats_export` | leader+ | Post-Process | — |

## stanowisko

Plik: `logistat/web/stanowisko.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/api/employee-lookup` | `stanowisko.api_employee_lookup` | stanowisko+ | Post-processing | Krok 1 na /scan-paczki — sprawdza kod pracownika ZANIM pojdzie dalej. |
| GET | `/api/package-lookup` | `stanowisko.api_package_lookup` | stanowisko+ | Post-processing | Read-only lookup: sprawdza status paczki (przeskanowana / kto / zakończona) + dane. |
| POST | `/api/package-time/dolacz` | `stanowisko.api_package_time_dolacz` | stanowisko+ | Post-processing | „Pakowanie zespolowe": druga/trzecia osoba dolacza do paczki juz rozpoczetej. Koniec wbija kazdy sam (zakladka Koniec) ze swoimi iloscami. |
| POST | `/api/package-time/end` | `stanowisko.api_package_time_end` | stanowisko+ | Post-processing | — |
| POST | `/api/package-time/przekaz` | `stanowisko.api_package_time_przekaz` | stanowisko+ | Post-processing | „Paczka do dokonczenia": koniec zmiany — pracownik wpisuje, co przerobil, a paczka NIE jest zamykana. Start zostaje zdjety, wiec nastepna osoba wbija zwykly Start i konczy paczke standardowo (2026-10-13). |
| POST | `/api/package-time/start` | `stanowisko.api_package_time_start` | stanowisko+ | Post-processing | — |
| POST | `/api/scan` | `stanowisko.api_scan` | stanowisko+ | Zmiany | — |
| DELETE | `/api/scan/<int:attendance_id>` | `stanowisko.api_unscan` | stanowisko+ | Zmiany | — |
| GET | `/api/shift/attendances` | `stanowisko.api_shift_attendances` | stanowisko+ | Zmiany | — |
| GET | `/scan-package` | `stanowisko.scan_package` | stanowisko+ | Post-processing | — |
| GET | `/scan-paczki` | `stanowisko.scan_paczki` | stanowisko+ | Post-processing | — |
| GET | `/scanner/<int:shift_number>` | `stanowisko.scanner` | stanowisko+ | Zmiany | — |

## zadania

Plik: `logistat/web/zadania.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/admin/zadania/czynnosci` | `zadania.admin_czynnosci` | admin | Supervisor | — |
| GET | `/api/zadania-dodatkowe` | `zadania.api_zadania` | leader+ | Zadania dodatkowe | — |
| POST | `/api/zadania-dodatkowe` | `zadania.api_zadanie_dodaj` | leader+ | Zadania dodatkowe | {date, shift, user_id, dzial, od, do, czynnosc_id?, komentarz?} → nowy wiersz. |
| DELETE | `/api/zadania-dodatkowe/<int:zadanie_id>` | `zadania.api_zadanie_usun` | leader+ | Zadania dodatkowe | — |
| PUT | `/api/zadania-dodatkowe/<int:zadanie_id>` | `zadania.api_zadanie_zmien` | leader+ | Zadania dodatkowe | Caly wiersz naraz (ekran zapisuje wiersz, nie pole). |
| POST | `/api/zadania/czynnosci` | `zadania.api_czynnosc_dodaj` | admin | Supervisor | — |
| DELETE | `/api/zadania/czynnosci/<int:czynnosc_id>` | `zadania.api_czynnosc_usun` | admin | Supervisor | — |
| PUT | `/api/zadania/czynnosci/<int:czynnosc_id>` | `zadania.api_czynnosc_zmien` | admin | Supervisor | {nazwa} / {aktywna} / {przesun: -1\|1} — jak listy Sorting Data. |
| GET | `/data-entry` | `zadania.stary_wpis_ilosci` | leader+ | Zadania dodatkowe | Wpis ilosci (do 2026-11-02) — zakladki prowadza na Zadania dodatkowe. |
| GET | `/zadania-dodatkowe` | `zadania.zadania_dodatkowe` | leader+ | Zadania dodatkowe | — |
| GET | `/zadania-dodatkowe/export` | `zadania.zadania_export` | leader+ | Zadania dodatkowe | — |

## zwroty

Plik: `logistat/web/zwroty.py`

| Metoda | URL | Endpoint | Dostep | Kafelki | Opis |
|---|---|---|---|---|---|
| GET | `/admin/zwroty/cennik` | `zwroty.admin_cennik` | admin | Supervisor | — |
| GET | `/admin/zwroty/licencje` | `zwroty.admin_licencje` | admin | Supervisor | — |
| GET | `/admin/zwroty/przyjecie` | `zwroty.admin_przyjecie` | admin | Supervisor | — |
| GET | `/api/zwroty/cennik/<int:rok>/<int:miesiac>` | `zwroty.api_cennik` | admin | Supervisor | — |
| PUT | `/api/zwroty/cennik/<int:rok>/<int:miesiac>` | `zwroty.api_cennik_zapisz` | admin | Supervisor | {ceny: {czynnosc: cena \| null}} — null = brak ceny (Total charge pusty). |
| PUT | `/api/zwroty/etykiety` | `zwroty.api_etykiety_przyjecia` | admin | Supervisor | {etykiety: {klucz: napis}} — pusty napis = powrot do domyslnego. |
| PUT | `/api/zwroty/invoice-specification/ilosc` | `zwroty.api_invoice_ilosc` | leader+ | Zwroty | — |
| POST | `/api/zwroty/licencje` | `zwroty.api_licencja_dodaj` | admin | Supervisor | — |
| DELETE | `/api/zwroty/licencje/<int:lic_id>` | `zwroty.api_licencja_usun` | admin | Supervisor | — |
| PUT | `/api/zwroty/licencje/<int:lic_id>` | `zwroty.api_licencja_zmien` | admin | Supervisor | {nazwa} — zmiana nazwy; {aktywna} — wlaczenie / wylaczenie; {przesun: -1\|1} — w gore / w dol listy (zamiana z sasiadem). |
| GET | `/api/zwroty/przydzial` | `zwroty.api_przydzial_zwrotow` | leader+ | Przydzielanie, Zwroty | — |
| PUT | `/api/zwroty/przydzial` | `zwroty.api_przydzial_zwrotow_zapisz` | leader+ | Przydzielanie, Zwroty | {date, shift, user_id, miejsce: id stanowiska \| "support" \| null}. Przeniesienie liczy sie od chwili zapisu; null = zejscie ze stanowiska. "support" = pomaga calej zmianie, bez stolu, z udzialem w paczkach (2026-11-02). |
| POST | `/api/zwroty/przyjecie` | `zwroty.api_przyjecie_zwrotu` | stanowisko+ | Zwroty | Jeden przyjety zwrot. Date / Monat / Woche ustawia serwer (data przyjecia), nigdy przegladarka. Ten sam `token` drugi raz → 200 bez nowego wiersza (`powtorzony`), zeby podwojny klik nie liczyl sie na fakturze 2×. |
| DELETE | `/api/zwroty/przyjecie/<int:zwrot_id>` | `zwroty.api_zwrot_usun` | leader+ | Zwroty | Usuniecie blednie przyjetego zwrotu (np. paczka zeskanowana dwa razy) — znika z raportu, Sorting returns i dashboardu. |
| PUT | `/api/zwroty/przyjecie/<int:zwrot_id>` | `zwroty.api_zwrot_popraw` | leader+ | Zwroty | Poprawka lidera (2026-10-27, operacja): te same pola co przy przyjeciu. Data przyjecia i stanowisko zostaja — od nich zalezy podzial na osoby. |
| POST | `/api/zwroty/przyjecie/<int:zwrot_id>/czesc` | `zwroty.api_zwrot_czesc` | leader+ | Zwroty | Kolejna czesc paczki (1/2, 2/2 — ten sam Paketnummer) dopisana przez lidera (operacja 2026-10-29: stanowisko drugiego skanu odmawia). Nowy wiersz z numerem, stanowiskiem i CHWILA PRZYJECIA pierwszej czesci — paczka byla obslugiwana razem z nia, wiec ta sama obsada, Date / Woche / Monat i miesiac faktury, nawet gdy lider dopisze ja po zmianie. Pola jak przy poprawce; `zmienil_id` = lider. |
| GET | `/api/zwroty/przyjecie/paczka` | `zwroty.api_przyjecie_sprawdz` | stanowisko+ | Zwroty | Krok 1 stanowiska: czy paczka byla juz przyjeta — pracownik dowiaduje sie od razu po skanie, nie po wypelnieniu wszystkich ekranow. POST sprawdza znowu. |
| PUT | `/api/zwroty/sorting-data` | `zwroty.api_sorting_data` | leader+ | Zwroty | Jedna komorka: {rok, miesiac, pole: cartons\|pallets, licencja_id, wartosc}. POS processed liczy system (2026-10-29) — 400. |
| GET | `/zwroty` | `zwroty.zwroty` | leader+ | Zwroty | — |
| GET | `/zwroty/dashboard` | `zwroty.dashboard_zwrotow_view` | leader+ | Zwroty | — |
| GET | `/zwroty/invoice-specification` | `zwroty.invoice_specification_view` | leader+ | Zwroty | — |
| GET | `/zwroty/invoice-specification/export` | `zwroty.invoice_specification_export` | leader+ | Zwroty | — |
| GET | `/zwroty/paczki` | `zwroty.zwroty_paczek` | leader+ | Zwroty | — |
| GET | `/zwroty/paczki/export` | `zwroty.zwroty_paczek_export` | leader+ | Zwroty | — |
| GET | `/zwroty/przydzial` | `zwroty.przydzial_zwrotow` | leader+ | Przydzielanie, Zwroty | — |
| GET | `/zwroty/przyjecie` | `zwroty.przyjecie_zwrotu` | stanowisko+ | Zwroty | — |
| GET | `/zwroty/sorting-data` | `zwroty.sorting_data_view` | leader+ | Zwroty | — |
| GET | `/zwroty/sorting-data/export` | `zwroty.sorting_data_export` | leader+ | Zwroty | — |
