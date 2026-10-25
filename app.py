"""Istoria României: a demo learning app (Flask backend).

Run:  python app.py   →  http://127.0.0.1:5050
"""

from __future__ import annotations

import os
import unicodedata
from copy import deepcopy

from flask import Flask, Response, abort, jsonify, render_template, request

import art

app = Flask(__name__)

# --------------------------------------------------------------------------
# Demo data. Kept in memory so progress changes last for the server's lifetime.
# --------------------------------------------------------------------------

USER = {
    "name": "Andrei Popescu",
    "first_name": "Andrei",
    "bio": "România - O istorie. O identitate.",
    "level": 7,
    "xp": 2340,
    "xp_next": 3000,
    "streak_days": 12,
    "reading_progress": 68,
    "current_chapter": 3,
}

ERAS = [
    {"id": "all", "label": "Toate"},
    {"id": "antichitate", "label": "Antichitate"},
    {"id": "ev-mediu", "label": "Ev Mediu"},
    {"id": "moderna", "label": "Modernă"},
    {"id": "contemporana", "label": "Contemporană"},
]

CHAPTERS = [
    {
        "id": 1,
        "slug": "dacii",
        "title": "Dacii",
        "dates": "cca. 500 î.Hr. – 106 d.Hr.",
        "era": "antichitate",
        "progress": 100,
        "summary": "Strămoșii noștri geto-daci, un popor de luptători și agricultori din spațiul carpato-danubian.",
        "body": [
            "Geto-dacii erau ramura nordică a marelui neam al tracilor. Herodot îi numea „cei mai viteji și mai drepți dintre traci”.",
            "Sub regele Burebista (82–44 î.Hr.), dacii au format un stat puternic, întins de la Dunărea de mijloc până la Marea Neagră. Apogeul a venit sub Decebal, care a ținut piept Imperiului Roman în două războaie.",
        ],
        "facts": [
            "Capitala: Sarmizegetusa Regia, în Munții Orăștiei",
            "Zeitatea supremă: Zalmoxis",
            "Simbol de luptă: stindardul Draco, cap de lup cu trup de șarpe",
        ],
    },
    {
        "id": 2,
        "slug": "romani",
        "title": "Romanii în Dacia",
        "dates": "106 – 271",
        "era": "antichitate",
        "progress": 100,
        "summary": "Cucerirea romană și nașterea poporului daco-roman.",
        "body": [
            "După războaiele din 101–102 și 105–106, împăratul Traian transformă Dacia în provincie romană. Columna lui Traian din Roma povestește, în piatră, aceste campanii.",
            "Coloniștii aduși din tot imperiul, limba latină și orașele noi au pus bazele romanizării, procesul din care avea să se nască limba română.",
        ],
        "facts": [
            "Capitala provinciei: Ulpia Traiana Sarmizegetusa",
            "Retragerea aureliană: anul 271",
            "Romanizarea a continuat și după retragerea administrației",
        ],
    },
    {
        "id": 3,
        "slug": "evul-mediu-timpuriu",
        "title": "Evul Mediu timpuriu",
        "dates": "271 – 1000",
        "era": "ev-mediu",
        "progress": 40,
        "summary": "Secolele migrațiilor și formarea poporului român.",
        "body": [
            "După retragerea romanilor, populația daco-romană a rămas în vetrele ei, trecând prin valurile migrațiilor: goți, huni, gepizi, avari, slavi și, mai târziu, maghiari și pecenegi.",
            "În această perioadă se încheie etnogeneza românească, iar creștinismul de limbă latină devine parte din identitatea comunităților locale.",
        ],
        "facts": [
            "Primele formațiuni: cnezate și voievodate locale",
            "Cultura Dridu: civilizația românilor din secolele VIII–XI",
            "Creștinismul s-a răspândit „de jos în sus”, în limba latină",
        ],
    },
    {
        "id": 4,
        "slug": "tarile-romane",
        "title": "Țările Române",
        "dates": "1000 – 1600",
        "era": "ev-mediu",
        "progress": 0,
        "summary": "Întemeierea Țării Românești, a Moldovei și lupta pentru independență.",
        "body": [
            "Basarab I câștigă la Posada (1330) independența Țării Românești, iar Bogdan I face același lucru pentru Moldova în 1359. Transilvania rămâne voievodat în cadrul regatului maghiar.",
            "Domnitori precum Mircea cel Bătrân, Vlad Țepeș și Ștefan cel Mare apără țările de expansiunea otomană. În 1600, Mihai Viteazul unește pentru scurt timp cele trei țări.",
        ],
        "facts": [
            "Bătălia de la Vaslui (1475): marea victorie a lui Ștefan cel Mare",
            "Castelul Bran: fortăreață de vamă ridicată în 1377",
            "Prima unire a celor trei țări: Mihai Viteazul, 1600",
        ],
    },
    {
        "id": 5,
        "slug": "epoca-moderna",
        "title": "Epoca modernă",
        "dates": "1600 – 1918",
        "era": "moderna",
        "progress": 0,
        "summary": "De la domniile fanariote la Unirea Mică, Independență și Marea Unire.",
        "body": [
            "Revoluțiile de la 1821 și 1848 aduc ideile naționale moderne. În 1859, Alexandru Ioan Cuza este ales domn în Moldova și în Țara Românească: se naște România.",
            "Independența este cucerită pe câmpul de luptă în 1877–1878, iar în 1881 România devine regat. Războiul de reîntregire se încheie cu Marea Unire de la 1 Decembrie 1918.",
        ],
        "facts": [
            "Unirea Principatelor: 24 ianuarie 1859",
            "Coroana de oțel, turnată dintr-un tun capturat la Plevna",
            "Ziua Națională: 1 Decembrie",
        ],
    },
    {
        "id": 6,
        "slug": "romania-contemporana",
        "title": "România contemporană",
        "dates": "1918 – prezent",
        "era": "contemporana",
        "progress": 0,
        "summary": "România Mare, comunismul, Revoluția din 1989 și integrarea europeană.",
        "body": [
            "Perioada interbelică este o epocă de înflorire culturală. După Al Doilea Război Mondial urmează patru decenii de regim comunist, încheiate de Revoluția din decembrie 1989.",
            "România revenită la democrație aderă la NATO în 2004 și la Uniunea Europeană în 2007.",
        ],
        "facts": [
            "Ateneul Român: simbol al culturii românești, inaugurat în 1888",
            "Revoluția Română: decembrie 1989",
            "Membru UE din 1 ianuarie 2007",
        ],
    },
]

GAMES = [
    {
        "id": "puzzle",
        "tag": "Puzzle",
        "title": "Puzzle istoric",
        "description": "Reconstituie evenimentele importante din trecut.",
        "cta": "Joacă acum",
        "players": 1284,
    },
    {
        "id": "quiz",
        "tag": "Quiz",
        "title": "Quiz rapid",
        "description": "Testează-ți cunoștințele despre istoria României.",
        "cta": "Începe",
        "players": 3410,
    },
    {
        "id": "diferente",
        "tag": "Observație",
        "title": "Găsește diferențele",
        "description": "Compară imaginile și descoperă detaliile ascunse.",
        "cta": "Joacă acum",
        "players": 962,
    },
    {
        "id": "memorie",
        "tag": "Creier",
        "title": "Memorie vizuală",
        "description": "Reține și potrivește imaginile corecte.",
        "cta": "Începe",
        "players": 1507,
    },
]

QUIZ = [
    {
        "question": "Cine a fost regele dac învins de Traian în 106?",
        "options": ["Burebista", "Decebal", "Dromihete", "Zalmoxis"],
        "answer": 1,
    },
    {
        "question": "În ce an a avut loc Unirea Principatelor?",
        "options": ["1848", "1877", "1859", "1918"],
        "answer": 2,
    },
    {
        "question": "Ce domnitor a unit pentru prima dată cele trei Țări Române?",
        "options": ["Ștefan cel Mare", "Mircea cel Bătrân", "Vlad Țepeș", "Mihai Viteazul"],
        "answer": 3,
    },
    {
        "question": "Unde se afla capitala Daciei romane?",
        "options": ["Ulpia Traiana Sarmizegetusa", "Apulum", "Napoca", "Tomis"],
        "answer": 0,
    },
    {
        "question": "Când a aderat România la Uniunea Europeană?",
        "options": ["2004", "2007", "1999", "2010"],
        "answer": 1,
    },
]

ACHIEVEMENTS = [
    {"icon": "shield", "title": "Urmaș al dacilor", "description": "Ai terminat capitolul Dacii.", "unlocked": True},
    {"icon": "column", "title": "Legionar", "description": "Ai terminat capitolul Romanii în Dacia.", "unlocked": True},
    {"icon": "flame", "title": "Serie de 7 zile", "description": "Ai învățat 7 zile la rând.", "unlocked": True},
    {"icon": "puzzle", "title": "Maestru al puzzle-ului", "description": "Rezolvă 10 puzzle-uri istorice.", "unlocked": False},
    {"icon": "crown", "title": "Cronicar", "description": "Termină toate cele 6 capitole.", "unlocked": False},
    {"icon": "target", "title": "Scor perfect", "description": "Răspunde corect la toate întrebările unui quiz.", "unlocked": False},
]

NOTIFICATIONS = [
    {"title": "Capitol nou deblocat", "text": "Evul Mediu timpuriu te așteaptă.", "time": "acum 2 ore"},
    {"title": "Realizare obținută", "text": "Ai primit insigna „Serie de 7 zile”.", "time": "ieri"},
    {"title": "Provocarea săptămânii", "text": "Quiz rapid: 10 întrebări despre Marea Unire.", "time": "acum 3 zile"},
]


def _status(progress: int) -> str:
    if progress >= 100:
        return "complete"
    return "in-progress" if progress > 0 else "not-started"


def chapter_view(chapter: dict) -> dict:
    view = deepcopy(chapter)
    view["status"] = _status(chapter["progress"])
    view["image"] = f"/static/img/era-{chapter['slug']}.webp"
    return view


def _fold(text: str) -> str:
    """Lowercase and strip diacritics so 'tari' matches 'Țările'."""
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def _find_chapter(chapter_id: int) -> dict:
    chapter = next((c for c in CHAPTERS if c["id"] == chapter_id), None)
    if chapter is None:
        abort(404)
    return chapter


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------


@app.route("/")
def index():
    return render_template(
        "index.html",
        user=USER,
        eras=ERAS,
        chapters=[chapter_view(c) for c in CHAPTERS],
        games=GAMES,
        achievements=ACHIEVEMENTS,
        notifications=NOTIFICATIONS,
        total_chapters=len(CHAPTERS),
    )


@app.route("/art/<name>.svg")
def artwork(name: str):
    svg = art.render(name)
    if svg is None:
        abort(404)
    return Response(svg, mimetype="image/svg+xml", headers={"Cache-Control": "public, max-age=3600"})


# --------------------------------------------------------------------------
# JSON API
# --------------------------------------------------------------------------


@app.get("/api/chapters")
def api_chapters():
    era = request.args.get("era", "all")
    items = [chapter_view(c) for c in CHAPTERS if era == "all" or c["era"] == era]
    return jsonify(items)


@app.get("/api/chapters/<int:chapter_id>")
def api_chapter(chapter_id: int):
    return jsonify(chapter_view(_find_chapter(chapter_id)))


@app.post("/api/chapters/<int:chapter_id>/progress")
def api_chapter_progress(chapter_id: int):
    chapter = _find_chapter(chapter_id)
    payload = request.get_json(silent=True) or {}
    try:
        progress = int(payload.get("progress", 100))
    except (TypeError, ValueError):
        abort(400)
    chapter["progress"] = max(0, min(100, progress))
    USER["reading_progress"] = max(
        USER["reading_progress"], round(sum(c["progress"] for c in CHAPTERS) / len(CHAPTERS))
    )
    return jsonify({"chapter": chapter_view(chapter), "reading_progress": USER["reading_progress"]})


@app.get("/api/games")
def api_games():
    return jsonify(GAMES)


@app.get("/api/quiz")
def api_quiz():
    return jsonify(QUIZ)


@app.get("/api/search")
def api_search():
    query = _fold(request.args.get("q", "").strip())
    if len(query) < 2:
        return jsonify([])
    results = []
    for c in CHAPTERS:
        haystack = _fold(" ".join([c["title"], c["dates"], c["summary"], *c["body"], *c["facts"]]))
        if query in haystack:
            results.append({"type": "chapter", "id": c["id"], "title": c["title"], "subtitle": c["dates"]})
    for g in GAMES:
        if query in _fold(g["title"] + " " + g["description"]):
            results.append({"type": "game", "id": g["id"], "title": g["title"], "subtitle": g["tag"]})
    return jsonify(results[:8])


if __name__ == "__main__":
    # 5000 is taken by AirPlay Receiver on macOS, so default to 5050.
    app.run(debug=True, port=int(os.environ.get("PORT", 5050)))
