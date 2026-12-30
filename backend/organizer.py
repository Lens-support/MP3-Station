import os
import re
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LIBRARY_DIR = os.path.join(os.path.dirname(BASE_DIR), "storage", "library")
COVERS_DIR = os.path.join(os.path.dirname(BASE_DIR), "storage", "covers")

os.makedirs(COVERS_DIR, exist_ok=True)


def _clean(name):
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip() or "Inconnu"


def organize(path, meta):

    dossier = os.path.join(LIBRARY_DIR, _clean(meta["artist"]), _clean(meta["album"]))
    os.makedirs(dossier, exist_ok=True)

    titre = _clean(meta["title"])
    nom = f"{meta['track']:02d} - {titre}" if meta["track"] else titre

    dest = os.path.join(dossier, nom + ".mp3")
    i = 1
    while os.path.exists(dest):
        dest = os.path.join(dossier, f"{nom}_{i}.mp3")
        i += 1

    shutil.move(path, dest)
    return dest

def save_cover(album_id, cover):

    if not cover:
        return None

    extensions = {
        "image/jpeg": ".jpg",
        "image/png": ".png"
    }

    extension = extensions.get(cover["mime"])

    if not extension:
        return None

    filename = str(album_id) + extension

    cover_path = os.path.join(COVERS_DIR, filename)

    with open(cover_path, "wb") as file:
        file.write(cover["data"])

    return cover_path