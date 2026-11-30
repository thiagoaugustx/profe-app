
"use strict";

(() => {

    const passwordInput = document.getElementById(
        "id_password"
    );

    const toggleButton = document.querySelector(
        "[data-password-toggle]"
    );

    if (!passwordInput || !toggleButton) {
        return;
    }

    const showIcon = toggleButton.querySelector(
        "[data-password-show]"
    );

    const hideIcon = toggleButton.querySelector(
        "[data-password-hide]"
    );

    if (!showIcon || !hideIcon) {
        return;
    }

    passwordInput.parentElement.classList.add(
        "login-password--enhanced"
    );

    toggleButton.hidden = false;

    toggleButton.addEventListener("click", () => {

        const isVisible = passwordInput.type === "text";

        passwordInput.type = isVisible
            ? "password"
            : "text";

        toggleButton.setAttribute(
            "aria-label",
            isVisible
                ? "Mostrar senha"
                : "Ocultar senha"
        );

        showIcon.toggleAttribute("hidden", !isVisible);
        hideIcon.toggleAttribute("hidden", isVisible);

    });

})();
