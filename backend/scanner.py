import os
from importer import INBOX_DIR
from metadata import extract_metadata
from database import add_track, update_path
from organizer import organize


def scan_inbox():
    return [
        os.path.join(INBOX_DIR, f)
        for f in sorted(os.listdir(INBOX_DIR))
        if f.lower().endswith(".mp3")
    ]

def process_inbox():
    traites = []
    for path in scan_inbox():
        try:
            meta = extract_metadata(path)
            track_id = add_track(meta, path)
            new_path = organize(path, meta)
            update_path(track_id, new_path)
            traites.append(new_path)
        except Exception as e:
            print(f"Erreur sur {path} : {e}")
    return traites