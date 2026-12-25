import os
from flask import Flask, request, send_from_directory
from importer import import_file
from database import init_db
from scanner import process_inbox
from flask import jsonify
from werkzeug.exceptions import RequestEntityTooLarge

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")
LIBRARY_DIR = os.path.join(os.path.dirname(BASE_DIR), "storage", "library")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    if not f or f.filename == "":
        return "Aucun fichier", 400

    try:
        chemin = import_file(f)
    except ValueError as e:
        return str(e), 400

    resultats = process_inbox()

    if not resultats:
        return "Fichier importé, mais aucun morceau traité.", 500

    return f"Importé et organisé : {os.path.basename(chemin)}"


@app.route("/api/library")
def get_library():

    tracks = []

    for root, dirs, files in os.walk(LIBRARY_DIR):
        for filename in files:

            if filename.lower().endswith(".mp3"):

                full_path = os.path.join(root, filename)

                relative_path = os.path.relpath(
                    full_path,
                    LIBRARY_DIR
                )

                tracks.append({
                    "filename": filename,
                    "path": relative_path.replace("\\", "/")
                })

    return jsonify({"tracks": tracks})

@app.route("/audio/<path:filename>")
def play_audio(filename):
    return send_from_directory(LIBRARY_DIR, filename)

@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(error):
    return "Fichier trop volumineux. Limite : 50 Mo.", 413


if __name__ == "__main__":
    init_db()
    app.run(debug=True)




