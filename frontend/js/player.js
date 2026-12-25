
const audio = document.getElementById("audio-player");
const player = document.querySelector(".mp3");


const toggle = player.querySelector(".toggle");
const title = player.querySelector(".title");
const now = player.querySelector(".now");
const total = player.querySelector(".total");
const seek = player.querySelector(".seek");
const bar = player.querySelector(".bar");
const knob = player.querySelector(".knob");



function formatTime(seconds) {

    if (!Number.isFinite(seconds)) {
        return "0:00";
    }

    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);

    return minutes + ":" + String(remainingSeconds).padStart(2, "0");
}



function updatePlayButton() {

    const isPlaying = !audio.paused;

    player.classList.toggle("playing", isPlaying);

    toggle.setAttribute(
        "aria-label",
        isPlaying ? "Pause" : "Lecture"
    );
}



function togglePlayback() {

    if (!audio.src) {
        return;
    }

    if (audio.paused) {
        audio.play().catch(error => {
            console.error("Erreur de lecture :", error);
        });
    } else {
        audio.pause();
    }
}

toggle.addEventListener("click", togglePlayback);

toggle.addEventListener("keydown", function(event) {

    if (event.key === "Enter" || event.key === " ") {

        event.preventDefault();
        togglePlayback();
    }
});



audio.addEventListener("play", updatePlayButton);
audio.addEventListener("pause", updatePlayButton);
audio.addEventListener("ended", updatePlayButton);
audio.addEventListener("loadedmetadata", function() {

    total.textContent = formatTime(audio.duration);
});

audio.addEventListener("timeupdate", function() {

    now.textContent = formatTime(audio.currentTime);

    if (!Number.isFinite(audio.duration) || audio.duration <= 0) {
        return;
    }

    const progress = audio.currentTime / audio.duration;
    const width = progress * 270;

    bar.setAttribute("width", width);
    knob.setAttribute("cx", 150 + width);

    seek.setAttribute(
        "aria-valuenow",
        Math.round(progress * 100)
    );
});

seek.addEventListener("click", function(event) {

    if (!Number.isFinite(audio.duration)) {
        return;
    }

    const bounds = seek.getBoundingClientRect();
    const position = (event.clientX - bounds.left) / bounds.width;
    const progress = Math.max(0, Math.min(1, position));

    audio.currentTime = progress * audio.duration;
});

seek.addEventListener("keydown", function(event) {

    if (!Number.isFinite(audio.duration)) {
        return;
    }

    if (event.key === "ArrowRight") {
        audio.currentTime = Math.min(audio.duration, audio.currentTime + 5);
    }

    if (event.key === "ArrowLeft") {
        audio.currentTime = Math.max(0, audio.currentTime - 5);
    }
});

function loadTrack(url, trackTitle) {

    audio.src = url;
    title.textContent = trackTitle;

    audio.load();

    audio.play().catch(error => {
        console.error("Erreur de lecture :", error);
    });
}

window.loadTrack = loadTrack;
