
/* ========================================
   PROFÊ — GERENCIAMENTO DE TEMAS
   DEC-004
   ======================================== */

"use strict";

(() => {

    const STORAGE_KEY = "profe:theme";

    const VALID_THEMES = [
        "light",
        "dark",
        "system"
    ];

    const THEME_LABELS = {
        light: "Claro",
        dark: "Escuro",
        system: "Automático"
    };

    const root = document.documentElement;

    const systemTheme = window.matchMedia(
        "(prefers-color-scheme: dark)"
    );

    /* Recuperar preferência */

    function getPreference() {

        try {

            const savedTheme = localStorage.getItem(STORAGE_KEY);

            if (VALID_THEMES.includes(savedTheme)) {
                return savedTheme;
            }

        } catch {
            // O armazenamento pode estar indisponível.
        }

        return "system";

    }

    let preference = getPreference();

    /* Identificar tema efetivo */

    function getEffectiveTheme(theme) {

        if (theme === "system") {

            return systemTheme.matches
                ? "dark"
                : "light";

        }

        return theme;

    }

    /* Atualizar seletor */

    function updateControls() {

        document
            .querySelectorAll("[data-theme-option]")
            .forEach((button) => {

                const selected =
                    button.dataset.themeOption === preference;

                button.setAttribute(
                    "aria-pressed",
                    String(selected)
                );

            });

        document
            .querySelectorAll("[data-theme-label]")
            .forEach((label) => {

                label.textContent =
                    `Aparência: ${THEME_LABELS[preference]}`;

            });

    }

    /* Aplicar tema */

    function applyTheme() {

        const effectiveTheme = getEffectiveTheme(preference);

        root.dataset.theme = effectiveTheme;
        root.dataset.themePreference = preference;

        const themeColor = document.querySelector(
            'meta[name="theme-color"]'
        );

        if (themeColor) {

            themeColor.content = effectiveTheme === "dark"
                ? "#121C1B"
                : "#0D4E49";

        }

        updateControls();

    }

    /* Alterar e salvar preferência */

    function setPreference(theme) {

        if (!VALID_THEMES.includes(theme)) {
            return;
        }

        preference = theme;

        try {

            localStorage.setItem(STORAGE_KEY, theme);

        } catch {
            // O tema continua funcionando sem persistência.
        }

        applyTheme();

    }

    /* Aplicação antes da renderização */

    applyTheme();

    /* Acompanhar mudanças no sistema operacional */

    systemTheme.addEventListener("change", () => {

        if (preference === "system") {
            applyTheme();
        }

    });

    /* Sincronizar outras abas do navegador */

    window.addEventListener("storage", (event) => {

        if (event.key === STORAGE_KEY || event.key === null) {

            preference = getPreference();

            applyTheme();

        }

    });

    /* Inicializar seletor */

    document.addEventListener("DOMContentLoaded", () => {

        const pickers = document.querySelectorAll(
            "[data-theme-picker]"
        );

        pickers.forEach((picker) => {

            const trigger = picker.querySelector("summary");

            picker.hidden = false;

            picker
                .querySelectorAll("[data-theme-option]")
                .forEach((button) => {

                    button.addEventListener("click", () => {

                        setPreference(
                            button.dataset.themeOption
                        );

                        picker.open = false;

                        trigger.focus();

                    });

                });

            /* Fechar ao pressionar Escape */

            picker.addEventListener("keydown", (event) => {

                if (event.key === "Escape" && picker.open) {

                    event.preventDefault();

                    picker.open = false;

                    trigger.focus();

                }

            });

            /* Fechar ao clicar fora */

            document.addEventListener("click", (event) => {

                if (!picker.contains(event.target)) {

                    picker.open = false;

                }

            });

        });

        updateControls();

    });

})();
