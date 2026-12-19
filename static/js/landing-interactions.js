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

    function initTestimonialPlayer(player) {
        const video = player.querySelector("video");
        const cover = player.querySelector("[data-player-cover]");
        const controls = player.querySelector("[data-player-controls]");
        const toggle = player.querySelector("[data-player-toggle]");
        const seek = player.querySelector("[data-player-seek]");
        const time = player.querySelector("[data-player-time]");
        const mute = player.querySelector("[data-player-mute]");
        const fullscreen = player.querySelector("[data-player-fullscreen]");
        const error = player.querySelector("[data-player-error]");

        function formatTime(seconds) {
            const minutes = Math.floor(seconds / 60);
            const remainder = Math.floor(seconds % 60);
            return `${minutes}:${String(remainder).padStart(2, "0")}`;
        }

        function updateTime() {
            const duration = Number.isFinite(video.duration) ? video.duration : 0;
            const elapsed = formatTime(video.currentTime);
            seek.max = duration;
            seek.value = video.currentTime;
            seek.disabled = duration === 0;
            seek.setAttribute("aria-valuetext", `${elapsed} de ${formatTime(duration)}`);
            time.textContent = elapsed;
        }

        function updatePlayback() {
            const playing = !video.paused && !video.ended;
            player.toggleAttribute("data-playing", playing);
            toggle.setAttribute("aria-label", playing ? "Pausar" : "Reproduzir");
        }

        function updateVolume() {
            player.toggleAttribute("data-muted", video.muted);
            mute.setAttribute("aria-label", video.muted ? "Ativar som" : "Silenciar");
        }

        async function play() {
            error.hidden = true;
            try {
                await video.play();
            } catch {
                error.hidden = false;
            }
        }

        cover.addEventListener("click", play);
        toggle.addEventListener("click", () => {
            if (video.paused || video.ended) play();
            else video.pause();
        });
        video.addEventListener("playing", () => {
            const coverFocused = document.activeElement === cover;
            cover.hidden = true;
            controls.hidden = false;
            if (coverFocused) toggle.focus({ preventScroll: true });
        });
        video.addEventListener("error", () => { error.hidden = false; });

        mute.addEventListener("click", () => { video.muted = !video.muted; });
        video.addEventListener("volumechange", updateVolume);
        ["play", "pause", "ended"].forEach((event) => {
            video.addEventListener(event, updatePlayback);
        });

        seek.addEventListener("input", () => { video.currentTime = seek.valueAsNumber; });
        ["loadedmetadata", "durationchange", "timeupdate"].forEach((event) => {
            video.addEventListener(event, updateTime);
        });

        const canFullscreen = document.fullscreenEnabled;
        fullscreen.hidden = !canFullscreen && !video.webkitEnterFullscreen;
        fullscreen.addEventListener("click", async () => {
            if (document.fullscreenElement) {
                await document.exitFullscreen();
            } else if (canFullscreen) {
                await player.requestFullscreen();
            } else {
                video.webkitEnterFullscreen();
            }
        });
        document.addEventListener("fullscreenchange", () => {
            fullscreen.setAttribute("aria-label", document.fullscreenElement === player ? "Sair da tela cheia" : "Ativar tela cheia");
        });

        updatePlayback();
        updateVolume();
        updateTime();
        video.controls = false;
        cover.hidden = false;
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
    document.querySelectorAll("[data-testimonial-player]").forEach(initTestimonialPlayer);
})();
