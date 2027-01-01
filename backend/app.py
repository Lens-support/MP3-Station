import os
from flask import Flask, request, send_from_directory, jsonify, render_template
from importer import import_file
from database import init_db
from scanner import process_inbox
from flask import jsonify
from werkzeug.exceptions import RequestEntityTooLarge
from database import init_db, get_library_tracks, search_tracks

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")
LIBRARY_DIR = os.path.join(os.path.dirname(BASE_DIR), "storage", "library")
COVERS_DIR = os.path.join(os.path.dirname(BASE_DIR), "storage", "covers")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="", template_folder=FRONTEND_DIR)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()

    if not query:
        return send_from_directory(FRONTEND_DIR, "search-rslt.html")

    results = search_tracks(query)

    return render_template(
        "search-rslt.html",
        query=query,
        results=results
    )




@app.route("/upload", methods=["POST"])
def upload():

    f = request.files.get("file")

    if not f or f.filename == "":
        return "Aucun fichier sélectionné.", 400

    try:
        chemin = import_file(f)

    except ValueError as e:
        return str(e), 400

    resultats = process_inbox()

    traites = resultats["traites"]
    doublons = resultats["doublons"]
    erreurs = resultats["erreurs"]

    messages = []

    if traites:
        messages.append(
            f"{len(traites)} morceau(x) importé(s) avec succès."
        )

    if doublons:
        for fichier in doublons:
            messages.append(
                f"Import annulé : {fichier} existe déjà "
                "dans votre bibliothèque."
            )

    if erreurs:
        for erreur in erreurs:
            messages.append(
                f"Erreur avec {erreur['file']} : {erreur['error']}"
            )

    if not messages:
        messages.append("Aucun morceau n'a été traité.")

    return "\n".join(messages)



@app.route("/api/library")
def get_library():

    tracks = get_library_tracks()

    return jsonify({
        "tracks": [
            {
                "id": track[0],
                "title": track[1],
                "path": os.path.relpath(
                    track[2], LIBRARY_DIR
                ).replace("\\", "/"),
                "duration": track[3],
                "track_number": track[4],
                "artist": track[5],
                "album": track[6],
                "cover_path": track[7]
            }
            for track in tracks
        ]
    })

@app.route("/audio/<path:filename>")
def play_audio(filename):
    return send_from_directory(LIBRARY_DIR, filename)

@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(error):
    return "Fichier trop volumineux. Limite : 50 Mo.", 413

@app.route("/covers/<path:filename>")
def get_cover(filename):

    return send_from_directory(COVERS_DIR, filename)

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)




