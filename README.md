# Istoria României — demo

An interactive demo for learning Romanian history, styled as warm "liquid glass".
Flask backend, plain HTML/CSS/JS frontend. Photos live in `static/img/`; the avatar is drawn as SVG in Python.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
```

Open http://127.0.0.1:5050 (port 5000 is taken by AirPlay on macOS; override with `PORT=...`).

## Deploy (VPS)

Same pattern as the other apps on `46.225.226.107`: Docker on the shared `proxy` network, Caddy from `/opt/COC_statistic` for HTTPS.

```bash
chmod +x deploy/publish.sh
./deploy/publish.sh --setup   # first time (creates /opt/roistorie + Caddy block)
./deploy/publish.sh           # later updates
```

Live: https://roistorie.duckdns.org

## Layout

| Path | What it is |
| --- | --- |
| `app.py` | Flask app: page route, demo data, JSON API |
| `art.py` | Procedural SVG illustrations served at `/art/<name>.svg` (only the avatar is still used) |
| `static/img/` | Hero, chapter, game, footer and logo images (web-sized WebP/PNG) |
| `templates/index.html` | All views (Acasă, Capitole, Jocuri, Quiz-uri, Realizări, Profil) |
| `templates/_icons.html` | Inline line-icon set |
| `static/css/style.css` | The glass design system and responsive layout |
| `static/js/app.js` | View switching, filters, chapter modal, search, notifications, quiz |

## API

- `GET /api/chapters?era=antichitate` lists chapters, optionally filtered by era
- `GET /api/chapters/<id>` returns one chapter (summary, paragraphs, key facts)
- `POST /api/chapters/<id>/progress` with `{"progress": 100}` updates reading progress (in memory)
- `GET /api/games` lists the game cards
- `GET /api/quiz` returns the quiz questions
- `GET /api/search?q=stefan` searches chapters and games, ignoring diacritics

Data lives in memory, so progress resets when the server restarts.
