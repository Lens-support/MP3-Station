

function formatTrackDuration(seconds) {

    if (!Number.isFinite(seconds)) {
        return "";
    }

    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);

    return minutes + ":" + String(remainingSeconds).padStart(2, "0");
}



function createTrackCard(track) {

    const card = document.createElement("article");
    card.className = "track-card";

    
    const cover = document.createElement("div");
cover.className = "track-cover";

if (track.cover_path) {

    const image = document.createElement("img");

    const filename = track.cover_path.split(/[\\/]/).pop();

    image.src = "/covers/" + encodeURIComponent(filename);
    image.alt = "Pochette de " + (track.album || "cet album");

    image.onerror = function() {
        cover.textContent = "♪";
    };

    cover.appendChild(image);

} else {
    cover.textContent = "♪";
}

    
    const info = document.createElement("div");
    info.className = "track-info";

    const title = document.createElement("h3");
    title.className = "track-title";
    title.textContent = track.title || "Titre inconnu";

    const artist = document.createElement("p");
    artist.className = "track-artist";
    artist.textContent = track.artist || "Artiste inconnu";

    const album = document.createElement("p");
    album.className = "track-album";
    album.textContent = track.album || "Album inconnu";

    info.appendChild(title);
    info.appendChild(artist);
    info.appendChild(album);

    
    const duration = document.createElement("span");
    duration.className = "track-duration";
    duration.textContent = formatTrackDuration(track.duration);

    
    const playButton = document.createElement("button");
    playButton.className = "track-play";
    playButton.type = "button";
    playButton.textContent = "▶";
    playButton.setAttribute("aria-label", "Lire " + (track.title || "ce morceau"));

    playButton.addEventListener("click", function() {

        const encodedPath = track.path
            .split("/")
            .map(encodeURIComponent)
            .join("/");

        const audioUrl = "/audio/" + encodedPath;

        window.loadTrack(audioUrl, track.title || "Titre inconnu");
    });

    
    card.appendChild(cover);
    card.appendChild(info);
    card.appendChild(duration);
    card.appendChild(playButton);

    return card;
}



async function loadLibrary() {

    const container = document.getElementById("tracks-container");

    try {

        const response = await fetch("/api/library");

        if (!response.ok) {
            throw new Error("Impossible de charger la bibliothèque");
        }

        const data = await response.json();

        container.innerHTML = "";

        if (!Array.isArray(data.tracks) || data.tracks.length === 0) {

            container.textContent = "Ta bibliothèque est vide.";
            return;
        }

        for (const track of data.tracks) {

            const card = createTrackCard(track);
            container.appendChild(card);
        }

    } catch (error) {

        console.error("Erreur bibliothèque :", error);
        container.textContent = "Impossible de charger les morceaux.";
    }
}


// Lancement
loadLibrary();
