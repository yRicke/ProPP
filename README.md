# PRO — Prevenção & Performance

Landing da mentoria online de treino personalizado. A página apresenta o acompanhamento, da avaliação inicial aos ajustes do treino, e encaminha a inscrição para um checkout simulado.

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

- Os CTAs levam a `/checkout/`. Visitantes entram ou criam uma conta com nome, e-mail, telefone e senha e voltam ao checkout.
- O cadastro gera uma matrícula alfanumérica de cinco caracteres. O ícone de conta na navegação exibe nome, e-mail, telefone e matrícula, e permite encerrar a sessão.
- O checkout simulado prepara a mensagem de inscrição no WhatsApp. Para alterar o destino, edite `MENTORIA_WHATSAPP` na `.env`. Use DDD e número para contatos brasileiros ou `+` seguido do código do país e dos dígitos para contatos internacionais.
- Use `manage.py createsuperuser` para criar uma conta administrativa, se precisar. A entrada em `/admin/` usa o nome de usuário do Django. O link **Verificar matrícula** abre `/admin/matriculas/` para membros ativos da equipe.
- Contas existentes são preservadas e recebem matrícula na migração. Se uma base antiga tiver mais de uma conta com o mesmo e-mail, resolva a duplicidade antes de migrar.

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

Execute `manage.py migrate` para cada banco antes de servir o fluxo de inscrição. O PostgreSQL armazena contas, sessões e tentativas de login. Em produção, os cookies de sessão e CSRF exigem HTTPS.

## Organização

- `app/landing_content.py` concentra as etapas da mentoria, perfis do público, credenciais da equipe e perguntas frequentes.
- `app/templates/sections/` e `static/css/landing.css` compõem a landing. A prévia do aplicativo é ilustrativa.
- `app/templates/accounts/` contém login, cadastro, checkout e consulta de matrícula.
- `app/models.py` vincula telefone e matrícula ao modelo de usuário padrão do Django.
- `app/error_views.py` renderiza as páginas personalizadas 400, 403, 404 e 500, inclusive falhas de CSRF. Em desenvolvimento, use `/preview/erros/400/`, `/preview/erros/403/`, `/preview/erros/404/` ou `/preview/erros/500/`.

## Verificação

```powershell
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py test app
```
