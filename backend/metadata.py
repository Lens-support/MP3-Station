import os
from mutagen import File


def extract_metadata(path):
    audio = File(path, easy=True)

    def tag(key, default=""):
        return audio.get(key, [default])[0]

    try:
        track = int(tag("tracknumber", "0").split("/")[0])
    except ValueError:
        track = 0

    return {
        "title": tag("title", os.path.splitext(os.path.basename(path))[0]),
        "artist": tag("artist", "Artiste inconnu"),
        "album": tag("album", "Album inconnu"),
        "genre": tag("genre"),
        "year": tag("date")[:4],
        "track": track,
        "duration": round(audio.info.length),
    }

def extract_cover(path):
    audio = File(path)

    if audio is None or audio.tags is None:
        return None

    covers = audio.tags.getall("APIC")

    if not covers:
        return None

    cover = covers[0]

    if not cover.data:
        return None

    return {
        "data": cover.data,
        "mime": cover.mime
    }

