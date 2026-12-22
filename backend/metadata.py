import os
from mutagen.mp3 import MP3


def extract_metadata(path):
    audio = MP3(path, easy=True)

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

