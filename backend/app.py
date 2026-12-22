import os
from flask import Flask, request, send_from_directory
from importer import import_file
from database import init_db
from scanner import process_inbox

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")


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
    process_inbox()

    resultats = process_inbox()

    if not resultats:
        return "Fichier importé, mais aucun morceau traité.", 500

    return f"Importé et organisé : {os.path.basename(chemin)}"






if __name__ == "__main__":
    init_db()
    app.run(debug=True)



