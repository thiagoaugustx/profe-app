
"use strict";

const copyButton = document.getElementById("copy-button");
const materialContent = document.getElementById("material-content");
const copyStatus = document.getElementById("copy-status");

if (copyButton && materialContent && copyStatus) {

    copyButton.addEventListener("click", async () => {

        copyStatus.textContent = "";

        try {

            await navigator.clipboard.writeText(
                materialContent.value
            );

            copyStatus.textContent =
                "Conteúdo copiado com sucesso!";

        } catch (error) {

            materialContent.focus();
            materialContent.select();

            copyStatus.textContent =
                "Não foi possível copiar automaticamente. " +
                "Pressione Ctrl + C ou Command + C.";

        }

    });

}
