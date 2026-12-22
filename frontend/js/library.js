
async function loadLibrary() {

    const response = await fetch("/api/library");

    const data = await response.json();

    const container = document.getElementById("tracks-container");

    container.innerHTML = "";

    for (const track of data.tracks) {

        const trackElement = document.createElement("div");

        trackElement.textContent = track.filename;

        container.appendChild(trackElement);
    }
}

loadLibrary();
