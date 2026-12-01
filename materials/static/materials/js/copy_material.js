
"use strict";

(function () {

    const copyButton = document.getElementById("copy-button");
    const materialContent = document.getElementById("material-content");
    const copyStatus = document.getElementById("copy-status");

    if (!copyButton || !materialContent || !copyStatus) {
        return;
    }

    let isCopying = false;

    function showStatus(message, state) {

        copyStatus.dataset.state = state;
        copyStatus.textContent = message;

    }

    function selectContent() {

        materialContent.focus();
        materialContent.select();

        materialContent.setSelectionRange(
            0,
            materialContent.value.length
        );

    }

    copyButton.addEventListener("click", async function () {

        if (isCopying) {
            return;
        }

        isCopying = true;

        copyStatus.textContent = "";
        delete copyStatus.dataset.state;

        try {

            if (
                !navigator.clipboard ||
                typeof navigator.clipboard.writeText !== "function"
            ) {
                throw new Error("Clipboard API indisponível.");
            }

            await navigator.clipboard.writeText(
                materialContent.value
            );

            showStatus(
                "Conteúdo copiado com sucesso! " +
                "Cole-o no editor de sua preferência.",
                "success"
            );

        } catch {

            selectContent();

            showStatus(
                "Não foi possível copiar automaticamente. " +
                "Use Ctrl + C, Command + C ou a opção " +
                "Copiar do seu dispositivo.",
                "error"
            );

        } finally {

            isCopying = false;

        }

    });

})();
