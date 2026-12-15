(() => {
    "use strict";

    const { gsap, ScrollTrigger } = window;
    if (!gsap) return;
    if (ScrollTrigger) gsap.registerPlugin(ScrollTrigger);

    const motion = gsap.matchMedia();
    motion.add({
        all: "all",
        interactive: "(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)",
    }, ({ conditions }) => {
        const events = new AbortController();
        if (conditions.interactive) initMagnets(events.signal);
        initLanes(conditions.interactive, events.signal);
        return () => events.abort();
    });

    function initMagnets(signal) {
        const range = 64;
        const timing = { duration: 0.48, ease: "power3.out" };
        const magnets = Array.from(document.querySelectorAll("[data-magnetic]"), (button) => ({
            button,
            moveX: gsap.quickTo(button, "x", timing),
            moveY: gsap.quickTo(button, "y", timing),
        }));
        const clamp = gsap.utils.clamp;
        let active;

        function reset() {
            if (!active) return;
            active.moveX(0);
            active.moveY(0);
            active = null;
        }

        document.addEventListener("pointermove", (event) => {
            if (event.pointerType !== "mouse" || event.buttons) return;

            let nearest;
            let distance = range;
            let offsetX, offsetY, strengthX;
            for (const magnet of magnets) {
                const { button } = magnet;
                if (button.matches(":focus-visible")) continue;
                const rect = button.getBoundingClientRect();
                if (!rect.width || rect.bottom <= 0 || rect.top >= window.innerHeight) continue;

                // The attraction area stays in place as the button moves.
                const x = event.clientX - rect.left + gsap.getProperty(button, "x") - rect.width / 2;
                const y = event.clientY - rect.top + gsap.getProperty(button, "y") - rect.height / 2;
                const edgeDistance = Math.hypot(
                    Math.max(0, Math.abs(x) - rect.width / 2),
                    Math.max(0, Math.abs(y) - rect.height / 2),
                );
                if (edgeDistance >= distance) continue;
                nearest = magnet;
                distance = edgeDistance;
                offsetX = x;
                offsetY = y;
                strengthX = Math.min(0.7, 85 / rect.width);
            }

            if (active !== nearest) reset();
            if (!nearest) return;
            active = nearest;
            const falloff = clamp(0, 1, (range - distance) / 30);
            active.moveX(clamp(-48, 48, offsetX * strengthX) * falloff);
            active.moveY(clamp(-32, 32, offsetY * 0.72) * falloff);
        }, { passive: true, signal });

        document.documentElement.addEventListener("pointerleave", reset, { signal });
        document.addEventListener("pointercancel", reset, { signal });
        document.addEventListener("focusin", (event) => {
            if (event.target.matches(":focus-visible")) reset();
        }, { signal });
        window.addEventListener("scroll", reset, { passive: true, signal });
        window.addEventListener("blur", reset, { signal });
    }

    function initLanes(interactive, signal) {
        const panel = document.querySelector(".closing");
        const path = panel?.querySelector(".closing-lanes path");
        if (!path || !("ResizeObserver" in window)) return;
        const rest = { x: 0.64, y: 0.5 };
        const focus = { ...rest };
        let width, height;

        function draw() {
            const gap = gsap.utils.clamp(22, 42, width / 44);
            const radius = gap * 5;
            const step = height * 0.41;
            let lines = "";
            // Compress the lanes near the pointer and reverse the bends across it.
            for (let x = -radius; x <= width + radius; x += gap) {
                const distance = (x - focus.x * width) / radius;
                const side = Math.tanh(distance);
                const center = x - radius * 0.6 * side;
                const bend = gap * 1.18 * side;
                const y = focus.y * height + Math.sin(distance) * step * 0.28;
                for (let i = -3; i <= 3; i++) {
                    const offset = i % 2 ? bend : -bend;
                    lines += (i === -3 ? "M" : "L") + (center + offset).toFixed(1)
                        + " " + (y + i * step).toFixed(1);
                }
            }
            path.setAttribute("d", lines);
        }

        const observer = new ResizeObserver(([entry]) => {
            ({ width, height } = entry.contentRect);
            draw();
        });
        observer.observe(panel);
        signal.addEventListener("abort", () => observer.disconnect());
        if (!interactive) return;

        const timing = { duration: 0.84, ease: "power3.out" };
        const moveX = gsap.quickTo(focus, "x", timing);
        const moveY = gsap.quickTo(focus, "y", { ...timing, onUpdate: draw });
        panel.addEventListener("pointermove", (event) => {
            if (event.pointerType !== "mouse") return;
            const rect = panel.getBoundingClientRect();
            moveX((event.clientX - rect.left) / rect.width);
            moveY((event.clientY - rect.top) / rect.height);
        }, { signal });
        panel.addEventListener("pointerleave", () => {
            moveX(rest.x);
            moveY(rest.y);
        }, { signal });
    }

    motion.add({
        animate: "(prefers-reduced-motion: no-preference)",
        desktop: "(min-width: 1001px)",
    }, (context) => {
        if (!context.conditions.animate) return;

        const entrance = {
            y: 12,
            opacity: 0,
            ease: "power2.out",
            duration: 1.05,
            clearProps: "transform,opacity",
        };

        function revealLines(lines, accent) {
            const stagger = 0.18;
            gsap.from(lines, { ...entrance, duration: 1.18, stagger, lazy: false });
            if (accent && context.conditions.desktop) {
                gsap.from(accent, {
                    filter: "blur(2px)",
                    duration: 0.46,
                    delay: stagger * (lines.length - 1),
                    clearProps: "filter",
                });
            }
        }

        if (window.scrollY === 0) {
            revealLines(
                document.querySelectorAll("[data-hero-line]"),
                document.querySelector(".title-line--accent [data-hero-line]"),
            );
            gsap.from(".hero-stripes i", {
                scaleY: 0,
                stagger: 0.1,
                delay: 0.25,
                duration: 0.8,
                ease: "power3.out",
                clearProps: "transform",
            });
        }

        if (!("IntersectionObserver" in window)) return;
        context.add("reveal", (element) => {
            const heading = element.querySelector("#method-title, #audience-title");
            if (heading) {
                revealLines(
                    heading.querySelectorAll("span, em"),
                    heading.querySelector("#method-title em"),
                );
                return;
            }
            const photo = element.querySelector(".mentor-photo");
            if (photo) {
                if (!context.conditions.desktop) {
                    gsap.from(element, { ...entrance, y: 0, lazy: false });
                    return;
                }
                gsap.fromTo(photo, {
                    clipPath: "polygon(0 0, 0 0, -20% 100%, 0 100%)",
                }, {
                    clipPath: "polygon(0 0, 120% 0, 100% 100%, 0 100%)",
                    duration: 1.35,
                    delay: element.previousElementSibling ? 0.16 : 0,
                    ease: "power2.inOut",
                    clearProps: "clipPath",
                });
            }
            gsap.from(element, { ...entrance, lazy: false });
        });

        // Wait until the content has moved past the bottom edge of the screen.
        const observer = new IntersectionObserver((entries) => {
            for (const { target, isIntersecting } of entries) {
                if (!isIntersecting) continue;
                observer.unobserve(target);
                target.classList.remove("reveal-pending");
                if (!target.matches(":focus-within")) context.reveal(target);
            }
        }, { rootMargin: "0px 0px -132px 0px" });
        const elements = [...document.querySelectorAll("[data-reveal]")].filter(
            (element) => element.getBoundingClientRect().top >= window.innerHeight,
        );
        for (const element of elements) {
            element.classList.add("reveal-pending");
            observer.observe(element);
        }

        if (ScrollTrigger) {
            initPaths();
            initClosing();
        }

        return () => {
            observer.disconnect();
            for (const element of elements) element.classList.remove("reveal-pending");
        };
    });

    function initPaths() {
        for (const route of document.querySelectorAll(".route")) {
            const drawing = gsap.timeline({
                defaults: { ease: "none" },
                scrollTrigger: {
                    trigger: route,
                    start: "top 95%",
                    end: "bottom 58%",
                    scrub: 0.22,
                },
            });
            drawing.fromTo(
                route.querySelector(".route-line"),
                { strokeDasharray: 1000, strokeDashoffset: 1000 },
                { strokeDashoffset: 0, duration: 1 },
            );
            drawing.from(route.querySelector(".route-tip"), { opacity: 0, duration: 0.08 });
        }
    }

    function initClosing() {
        const heading = document.querySelector("#closing-title");
        const invitation = gsap.timeline({ paused: true });
        invitation.from(".closing h2 > *", {
            opacity: 0.7,
            y: 12,
            stagger: 0.16,
            duration: 0.9,
            ease: "power2.out",
        });
        invitation.fromTo(
            ".closing-check path",
            { strokeDasharray: 1000, strokeDashoffset: 1000 },
            { strokeDashoffset: 0, duration: 0.55, ease: "power2.out" },
            0.51,
        );
        if (heading.getBoundingClientRect().top < window.innerHeight * 0.72) {
            invitation.progress(1);
        }
        ScrollTrigger.create({
            trigger: heading,
            start: "clamp(top 72%)",
            onEnter: () => invitation.timeScale(1).play(),
            onLeaveBack: () => invitation.timeScale(4.8).reverse(),
        });
    }
})();
