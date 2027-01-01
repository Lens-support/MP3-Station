import os
import hashlib

from importer import INBOX_DIR
from metadata import extract_metadata, extract_cover
from database import add_track, update_path, update_album_cover, get_album_cover
from organizer import organize, save_cover
from database import (
    add_track,
    update_path,
    update_album_cover,
    get_album_cover,
    DuplicateTrackError
)


def scan_inbox():
    return [
        os.path.join(INBOX_DIR, f)
        for f in sorted(os.listdir(INBOX_DIR))
        if f.lower().endswith(".mp3")
    ]

def calculate_sha256(path):

    sha256 = hashlib.sha256()

    with open(path, "rb") as file:

        while True:
            chunk = file.read(4096)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()


def process_inbox():

    traites = []
    doublons = []
    erreurs = []

    for path in scan_inbox():

        try:
            meta = extract_metadata(path)

            sha256 = calculate_sha256(path)

            try:
                track_id, album_id = add_track(meta, path, sha256)

            except DuplicateTrackError:
                os.remove(path)
                doublons.append(os.path.basename(path))
                continue

            if not get_album_cover(album_id):

                cover = extract_cover(path)

                if cover:
                    cover_path = save_cover(album_id, cover)

                    if cover_path:
                        update_album_cover(album_id, cover_path)

            new_path = organize(path, meta)

            update_path(track_id, new_path)

            traites.append(new_path)

        except Exception as e:
            erreurs.append({
                "file": os.path.basename(path),
                "error": str(e)
            })

            print(f"Erreur sur {path} : {e}")

    return {
        "traites": traites,
        "doublons": doublons,
        "erreurs": erreurs
    }
