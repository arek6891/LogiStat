"""Audyt 2026-12-09: przypiete zaleznosci, kontener bez roota, zasoby lokalne,
naglowki bezpieczenstwa, odrzucanie zapisow z obcej strony (Sec-Fetch-Site)."""
import re
from pathlib import Path

from conftest import login, make_user, PASSWORD

KORZEN = Path(__file__).resolve().parent.parent


# --- zaleznosci ---------------------------------------------------------------

def _wpisy(plik):
    return [w.split('#')[0].strip() for w in (KORZEN / plik).read_text().splitlines()
            if w.split('#')[0].strip() and not w.startswith('-r')]


def test_kazda_zaleznosc_przypieta():
    """Bez tego SQLAlchemy przychodzilo posrednio w roznych wersjach (testrunner 2.0,
    obraz 2.1.2, CI 2.1.10)."""
    for plik in ('requirements.txt', 'requirements-dev.txt'):
        for wpis in _wpisy(plik):
            assert re.fullmatch(r'[A-Za-z0-9_.\-]+==[0-9][0-9A-Za-z.]*', wpis), f'{plik}: {wpis}'


def test_sqlalchemy_przypiete_wprost():
    nazwy = {w.split('==')[0].lower() for w in _wpisy('requirements.txt')}
    for potrzebna in ('sqlalchemy', 'jinja2', 'werkzeug', 'flask', 'gunicorn'):
        assert potrzebna in nazwy, potrzebna


# --- kontener -----------------------------------------------------------------

def test_kontener_nie_dziala_jako_root():
    dockerfile = (KORZEN / 'Dockerfile').read_text()
    uzytkownicy = re.findall(r'^USER\s+(\S+)', dockerfile, re.M)
    assert uzytkownicy and uzytkownicy[-1] not in ('root', '0')
    assert 'HEALTHCHECK' in dockerfile


# --- zasoby lokalne -----------------------------------------------------------

def test_brak_zasobow_z_zewnatrz():
    """Chart.js i fonty z static/vendor/ — stanowiska bez internetu, RODO, CSP 'self'."""
    zewnetrzne = re.compile(r'''(?:src|href)\s*=\s*["']https?://|@import\s+url\(\s*["']?https?://''')
    pliki = list((KORZEN / 'templates').glob('*.html')) + [KORZEN / 'static' / 'style.css']
    for plik in pliki:
        assert not zewnetrzne.search(plik.read_text()), plik.name


def test_pliki_vendor_istnieja():
    for plik in ('vendor/chartjs/chart.umd.min.js',
                 'vendor/fonty/inter-latin-ext-wght-normal.woff2',
                 'vendor/fonty/montserrat-latin-ext-wght-normal.woff2'):
        assert (KORZEN / 'static' / plik).is_file(), plik


def test_wykresy_laduja_lokalny_chartjs(leader_client):
    for url in ('/stats', '/forecast'):
        html = leader_client.get(url).get_data(as_text=True)
        assert '/static/vendor/chartjs/chart.umd.min.js' in html, url


# --- naglowki -----------------------------------------------------------------

def test_naglowki_bezpieczenstwa_na_stronie_i_api(client):
    for url in ('/login', '/api/dashboard'):
        r = client.get(url)
        assert r.headers['X-Content-Type-Options'] == 'nosniff', url
        assert r.headers['X-Frame-Options'] == 'SAMEORIGIN', url
        csp = r.headers['Content-Security-Policy']
        assert "default-src 'self'" in csp and "frame-ancestors 'self'" in csp, url


# --- zapisy z obcej strony ----------------------------------------------------

def _zaloguj(client):
    make_user('leader', username='lider_csrf')
    login(client, 'lider_csrf', PASSWORD)


def test_zapis_z_obcej_strony_odrzucony(client, db):
    _zaloguj(client)
    for zrodlo in ('cross-site', 'same-site'):
        r = client.put('/api/stats/target', json={'target_szt_h': 50},
                       headers={'Sec-Fetch-Site': zrodlo})
        assert r.status_code == 403, zrodlo
        assert 'innej strony' in r.get_json()['error']


def test_zapis_z_tej_samej_strony_przechodzi(client, db):
    _zaloguj(client)
    for naglowki in ({'Sec-Fetch-Site': 'same-origin'}, {}):
        r = client.put('/api/stats/target', json={'target_szt_h': 50}, headers=naglowki)
        assert r.status_code == 200, naglowki


def test_odczyt_z_obcej_strony_nie_blokowany(client):
    """GET (linki, zakladki z innych systemow) dziala jak dotad."""
    assert client.get('/login', headers={'Sec-Fetch-Site': 'cross-site'}).status_code == 200


def test_logowanie_z_obcej_strony_odrzucone(client, db):
    make_user('leader', username='lider_csrf2')
    r = client.post('/login', data={'username': 'lider_csrf2', 'password': PASSWORD},
                    headers={'Sec-Fetch-Site': 'cross-site'})
    assert r.status_code == 403
