import os
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
INBOX_DIR = os.path.join(PROJECT_ROOT, "storage", "inbox")
os.makedirs(INBOX_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".mp3"}


def import_file(file_storage):

    nom = secure_filename(file_storage.filename)
    if not nom:
        raise ValueError("Nom de fichier invalide")

    ext = os.path.splitext(nom)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Extension non autorisée : {ext}")

    chemin = os.path.join(INBOX_DIR, nom)


    base, ext = os.path.splitext(nom)
    i = 1
    while os.path.exists(chemin):
        chemin = os.path.join(INBOX_DIR, f"{base}_{i}{ext}")
        i += 1

    file_storage.save(chemin)
    return chemin