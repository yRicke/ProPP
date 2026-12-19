const formularioCompra = document.querySelector("[data-verificar-compra]");
const botaoCompra = formularioCompra.querySelector("button[type=submit]");
const textoCompra = formularioCompra.querySelector("[data-compra-texto]");
const indicadorCompra = formularioCompra.querySelector("[data-compra-spinner]");
const statusCompra = formularioCompra.querySelector("[data-compra-status]");

formularioCompra.addEventListener("submit", () => {
    botaoCompra.disabled = true;
    indicadorCompra.hidden = false;
    textoCompra.textContent = "Verificando sua compra…";
    statusCompra.textContent = "Verificando sua compra na Cakto.";
});

window.addEventListener("pageshow", () => {
    botaoCompra.disabled = false;
    indicadorCompra.hidden = true;
    textoCompra.textContent = "Verificar compra";
    statusCompra.textContent = "";
});
