
const sidebar = document.getElementById("sidebar");
const sidebarToggle = document.getElementById("sidebar-toggle");


if (sidebar && sidebarToggle) {

   
    function toggleSidebar() {

        const isOpen = sidebar.classList.toggle("is-open");

        sidebarToggle.setAttribute("aria-expanded", isOpen);

        if (isOpen) {
            sidebarToggle.setAttribute("aria-label", "Fermer le menu");
        } else {
            sidebarToggle.setAttribute("aria-label", "Ouvrir le menu");
        }
    }

    
    function closeSidebar() {

        sidebar.classList.remove("is-open");

        sidebarToggle.setAttribute("aria-expanded", "false");
        sidebarToggle.setAttribute("aria-label", "Ouvrir le menu");
    }

    
    sidebarToggle.addEventListener("click", toggleSidebar);

    
    document.addEventListener("click", function (event) {

        const clickedInsideSidebar = sidebar.contains(event.target);
        const clickedToggle = sidebarToggle.contains(event.target);

        if (!clickedInsideSidebar && !clickedToggle) {
            closeSidebar();
        }
    });

    
    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            closeSidebar();
        }
    });
}
