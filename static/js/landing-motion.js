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
