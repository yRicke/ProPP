(() => {
    "use strict";

    const { gsap, ScrollTrigger } = window;
    if (!gsap) return;
    if (ScrollTrigger) gsap.registerPlugin(ScrollTrigger);

    const motion = gsap.matchMedia();
    motion.add({
        animate: "(prefers-reduced-motion: no-preference)",
        desktop: "(min-width: 1001px)",
    }, (context) => {
        if (!context.conditions.animate) return;

        const entrance = {
            y: 12,
            opacity: 0,
            ease: "power3.out",
            duration: 0.44,
            clearProps: "transform,opacity",
        };

        function revealLines(lines, accent) {
            gsap.from(lines, { ...entrance, stagger: 0.06, lazy: false });
            if (accent && context.conditions.desktop) {
                gsap.from(accent, {
                    filter: "blur(2px)",
                    duration: 0.18,
                    delay: 0.06 * (lines.length - 1),
                    clearProps: "filter",
                });
            }
        }

        if (window.scrollY === 0) {
            revealLines(
                document.querySelectorAll("[data-hero-line]"),
                document.querySelector(".title-line--accent [data-hero-line]"),
            );
            gsap.from(".hero-art__caption", { ...entrance, delay: 0.16 });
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
            gsap.from(element, { ...entrance, lazy: false });
        });

        const observer = new IntersectionObserver((entries) => {
            for (const { target, isIntersecting } of entries) {
                if (!isIntersecting) continue;
                observer.unobserve(target);
                target.classList.remove("reveal-pending");
                if (!target.matches(":focus-within")) context.reveal(target);
            }
        });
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
        const closing = document.querySelector(".closing");
        const invitation = gsap.timeline({ paused: true });
        invitation.from(".closing h2 > *", {
            opacity: 0.7,
            y: 12,
            stagger: 0.06,
            duration: 0.32,
            ease: "power2.out",
        });
        invitation.fromTo(
            ".closing-check path",
            { strokeDasharray: 1000, strokeDashoffset: 1000 },
            { strokeDashoffset: 0, duration: 0.22, ease: "power2.out" },
            0.2,
        );
        if (closing.getBoundingClientRect().top < window.innerHeight) {
            invitation.progress(1);
        }
        ScrollTrigger.create({
            trigger: closing,
            start: "clamp(top 82%)",
            onEnter: () => invitation.timeScale(1).play(),
            onLeaveBack: () => invitation.timeScale(2).reverse(),
        });
    }
})();
