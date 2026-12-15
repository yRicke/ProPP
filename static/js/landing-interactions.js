(() => {
    "use strict";

    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

    function initTestimonials() {
        const track = document.querySelector("[data-carousel]");
        const previous = document.querySelector("[data-carousel-prev]");
        const next = document.querySelector("[data-carousel-next]");
        const position = document.querySelector("[data-carousel-position]");
        const controls = document.querySelector("[data-carousel-controls]");
        if (!track || !previous || !next || !position || !controls) return;

        const slides = [...track.children];
        const pad = (value) => String(value).padStart(2, "0");

        function update() {
            const viewport = track.getBoundingClientRect();
            const visible = slides.filter((slide) => {
                const bounds = slide.getBoundingClientRect();
                return (
                    bounds.left < viewport.right - 12 &&
                    bounds.right > viewport.left + 12
                );
            });
            const first = slides.indexOf(visible[0]) + 1;
            const last = slides.indexOf(visible.at(-1)) + 1;
            position.textContent = `${pad(first)}—${pad(last)} / ${pad(slides.length)}`;
            previous.disabled = track.scrollLeft <= 2;
            next.disabled =
                track.scrollLeft >= track.scrollWidth - track.clientWidth - 2;
            controls.hidden = track.scrollWidth <= track.clientWidth + 2;
        }

        function move(direction) {
            const gap =
                parseFloat(window.getComputedStyle(track).columnGap) || 0;
            const distance = slides[0].getBoundingClientRect().width + gap;
            track.scrollBy({
                left: direction * distance,
                behavior: reducedMotion.matches ? "instant" : "smooth",
            });
        }

        previous.addEventListener("click", () => move(-1));
        next.addEventListener("click", () => move(1));
        track.addEventListener("keydown", (event) => {
            if (event.target !== track) return;
            if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
                event.preventDefault();
                move(event.key === "ArrowRight" ? 1 : -1);
            }
        });
        let frame = 0;
        track.addEventListener(
            "scroll",
            () => {
                if (frame) return;
                frame = window.requestAnimationFrame(() => {
                    update();
                    frame = 0;
                });
            },
            { passive: true },
        );
        if ("ResizeObserver" in window)
            new ResizeObserver(update).observe(track);
        update();
    }

    function initPortraits() {
        const controls = document.querySelector(".hero-select");
        if (!controls) return;
        const buttons = [...controls.querySelectorAll("button")];
        const photos = document.querySelectorAll(".hero-photos img");
        const captions = document.querySelectorAll(".hero-art__caption p");

        function select(index) {
            buttons.forEach((button, i) => {
                button.setAttribute("aria-pressed", i === index);
                photos[i].hidden = i !== index;
                captions[i].hidden = i !== index;
            });
        }

        buttons.forEach((button, index) => {
            button.addEventListener("click", () => {
                if (!photos[index].hidden) return;
                select(index);
                if (reducedMotion.matches) return;

                const timing = { duration: 650, easing: "cubic-bezier(.2,.7,.2,1)" };
                photos[index].animate(
                    [{ transform: "scale(1.06)", opacity: 0.45 }, { transform: "scale(1)", opacity: 1 }],
                    timing,
                );
                document.querySelectorAll(".hero-stripes i").forEach((stripe, i) => {
                    stripe.animate(
                        [{ transform: "scaleY(1)" }, { transform: "scaleY(.35)" }, { transform: "scaleY(1)" }],
                        { ...timing, delay: i * 75 },
                    );
                });
            });
        });
        select(0);
        controls.hidden = false;
    }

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
        document.querySelectorAll(".faq-item, .mentor-details").forEach((item) => {
            item.addEventListener("toggle", scheduleRefresh);
        });
    }

    initPortraits();
    initTrainingWeek();
    initTestimonials();
})();
