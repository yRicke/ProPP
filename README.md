# Jériton Saúde e Performance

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
- O endereço `/checkout/` redireciona para a Cakto.
- Para alterar o número, edite `MENTORIA_WHATSAPP` na `.env`. Use DDD e número para contatos brasileiros ou `+` seguido do código do país e dos dígitos para contatos internacionais.
- A entrada em `/admin/` usa o nome de usuário do Django. Os cadastros e registros de pagamento históricos permanecem no banco.

## Conferir pedidos da Cakto

O endereço `/confirmar-pedido/` abre diretamente o formulário público de consulta por referência. O resultado exibe a referência e o status da compra. Para conferir dados do comprador, use o painel da Cakto.

Instale a página pelo botão **Instalar aplicativo** no navegador compatível. No Safari do iPhone, use **Compartilhar → Adicionar à Tela de Início**. A consulta é feita online.

O endereço `/iniciar-mentoria/` é o atalho do FAQ quando o e-mail da Cakto não mostrar o link do WhatsApp. O comprador informa o e-mail usado no checkout. Se a API localizar uma compra aprovada da mentoria com aquele endereço, o site abre uma mensagem de pós-compra para o telefone definido em `MENTORIA_WHATSAPP`. O gerente continua conferindo o número do pedido na conversa.

Configure `CAKTO_CLIENT_ID` e `CAKTO_CLIENT_SECRET` no ambiente do servidor. Gere a chave no painel da Cakto em **Integrações → Cakto API**, com permissão de leitura de pedidos (`read` e `orders`). A consulta usa a referência exata do e-mail de confirmação e o produto da mentoria. Se o produto mudar na Cakto, configure também `CAKTO_MENTORIA_PRODUTO_ID`. [Autenticação na API da Cakto](https://docs.cakto.com.br/authentication)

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
- `app/templates/accounts/` contém a conferência de pedido, a consulta pelo e-mail da compra e o aviso de bloqueio temporário.
- `app/models.py` vincula telefone e matrícula ao modelo de usuário padrão do Django.
- `app/cakto.py` consulta pedidos na Cakto. `app/pedidos_views.py` atende os formulários de conferência de pedido e de verificação de compra.
- `app/error_views.py` renderiza as páginas personalizadas 400, 403, 404 e 500, inclusive falhas de CSRF. Em desenvolvimento, use `/preview/erros/400/`, `/preview/erros/403/`, `/preview/erros/404/` ou `/preview/erros/500/`.

## Verificação

```powershell
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py test app
```
