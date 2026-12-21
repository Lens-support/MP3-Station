import os
import re
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LIBRARY_DIR = os.path.join(os.path.dirname(BASE_DIR), "Storage", "Library")


def _clean(name):
    # Retire les caractères interdits dans les noms de fichiers Windows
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