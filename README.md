# PRO — Prevenção & Performance

Landing da mentoria online de treino personalizado. Novas inscrições usam o link de checkout da Cakto.

## Desenvolvimento local

Requer Python 3.13. A partir da raiz do projeto, no PowerShell, execute os comandos abaixo.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\venv\Scripts\python.exe -c "from pathlib import Path; import secrets; p = Path('.env'); p.write_text(p.read_text(encoding='utf-8').replace('DJANGO_SECRET_KEY=\n', 'DJANGO_SECRET_KEY=' + secrets.token_urlsafe(64) + '\n'), encoding='utf-8')"
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver
```

Se a `.env` já existir, preserve a sua configuração. Instale as dependências atualizadas e execute `manage.py migrate` antes de iniciar o servidor. O banco local padrão é o SQLite.

A landing abre em [http://127.0.0.1:8000/](http://127.0.0.1:8000/) e também está disponível em `/landing/`.

## Inscrição e administração

- Os CTAs da landing levam direto ao checkout da Cakto, configurável por `CAKTO_CHECKOUT_URL`. O comprador segue pelo WhatsApp com a referência do e-mail de confirmação. O gerente consulta a compra em `/confirmar-pedido/`.
- Com a Cakto ativa, `/checkout/` redireciona ao checkout externo e `/entrar/` e `/cadastro/` redirecionam à landing. O Mercado Pago continua processando a confirmação dos pedidos já emitidos por ele.
- Para alterar o número, edite `MENTORIA_WHATSAPP` na `.env`. Use DDD e número para contatos brasileiros ou `+` seguido do código do país e dos dígitos para contatos internacionais.
- Use `manage.py createsuperuser` para criar uma conta administrativa, se precisar. A entrada em `/admin/` usa o nome de usuário do Django. O link **Verificar matrícula** abre `/admin/matriculas/` para membros ativos da equipe.
- A consulta mostra **Pagamento confirmado** em verde para uma matrícula válida. A migração de pagamentos remove os códigos emitidos pelo checkout simulado e preserva as contas. Faça backup do banco antes de aplicá-la.

## Conferir pedidos da Cakto

O endereço `/confirmar-pedido/` abre diretamente o formulário público de consulta por referência. O resultado exibe a referência e o status da compra. Para conferir dados do comprador, use o painel da Cakto.

Instale a página pelo botão **Instalar aplicativo** no navegador compatível. No Safari do iPhone, use **Compartilhar → Adicionar à Tela de Início**. A consulta é feita online.

O endereço `/iniciar-mentoria/` é o atalho do FAQ quando o e-mail da Cakto não mostrar o link do WhatsApp. O comprador informa o e-mail usado no checkout. Se a API localizar uma compra aprovada da mentoria com aquele endereço, o site abre uma mensagem de pós-compra para o telefone definido em `MENTORIA_WHATSAPP`. O gerente continua conferindo o número do pedido na conversa.

Configure `CAKTO_CLIENT_ID` e `CAKTO_CLIENT_SECRET` no ambiente do servidor. Gere a chave no painel da Cakto em **Integrações → Cakto API**, com permissão de leitura de pedidos (`read` e `orders`). A consulta usa a referência exata do e-mail de confirmação e o produto da mentoria. Se o produto mudar na Cakto, configure também `CAKTO_MENTORIA_PRODUTO_ID`. [Autenticação na API da Cakto](https://docs.cakto.com.br/authentication)

## Configurar o Mercado Pago

Para ativar o checkout do Mercado Pago em um ambiente de teste, defina `CAKTO_CHECKOUT_URL` com valor vazio.

Na sua aplicação do Checkout Pro, selecione **Teste** e copie o **Access Token**. No desenvolvimento, preencha a `.env` local com as variáveis abaixo. No deploy, cadastre o token e o segredo do webhook como segredos. [Credenciais do Mercado Pago](https://www.mercadopago.com.br/developers/pt/docs/checkout-pro-orders/resources/credentials)

| Variável | Valor |
| --- | --- |
| `MERCADO_PAGO_AMBIENTE` | `teste` para desenvolvimento e preview. Use `producao` com as credenciais de produção. |
| `MERCADO_PAGO_ACCESS_TOKEN` | Access Token do ambiente selecionado no painel. |
| `MENTORIA_VALOR` | Valor cobrado em reais, com ponto decimal. Use `10.00` no teste ou o preço definido para produção. |
| `MERCADO_PAGO_EMAIL_COMPRADOR_TESTE` | E-mail completo da conta **Comprador** de teste da mesma aplicação, para identificar o pagador no sandbox. Em produção, o pedido usa o e-mail do usuário logado na PRO. |
| `MERCADO_PAGO_URL_PUBLICA` | Origem HTTPS pública do site, sem caminho, para as URLs de retorno. |
| `MERCADO_PAGO_WEBHOOK_SECRET` | Assinatura secreta obtida ao salvar a configuração de webhooks do ambiente. |

1. Aplique as migrações e reinicie o servidor. Para testar apenas no computador local, deixe a URL pública vazia. Depois de pagar, volte ao `/checkout/` da PRO e use **Consultar pagamento**.
2. Para testar retorno e notificações em um ambiente publicado, em **Configuração de webhooks** selecione **Teste** e o evento **Order (Mercado Pago)**. Use a URL HTTPS pública do seu ambiente seguida de `/webhooks/mercado-pago/`. Salve e copie a assinatura secreta para a configuração do Django. [Webhooks do Checkout Pro com Orders](https://www.mercadopago.com.br/developers/pt/docs/checkout-pro-orders/notifications)
3. Crie uma conta e inicie o pagamento pelo botão. No Mercado Pago, use o cartão de teste e o titular `APRO`. Ao voltar, confira a matrícula e o WhatsApp na página de confirmação. No Django Admin, pesquise a matrícula para conferir o aviso verde. [Teste de compra com cartão](https://www.mercadopago.com.br/developers/pt/docs/checkout-pro-orders/integration-test/test-purchase-with-card)

O servidor consulta a ordem pela API antes de liberar a matrícula e o contato. A confirmação exige o estado aprovado e o valor esperado. O ambiente de produção exige também a URL pública e o segredo do webhook. Use um banco separado do ambiente de teste.

## Ambiente e deploy na Vercel

A Vercel deve usar o preset Django com a raiz do projeto neste diretório. O runtime carrega `setup.wsgi.application` e usa o `STATIC_ROOT` como destino do `collectstatic`. O arquivo local `.env` fica fora do Git e dos uploads.

Configure as variáveis abaixo em **Production** e **Preview**. Use bancos distintos para os dois ambientes.

| Variável | Valor |
| --- | --- |
| `DJANGO_SECRET_KEY` | Chave aleatória exclusiva de cada ambiente, cadastrada como segredo. |
| `DJANGO_DEBUG` | `false` |
| `DJANGO_ALLOWED_HOSTS` | Domínios próprios, sem protocolo e separados por vírgula. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Origens dos domínios próprios com `https://`, separadas por vírgula. |
| `DJANGO_SECURE_SSL_REDIRECT` | `true` |
| `DATABASE_URL` | URL de conexão do PostgreSQL, cadastrada como segredo. A conexão usa TLS na Vercel. |
| `MENTORIA_WHATSAPP` | Número que receberá as mensagens de inscrição. |

Mantenha as variáveis de sistema da Vercel habilitadas. `VERCEL_URL`, `VERCEL_BRANCH_URL` e `VERCEL_PROJECT_PRODUCTION_URL` já populam os hosts e as origens do próprio deployment.

Execute `manage.py migrate` para cada banco antes de servir o fluxo de inscrição. O PostgreSQL armazena contas, pedidos, sessões e tentativas de login. Em produção, os cookies de sessão e CSRF exigem HTTPS.

## Organização

- `app/landing_content.py` concentra as etapas da mentoria, perfis do público, credenciais da equipe e perguntas frequentes.
- `app/templates/sections/` e `static/css/landing.css` compõem a landing. A prévia do aplicativo é ilustrativa.
- `app/templates/accounts/` contém login, cadastro, checkout e consulta de matrícula.
- `app/models.py` vincula telefone e matrícula ao modelo de usuário padrão do Django.
- `app/mercado_pago.py`, `app/mentoria.py` e `app/checkout_views.py` cuidam das chamadas à API, da confirmação e das rotas de pagamento.
- `app/error_views.py` renderiza as páginas personalizadas 400, 403, 404 e 500, inclusive falhas de CSRF. Em desenvolvimento, use `/preview/erros/400/`, `/preview/erros/403/`, `/preview/erros/404/` ou `/preview/erros/500/`.

## Verificação

```powershell
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py test app
```
