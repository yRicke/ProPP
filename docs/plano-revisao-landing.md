# Revisão da landing da mentoria PRO

## Direção visual

Usar a linguagem de um caderno de preparação física. A abertura apresenta os dois mentores. O método mostra uma decisão concreta de acompanhamento. As marcas de fundo vêm da ficha, do equipamento e da observação do movimento. O vermelho destaca ações e anotações. A tipografia condensada, o papel claro e o fundo escuro do método já dão identidade à PRO.

## O que aparece hoje

- **Abertura.** A linha vermelha cruza o rosto do mentor à direita. O letreiro `PRO.`, a moldura, os cantos de enquadramento e o selo inclinado competem com o retrato. A 390 px, a foto começa perto do fim da primeira tela.
- **Como funciona.** A sequência de cinco etapas explica bem o serviço. O celular tem uma interface fictícia, um fundo listrado e três linhas com o mesmo “Vídeo e orientações”. A figura ocupa bastante espaço para mostrar pouco do que a equipe faz.
- **Para quem é.** O texto introdutório fica isolado à direita, longe dos perfis. A repetição de número, categoria, título e descrição dá a todos os perfis o mesmo peso e deixa a hierarquia difícil de escanear.
- **Antes de começar.** A lista funciona com teclado e mantém uma pergunta aberta por vez. O símbolo `+` anima, enquanto o painel de resposta abre e fecha de uma vez.

A revisão visual usou o Django local no Chrome, em 1440 × 960 e 390 × 844. “O ponto de partida”, “Equipe PRO” e “Inscrição” foram revisadas nesse recorte e seguem como referências de hierarquia para o restante da página. O briefing orienta o uso de telas reais sem dados pessoais e de fotos da equipe em situações de trabalho. O repositório tem a foto da abertura e os retratos individuais. Ainda falta confirmar a captura do app que a equipe usa. [Briefing da mentoria](../ref_att/briefing_landing_page_mentoria_online.pdf)

## 1. Hero com a foto dos mentores

- Reaproveitar `mentores-pro.webp` e a versão de 640 px. Compor a foto como um recorte editorial, alinhado à grade e maior no quadro. Tirar do enquadramento a seta, o `PRO.` sobre a foto e os cantos gráficos. Deixar uma única linha de margem ou as três barras da marca junto à legenda.
- Colocar uma faixa estreita no pé da foto, no fluxo do layout. Usar os nomes de um lado e “Suporte da equipe · Correção por vídeo” do outro. Em telas estreitas, empilhar esses dois trechos na mesma faixa.
- Testar o título atual com uma descrição mais direta. “Receba seu treino no app e conte com a equipe para corrigir a execução e ajustar o plano quando sua rotina mudar.” Encurtar o rodapé da copy apenas se ainda repetir o recorte de público explicado adiante. No mobile, reduzir o espaço entre a chamada, as ações e a foto para adiantar a entrada dos mentores. Manter o CTA principal antes da imagem.
- Usar a abertura com a imagem no lugar e um único movimento curto na moldura ou na legenda. Remover do GSAP as animações da seta e do selo ao retirar esses elementos. Se a composição pedir resposta ao mouse, deslocar só uma marca de margem em até 6 px, restrita à hero e a ponteiro preciso. O retrato fica estável, e a composição estática funciona em qualquer dispositivo.
- Ajustar o recorte para mostrar os dois rostos em todos os tamanhos. Se a equipe tiver uma foto autorizada de orientação ou análise de execução, testar essa foto lado a lado com o retrato atual. Usar o acervo existente enquanto essa foto estiver indisponível.

## 2. Como funciona com um exemplo de ajuste

Dar à figura a função de mostrar como um plano muda quando a rotina muda. Usar um cenário só. A pessoa normalmente treina três dias. Numa semana em que só consegue treinar dois, a equipe revê a distribuição das sessões. Identificar o cenário como “Exemplo de acompanhamento”.

- Na figura, usar o título “Quando a semana muda” com os controles **Plano inicial** e **Plano ajustado**. O primeiro estado exibe os três dias previstos. O segundo exibe os dois dias disponíveis e uma nota curta da equipe explicando a mudança. Posicionar cada dia na mesma régua de segunda a domingo para que o visitante veja o que mudou. Essa régua e a nota pertencem à demonstração da landing.
- **Com captura aprovada do app.** Usar o recorte de uma tela de conta de demonstração, em uma moldura HTML simples. A captura pode ficar estática ao lado da régua e da nota se houver uma única imagem aprovada. Manter o que precisa ser lido em HTML, incluindo a explicação do ajuste. Usar dados de demonstração e conferir recortes, notificações, nomes e avatares antes de publicar.
- **Sem captura.** Usar uma ficha de treino em HTML com os dois estados, linhas finas e a nota junto ao dia que mudou. Mostrar poucos campos com hierarquia de impressão. Essa é a alternativa pronta para execução e conversa diretamente com a estética da página. O contorno do celular e a interface do app entram quando houver captura.
- Trocar as marcações da régua e a nota com uma transição curta, por volta de 200 ms, iniciada pelo visitante. Usar controles semânticos com estado selecionado legível e foco visível. A versão sem JavaScript pode mostrar os dois estados em sequência, sem controles inativos. Em mobile, encaixar a régua em uma linha, usar rótulos curtos e colocar a nota logo abaixo. Mostrar o exemplo perto da introdução e manter as cinco etapas imediatamente a seguir no fluxo de leitura.
- Aproveitar a faixa preta atual da seção. À esquerda, a demonstração ocupa o mesmo grid do método. À direita, continuam as etapas originais. O parágrafo de acompanhamento abaixo fecha o raciocínio. Evitar prender o scroll para passar de um estado ao outro.

## 3. Para quem é em formato de lista editorial

- Fazer um cabeçalho compacto com o texto logo abaixo do título, alinhado à esquerda. Usar “A equipe monta seu treino a partir do seu nível, do tempo disponível e do equipamento que você tem.”
- Trocar as três colunas iguais por três faixas com divisórias finas. No desktop, cada faixa tem um título à esquerda e uma frase de apoio à direita. No mobile, a frase vem logo abaixo do título. Remover os `01 /`, `02 /`, `03 /` locais porque os perfis não são etapas. Preservar a numeração de seção usada na página.
- Usar os contextos como títulos em linguagem falada. “Estou começando”, “Já treino, mas parei de evoluir” e “Minha rotina muda toda semana”. A frase de cada faixa explica o que a mentoria faz naquela situação. Deixar os três perfis visíveis na página.

## 4. Quinze desenhos de fundo

Desenhar 15 SVGs originais de traço simples, com espessura coerente e sem texto minúsculo. As marcas podem ser agrupadas em um sprite local e aplicadas em camadas próprias de cada seção. Usar posições fixas por tamanho de tela. Variar escala, deixar alguns contornos cortados na lateral e reservar áreas limpas em torno de texto, fotos e ações.

| Área | Desenhos |
| --- | --- |
| Hero | 1. cantoneira de enquadramento, 2. marca de fita, 3. três traços inclinados |
| O ponto de partida | 4. arco de amplitude de movimento |
| Como funciona | 5. linhas de ficha, 6. grade semanal, 7. cronômetro de intervalo, 8. sequência de quadros de vídeo |
| Para quem é | 9. contorno de halter, 10. anilha de perfil, 11. laço de elástico |
| Equipe PRO | 12. marcação de campo |
| Inscrição | 13. prancheta de prescrição |
| Antes de começar e fechamento | 14. sublinhado manuscrito, 15. seta curta de anotação |

Começar com 3% a 6% de opacidade conforme o fundo e reduzir se a marca saltar na primeira leitura. No desktop, distribuir as 15 formas pela página inteira. Em telas estreitas, manter as formas que cabem nas margens e omitir as que cairiam sob conteúdo. Tratar as camadas como decorativas, fora da árvore de acessibilidade e sem capturar cliques ou alterar a largura do documento. Deixar o conjunto estático.

## 5. FAQ que abre e fecha com fluidez

Manter `<details name="faq">` e `<summary>`, com exclusividade e foco nativos. Animar a expansão e a retração no fluxo, com cerca de 260 ms para abrir e 200 ms para fechar. Sincronizar o `+` atual e respeitar `prefers-reduced-motion`. Usar `::details-content` com detecção de suporte se a animação CSS funcionar nos navegadores alvo. Validar o Safari no Mac e decidir se precisa de um controlador local para animar alturas medidas. Preservar a expansão nativa quando não houver suporte à animação. [MDN sobre `<details>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/details) · [MDN sobre `::details-content`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/::details-content)

## Referências de interação e composição

- **Phive Clubs.** A tipografia forte e a fotografia de ambientes dão ao site uma identidade reconhecível. Para a PRO, aproveitar o protagonismo dos retratos e a disciplina da grade, com o vermelho concentrado na chamada e nas anotações. [Estudo de caso da Bürocratik](https://www.burocratik.com/phive)
- **18 Years of Büro.** A linha do tempo dá um lugar claro para cada etapa. Aplicar esse princípio à régua da semana de treino, com dois estados acionados pelo visitante e sem exigir um modo específico de rolar a página. [Awwwards](https://www.awwwards.com/sites/18-years-of-buro)
- **Lightweight.** As marcas de mira e círculos finos acompanham a linguagem técnica do produto. Levar a ideia de anotações próprias do domínio para os contornos de movimento, equipamento e ficha que aparecem nas margens da PRO. [Análise visual do Lightweight](https://animorio.com/en/journal/lightweight-how-its-made/)

## Ordem de execução e aceite

1. Ajustar `app/templates/sections/hero.html` e `static/css/landing.css`. Atualizar os seletores correspondentes em `static/js/landing-motion.js`. Comparar a primeira dobra antes e depois, com os dois rostos livres e o CTA clicável desde a entrada.
2. Substituir `.training-preview` em `app/templates/sections/method.html` pela demonstração e revisar a ordem em mobile no HTML e no CSS. Para a interação, reaproveitar `static/js/landing-interactions.js` e carregar o arquivo também quando `testimonials` estiver vazio. Hoje `app/templates/landing.html` só inclui esse script quando há depoimentos. Preservar a inicialização condicional do carrossel, caso haja depoimentos no futuro.
3. Ajustar `app/templates/sections/audience.html` e as frases correspondentes em `app/landing_content.py`. Integrar as formas de fundo no CSS da landing e trabalhar a animação de `app/templates/sections/faq.html`. Manter as âncoras, textos aprovados das demais seções e os CTAs de inscrição e WhatsApp.
4. Conferir em 320, 390, 768 e 1440 px, com Chrome e Safari. Validar recorte de foto, leitura da régua, foco, navegação por teclado, movimento reduzido e visualização sem JavaScript. No FAQ, testar clique repetido, abrir uma pergunta com a anterior aberta e expandir perto do fim da tela. Verificar ausência de rolagem horizontal, preservação dos destinos de CTA e comparativo visual de “O ponto de partida”, “Equipe PRO” e “Inscrição”. Rodar `python manage.py check` e `python manage.py test`.
