self.addEventListener("fetch", (event) => {
    if (event.request.mode !== "navigate" || event.request.method !== "GET") return;
    event.respondWith(fetch(event.request, { cache: "no-store" }).catch(() => {
        return new Response(
            '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Confirmar pedido</title><h1>Sem conexão</h1><p>Conecte-se à internet para conferir pedidos na Cakto.</p><a href="./">Tentar novamente</a>',
            { status: 503, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" } },
        );
    }));
});
