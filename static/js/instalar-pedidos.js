const painelInstalacao = document.querySelector("[data-pwa]");
const botaoInstalar = painelInstalacao.querySelector("[data-pwa-install]");
const modoAplicativo = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone;

if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register(painelInstalacao.dataset.pwa).catch(() => {
        // O navegador ainda pode instalar pelo menu se o registro estiver indisponível.
    });
}

if (!modoAplicativo) {
    if (/iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1)) {
        painelInstalacao.querySelector("[data-pwa-ios]").hidden = false;
    }
    window.addEventListener("beforeinstallprompt", (evento) => {
        evento.preventDefault();
        botaoInstalar.hidden = false;
        botaoInstalar.onclick = async () => {
            botaoInstalar.hidden = true;
            await evento.prompt();
        };
    });
    window.addEventListener("appinstalled", () => {
        painelInstalacao.hidden = true;
    });
}
