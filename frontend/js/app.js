const input = document.getElementById("file");

input.addEventListener("change", function () {
    const file = input.files[0];

    if (!file) {
        return;
    }

    const MAX_SIZE = 50 * 1024 * 1024;
    if (file.size > MAX_SIZE) {
        alert("File size is too large.");
        input.value = "";
    }
});
