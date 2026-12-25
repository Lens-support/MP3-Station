
async function loadLibrary() {

    const response = await fetch("/api/library");

    if (!response.ok) {
        throw new Error("Impossible de charger la bibliothèque");
    }

    const data = await response.json();

    const container = document.getElementById("tracks-container");
    const player = document.getElementById("audio-player");

    container.innerHTML = "";

    for (const track of data.tracks) {

        const trackElement = document.createElement("button");

        trackElement.className = "track-item";
        trackElement.textContent = track.filename;


        trackElement.addEventListener("click", function() {

            const encodedPath = track.path
                .split("/")
                .map(encodeURIComponent)
                .join("/");

            const audioUrl = "/audio/" + encodedPath;

            loadTrack(audioUrl, track.filename);
        });


        container.appendChild(trackElement);
    }
}

loadLibrary().catch(error => {
    console.error(error);
});
