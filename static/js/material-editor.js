
"use strict";

(function () {

    const form = document.querySelector(".editor-form");

    if (!form) {
        return;
    }

    const fieldNames = [
        "title",
        "subject",
        "material_type",
        "content",
    ];

    const fields = fieldNames.map(
        (name) => form.elements.namedItem(name)
    );

    if (fields.some((field) => !field)) {
        return;
    }

    const initialValues = fields.map(
        (field) => field.value
    );

    const hasUnsavedSubmission =
        form.dataset.editorUnsaved === "true";

    let isSubmitting = false;

    function hasChanges() {

        return hasUnsavedSubmission || fields.some(
            (field, index) =>
                field.value !== initialValues[index]
        );

    }

    function handleBeforeUnload(event) {

        if (!isSubmitting && hasChanges()) {

            event.preventDefault();
            event.returnValue = true;

        }

    }

    function updateProtection() {

        if (!isSubmitting && hasChanges()) {

            window.addEventListener(
                "beforeunload",
                handleBeforeUnload
            );

        } else {

            window.removeEventListener(
                "beforeunload",
                handleBeforeUnload
            );

        }

    }

    form.addEventListener(
        "input",
        updateProtection
    );

    form.addEventListener(
        "change",
        updateProtection
    );

    form.addEventListener("submit", function () {

        isSubmitting = true;

        updateProtection();

    });

    window.addEventListener("pageshow", function () {

        isSubmitting = false;

        updateProtection();

    });

    updateProtection();

})();
