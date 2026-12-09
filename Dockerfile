FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Aplikacja nie dziala jako root (audyt 2026-12-09): niczego nie zapisuje na dysk
# (logi -> stderr, dane -> Postgres), wiec kod zostaje wlasnoscia roota i tylko
# do odczytu dla uzytkownika `app`. `--no-control-socket` w CMD: gunicorn 27 zaklada
# gniazdo sterujace w katalogu domowym (tu go nie ma, a nie uzywamy `gunicornc`).
RUN useradd --system --no-create-home --uid 10001 app
USER app

EXPOSE 5000

# /login nie dotyka bazy — sprawdza, ze gunicorn i aplikacja odpowiadaja.
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/login', timeout=4)" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--worker-class", "gthread", "--threads", "4", "--timeout", "120", "--access-logfile", "-", "--error-logfile", "-", "--no-control-socket", "app:app"]
