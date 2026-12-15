# Revisão da landing da mentoria PRO

## Direção visual

Usar a linguagem de um caderno de preparação física. A abertura apresenta os dois mentores. O método mostra uma decisão concreta de acompanhamento. As marcas de fundo vêm da ficha, do equipamento e da observação do movimento. O vermelho destaca ações e anotações. A tipografia condensada, o papel claro e o fundo escuro do método já dão identidade à PRO.

Usar o Yumlog como referência principal de ritmo. A leitura avança em blocos curtos, com o título, a demonstração e seus detalhes aparecendo em momentos diferentes. Para o fechamento, aproveitar a reação do letreiro do Animorio quando o visitante chega ao rodapé e volta a subir. Na PRO, aplicar esse movimento ao convite para começar a mentoria. [Yumlog](https://yumlog.dev/) · [Animorio, fim do artigo](https://animorio.com/en/journal/lightweight-how-its-made/)

## O que aparece hoje

- **Abertura.** A linha vermelha cruza o rosto do mentor à direita. O letreiro `PRO.`, a moldura, os cantos de enquadramento e o selo inclinado competem com o retrato. A 390 px, a foto começa perto do fim da primeira tela.
- **Como funciona.** A sequência de cinco etapas explica bem o serviço. O celular tem uma interface fictícia, um fundo listrado e três linhas com o mesmo “Vídeo e orientações”. A figura ocupa bastante espaço para mostrar pouco do que a equipe faz.
- **Para quem é.** O texto introdutório fica isolado à direita, longe dos perfis. A repetição de número, categoria, título e descrição dá a todos os perfis o mesmo peso e deixa a hierarquia difícil de escanear.
- **Antes de começar.** A lista funciona com teclado e mantém uma pergunta aberta por vez. O símbolo `+` anima, enquanto o painel de resposta abre e fecha de uma vez.
- **Fechamento.** A faixa vermelha tem a frase e o botão lado a lado. Ela usa a mesma entrada de outras seções e perde a oportunidade de dar um último destaque ao CTA na passagem para o rodapé.

A revisão visual usou o Django local no Chrome, em 1440 × 960 e 390 × 844. “O ponto de partida”, “Equipe PRO” e “Inscrição” foram revisadas nesse recorte e seguem como referências de hierarquia para o restante da página. O briefing orienta o uso de telas reais sem dados pessoais e de fotos da equipe em situações de trabalho. O repositório tem a foto da abertura e os retratos individuais. Ainda falta confirmar a captura do app que a equipe usa. [Briefing da mentoria](../ref_att/briefing_landing_page_mentoria_online.pdf)

## 1. Hero com a foto dos mentores

- Reaproveitar `mentores-pro.webp` e a versão de 640 px. Compor a foto como um recorte editorial, alinhado à grade e maior no quadro. Tirar do enquadramento a seta, o `PRO.` sobre a foto e os cantos gráficos. Deixar uma única linha de margem ou as três barras da marca junto à legenda.
- Colocar uma faixa estreita no pé da foto, no fluxo do layout. Usar os nomes de um lado e “Suporte da equipe · Correção por vídeo” do outro. Em telas estreitas, empilhar esses dois trechos na mesma faixa.
- Testar o título atual com uma descrição mais direta. “Receba seu treino no app e conte com a equipe para corrigir a execução e ajustar o plano quando sua rotina mudar.” Encurtar o rodapé da copy apenas se ainda repetir o recorte de público explicado adiante. No mobile, reduzir o espaço entre a chamada, as ações e a foto para adiantar a entrada dos mentores. Manter o CTA principal antes da imagem.
- Usar a abertura com a imagem estável e concentrar a entrada no título e na legenda. Retirar do GSAP as animações da seta sobre a foto, do selo e da inclinação do quadro. Os traços ligados ao scroll começam depois da abertura, nos intervalos entre as seções.
- Ajustar o recorte para mostrar os dois rostos em todos os tamanhos. Se a equipe tiver uma foto autorizada de orientação ou análise de execução, testar essa foto lado a lado com o retrato atual. Usar o acervo existente enquanto essa foto estiver indisponível.

## 2. Como funciona com um exemplo de ajuste

Dar à figura a função de mostrar como um plano muda quando a rotina muda. Usar um cenário só. A pessoa normalmente treina três dias. Numa semana em que só consegue treinar dois, a equipe revê a distribuição das sessões. Identificar o cenário como “Exemplo de acompanhamento”.

- Na figura, usar o título “Quando a semana muda” com os controles **Plano inicial** e **Plano ajustado**. O primeiro estado exibe os três dias previstos. O segundo exibe os dois dias disponíveis e uma nota curta da equipe explicando a mudança. Posicionar cada dia na mesma régua de segunda a domingo para que o visitante veja o que mudou. Essa régua e a nota pertencem à demonstração da landing.
- **Com captura aprovada do app.** Usar o recorte de uma tela de conta de demonstração, em uma moldura HTML simples. A captura pode ficar estática ao lado da régua e da nota se houver uma única imagem aprovada. Manter o que precisa ser lido em HTML, incluindo a explicação do ajuste. Usar dados de demonstração e conferir recortes, notificações, nomes e avatares antes de publicar.
- **Sem captura.** Usar uma ficha de treino em HTML com os dois estados, linhas finas e a nota junto ao dia que mudou. Mostrar poucos campos com hierarquia de impressão. Essa é a alternativa pronta para execução e conversa diretamente com a estética da página. O contorno do celular e a interface do app entram quando houver captura.
- Trocar as marcações da régua e a nota com uma transição curta, por volta de 200 ms, iniciada pelo visitante. Ao mudar para **Plano ajustado**, revelar um sublinhado curto junto aos dias que mudaram, no ritmo da entrada da nota. Usar controles semânticos com estado selecionado legível e foco visível. A versão sem JavaScript pode mostrar os dois estados em sequência, sem controles inativos. Em mobile, encaixar a régua em uma linha, usar rótulos curtos e colocar a nota logo abaixo. Mostrar o exemplo perto da introdução e manter as cinco etapas imediatamente a seguir no fluxo de leitura.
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

## 6. Entradas de texto e caminhos entre seções

- **Títulos.** Na hero, coordenar a entrada por linha, em cerca de 380–500 ms, com deslocamento de 8–14 px e 50–70 ms entre linhas. Repetir o gesto na chegada ao método e usar uma entrada mais curta em “Para quem é”. Aplicar um desfoque de 2 px que desaparece nos primeiros 150–200 ms apenas à linha de destaque da hero e do método. Em celulares, usar deslocamento e opacidade como padrão e ativar o blur só se a medição no Safari e no Chrome mobile sustentar o efeito. Descrições e interações ficam prontas para ler e usar. A entrada das seções comuns acontece uma vez.
- **Caminho 1.** Na passagem de “O ponto de partida” para “Como funciona”, sair da margem esquerda, descer em diagonal pela área de respiro e terminar na margem direita, apontando para a seção escura que apresenta a resposta. Usar um traço vermelho fino, com curva suave e ponta pequena.
- **Caminho 2.** Entre “Para quem é” e “Equipe PRO”, começar à direita, depois da última faixa de perfil, e chegar à esquerda, perto da abertura da equipe. Usar um traço mais curto, com um ponto de partida e a ponta aparecendo no final. Os dois caminhos ficam em faixas de transição com espaço para o traço inteiro. O texto, as fotos e os CTAs ficam fora desse percurso.
- **Execução.** Desenhar cada caminho num SVG decorativo da sua seção e animar `stroke-dashoffset` com `ScrollTrigger`, com `scrub` curto como ponto de partida. O traço segue o scroll ao descer e recolhe ao voltar. Usar o comprimento real ou normalizado do caminho, sem medir a geometria a cada quadro. Em mobile, redesenhar as curvas em trechos curtos de margem e conferir que ambas cabem sem rolagem lateral. Os 15 desenhos de fundo ficam estáticos. A página usa a rolagem nativa e funciona com os traços estáticos ou recolhidos quando o usuário prefere movimento reduzido. [ScrollTrigger](https://gsap.com/docs/v3/Plugins/ScrollTrigger/)

## 7. Convite final antes do rodapé

- Trocar a faixa vermelha por um painel de papel, com uma divisória fina acima e espaço para a passagem ao rodapé escuro. Usar o título em dois tempos, “Seu treino. Sua rotina.” e “Sua evolução.”, com a segunda linha em vermelho. Fechar com um traço curto junto à última linha, como a marca de conferência no fim de uma ficha de treino. No desktop, alinhar o botão com a última linha. No mobile, colocá-lo logo abaixo.
- Usar **Quero começar a mentoria** no botão, preservando `mentoria_cta_url`. Quando o destino configurado for o WhatsApp, indicar “Pelo WhatsApp” junto ao botão para identificar a ação antes do clique.
- Quando o painel entrar no viewport, revelar a frase por linhas e completar o traço. Ao voltar para o FAQ, recolher o traço e recuar a linha final alguns pixels. Manter o texto legível durante o recuo e o CTA visível, focável e clicável o tempo todo. A entrada volta a acontecer ao descer. Usar aproximadamente 420 ms na entrada e 220 ms no recuo, com a mesma suavização dos títulos e com a altura do painel estável.
- Usar um gatilho exclusivo para o fechamento, separado de `data-reveal`. Usar `onEnter` para a entrada e `onLeaveBack` para a saída ao subir. Escolher o limiar com o painel ainda parcialmente visível perto da borda inferior do viewport. Testar a inversão no meio da transição e reentradas rápidas sem empilhar tweens. A aparência inicial deve estar pronta para leitura quando o visitante cai perto do fim por âncora ou restauração de rolagem. Aplicar o efeito a `closing.html`, logo acima do rodapé global. [Callbacks do ScrollTrigger](https://gsap.com/docs/v3/Plugins/ScrollTrigger/#onleaveback)

## Referências de interação e composição

- **Phive Clubs.** A tipografia forte e a fotografia de ambientes dão ao site uma identidade reconhecível. Para a PRO, aproveitar o protagonismo dos retratos e a disciplina da grade, com o vermelho concentrado na chamada e nas anotações. [Estudo de caso da Bürocratik](https://www.burocratik.com/phive)
- **18 Years of Büro.** A linha do tempo dá um lugar claro para cada etapa. Aplicar esse princípio à régua da semana de treino, com dois estados acionados pelo visitante e sem exigir um modo específico de rolar a página. [Awwwards](https://www.awwwards.com/sites/18-years-of-buro)
- **Lightweight.** As marcas de mira e círculos finos acompanham a linguagem técnica do produto. Levar a ideia de anotações próprias do domínio para os contornos de movimento, equipamento e ficha que aparecem nas margens da PRO. [Análise visual do Lightweight](https://animorio.com/en/journal/lightweight-how-its-made/)

## Ordem de execução e aceite

1. Ajustar `app/templates/sections/hero.html` e `static/css/landing.css`. Atualizar os seletores e as entradas de texto em `static/js/landing-motion.js`. Comparar a primeira dobra antes e depois, com os dois rostos livres e o CTA clicável desde a entrada.
2. Substituir `.training-preview` em `app/templates/sections/method.html` pela demonstração e revisar a ordem em mobile no HTML e no CSS. Para a interação, reaproveitar `static/js/landing-interactions.js` e carregar o arquivo também quando `testimonials` estiver vazio. Hoje `app/templates/landing.html` só inclui esse script quando há depoimentos. Preservar a inicialização condicional do carrossel, caso haja depoimentos no futuro.
3. Ajustar `app/templates/sections/audience.html` e as frases correspondentes em `app/landing_content.py`. Integrar as formas de fundo no CSS da landing e trabalhar a animação de `app/templates/sections/faq.html`. Manter as âncoras, textos aprovados das demais seções e os CTAs de inscrição e WhatsApp.
4. Incluir o ScrollTrigger local, pois o repositório traz apenas o GSAP Core 3.13.0. Carregar uma versão compatível com o Core em `app/templates/landing.html`, antes de `landing-motion.js`, e registrar o plugin uma vez. Montar as duas transições e o fechamento em ordem de página e reaproveitar `gsap.matchMedia()` para movimento reduzido. Verificar se a expansão do FAQ muda a posição do fechamento e atualizar as medidas em `ScrollTrigger.refresh()` após a mudança de layout, uma vez por transição concluída. Manter os títulos legíveis e os CTAs utilizáveis se o plugin deixar de carregar.
5. Conferir em 320, 390, 768 e 1440 px, com Chrome e Safari. Validar recorte de foto, leitura da régua, foco, navegação por teclado, movimento reduzido e visualização sem JavaScript. No FAQ, testar clique repetido, abrir uma pergunta com a anterior aberta e expandir perto do fim da tela. Verificar se os traços passam livres em ambas as direções e se o CTA do painel responde durante entrada, saída, scroll rápido, retorno pelo histórico e recarregamento perto do fim. Conferir ausência de rolagem lateral, fluidez das entradas em um celular e comparativo visual de “O ponto de partida”, “Equipe PRO” e “Inscrição”. Rodar `python manage.py check` e `python manage.py test`.
