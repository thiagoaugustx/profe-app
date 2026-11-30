
"use strict";

(() => {

    const toggle = document.querySelector(
        "[data-mobile-menu-toggle]"
    );

    const panel = document.getElementById(
        "sidebar-panel"
    );

    if (!toggle || !panel) {
        return;
    }

    const openIcon = toggle.querySelector(
        "[data-menu-open]"
    );

    const closeIcon = toggle.querySelector(
        "[data-menu-close]"
    );

    if (!openIcon || !closeIcon) {
        return;
    }

    const mobileViewport = window.matchMedia(
        "(max-width: 767px)"
    );

    function setMenu(open, restoreFocus = false) {

        const isMobile = mobileViewport.matches;

        const expanded = isMobile && open;

        panel.hidden = isMobile && !expanded;

        toggle.setAttribute(
            "aria-expanded",
            String(expanded)
        );

        toggle.setAttribute(
            "aria-label",
            expanded ? "Fechar menu" : "Abrir menu"
        );

        openIcon.toggleAttribute("hidden", expanded);
        closeIcon.toggleAttribute("hidden", !expanded);

        if (restoreFocus && isMobile) {
            toggle.focus();
        }

    }

    toggle.hidden = false;

    setMenu(false);

    toggle.addEventListener("click", () => {

        const expanded =
            toggle.getAttribute("aria-expanded") === "true";

        setMenu(!expanded);

    });

    document.addEventListener("keydown", (event) => {

        const expanded =
            toggle.getAttribute("aria-expanded") === "true";

        const focusInMenu =
            panel.contains(document.activeElement) ||
            document.activeElement === toggle;

        if (
            event.key === "Escape" &&
            expanded &&
            focusInMenu
        ) {

            event.preventDefault();

            setMenu(false, true);

        }

    });

    mobileViewport.addEventListener("change", () => {

        const focusInPanel =
            panel.contains(document.activeElement);

        setMenu(false, focusInPanel);

    });

})();
