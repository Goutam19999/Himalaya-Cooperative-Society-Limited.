document.addEventListener("DOMContentLoaded", function () {
    function updatePhoneNumberHeadings() {
        document.querySelectorAll('[data-contentpath$="phone_numbers"] .sequence-member').forEach((block, index) => {
            const heading = block.querySelector(".sequence-member__title");
            if (heading) {
                if (index === 0) {
                    heading.textContent = "Phone Number (सूचना अधिकारी)";
                } else {
                    heading.textContent = `Phone Number ${index}`;
                }
            }
        });
    }

    updatePhoneNumberHeadings();
    document.body.addEventListener("w-formset:added", updatePhoneNumberHeadings);
});
