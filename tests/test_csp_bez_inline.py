"""CSP bez 'unsafe-inline' dla skryptow (2026-12-10).

Przegladarka wykonuje tylko pliki z /static i bloki <script> z nonce tego zadania.
Zdarzenia ida przez atrybuty data-on-* obslugiwane w static/js/base.js — onclick=
w HTML przegladarka by po cichu zignorowala (przycisk martwy, zadnego bledu na
serwerze), wiec te testy pilnuja, zeby nie wrocil.
"""
import glob
import json
import os
import re
from html.parser import HTMLParser

KATALOG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SZABLONY = sorted(glob.glob(os.path.join(KATALOG, 'templates', '*.html')))
SKRYPTY = sorted(glob.glob(os.path.join(KATALOG, 'static', 'js', '*.js')))
HANDLER = re.compile(r'''\son[a-z]+\s*=\s*["'{$]''')
DATA_ON = re.compile(r'''data-on-[a-z]+=["']([\w.]+)["']''')


def _czytaj(sciezka):
    return open(sciezka, encoding='utf-8').read()


def _bez_komentarzy_js(tresc):
    return '\n'.join(l for l in tresc.split('\n') if not l.strip().startswith('//'))


def test_brak_handlerow_w_html():
    znalezione = []
    for sciezka in SZABLONY:
        znalezione += [(os.path.basename(sciezka), m.group(0)) for m in HANDLER.finditer(_czytaj(sciezka))]
    for sciezka in SKRYPTY:
        tresc = _bez_komentarzy_js(_czytaj(sciezka))
        znalezione += [(os.path.basename(sciezka), m.group(0)) for m in HANDLER.finditer(tresc)]
    assert not znalezione, (
        f'{znalezione[:5]} — CSP blokuje onclick= itp.; uzyj data-on-click="funkcja" '
        "data-args='[...]' (static/js/base.js).")


def test_kazda_funkcja_z_data_on_istnieje():
    kod = '\n'.join(_czytaj(p) for p in SKRYPTY)
    nazwy = set()
    for sciezka in SZABLONY:
        nazwy |= set(DATA_ON.findall(_czytaj(sciezka)))
    for sciezka in SKRYPTY:
        nazwy |= set(DATA_ON.findall(_bez_komentarzy_js(_czytaj(sciezka))))
    assert len(nazwy) > 50
    brak = []
    for nazwa in sorted(nazwy):
        korzen = nazwa.split('.')[0]
        if '.' in nazwa:
            ok = re.search(rf'^window\.{korzen} = ', kod, re.M)
        else:
            # Tylko deklaracja function trafia do window (const/let nie).
            ok = re.search(rf'^(async )?function {nazwa}\(', kod, re.M)
        if not ok:
            brak.append(nazwa)
    assert not brak, f'data-on-* wskazuje na nieistniejace / nieglobalne funkcje: {brak}'


def test_data_args_w_szablonach_w_apostrofach():
    # tojson ucieka ' ale nie " — atrybut w cudzyslowie urwalby sie na pierwszym ".
    for sciezka in SZABLONY:
        assert 'data-args="' not in _czytaj(sciezka), os.path.basename(sciezka)


def test_skrypty_w_szablonach_maja_nonce():
    for sciezka in SZABLONY:
        for tag in re.findall(r'<script\b[^>]*>', _czytaj(sciezka)):
            if 'src=' in tag or 'type="application/json"' in tag:
                continue
            assert 'nonce="{{ csp_nonce() }}"' in tag, (os.path.basename(sciezka), tag)


class _Zbieracz(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skrypty, self.argumenty = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'script' and 'src' not in a and a.get('type') != 'application/json':
            self.skrypty.append(a.get('nonce'))
        if 'data-args' in a:
            self.argumenty.append(a['data-args'])


def _strony_get(app):
    for regula in app.url_map.iter_rules():
        if 'GET' not in regula.methods or regula.arguments:
            continue
        if regula.rule.startswith(('/api/', '/static')) or 'export' in regula.rule:
            continue
        yield regula.rule


def test_strony_maja_csp_z_nonce_i_poprawne_argumenty(admin_client, flask_app):
    sprawdzone = 0
    for url in _strony_get(flask_app):
        r = admin_client.get(url)
        if r.status_code != 200 or not r.mimetype == 'text/html':
            continue
        csp = r.headers['Content-Security-Policy']
        script_src = re.search(r'script-src ([^;]*)', csp).group(1)
        assert 'unsafe-inline' not in script_src, url
        z = _Zbieracz()
        z.feed(r.get_data(as_text=True))
        if z.skrypty:
            nonce = re.search(r"'nonce-([^']+)'", script_src).group(1)
            assert all(n == nonce for n in z.skrypty), url
        for arg in z.argumenty:
            assert isinstance(json.loads(arg), list), (url, arg)
        sprawdzone += 1
    assert sprawdzone > 20


def test_nonce_inny_na_kazde_zadanie(flask_app):
    from logistat.aplikacja import csp_nonce
    nonce = []
    for _ in range(2):
        with flask_app.test_request_context('/'):
            assert csp_nonce() == csp_nonce()
            nonce.append(csp_nonce())
    assert nonce[0] != nonce[1] and len(nonce[0]) >= 16
