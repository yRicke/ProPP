(() => {
    "use strict";

    function initTrainingWeek() {
        const options = document.querySelector(".plan-options");
        if (!options) return;
        const buttons = [...options.querySelectorAll("button")];

        function showPlan(selected) {
            for (const button of buttons) {
                const sheet = document.getElementById(button.getAttribute("aria-controls"));
                button.setAttribute("aria-pressed", button === selected);
                sheet.setAttribute("aria-hidden", button !== selected);
            }
        }

        for (const button of buttons) {
            button.addEventListener("click", () => showPlan(button));
        }
        showPlan(buttons[0]);
        options.hidden = false;
    }

    // A change above the closing panel moves its scroll trigger.
    if (window.ScrollTrigger) {
        let refreshTimer;
        function scheduleRefresh() {
            clearTimeout(refreshTimer);
            refreshTimer = setTimeout(() => window.ScrollTrigger.refresh(), 300);
        }
        document.querySelectorAll(".faq-item, .mentor-details, .story details").forEach((item) => {
            item.addEventListener("toggle", scheduleRefresh);
        });
    }

    initTrainingWeek();
})();
