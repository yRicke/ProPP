# Plano de atualização da landing do Jériton

A landing passa a apresentar Jériton como o profissional à frente da mentoria online de treino personalizado. A abertura mostra quem acompanha o aluno e o que ele recebe. Depois do método e dos perfis de aluno, a trajetória do Jériton e os relatos dão contexto antes da inscrição. Este plano atualiza a direção de marca e conteúdo da [revisão anterior](plano-revisao-landing.md) e mantém a proposta de acompanhamento individual do [briefing](../ref_att/briefing_landing_page_mentoria_online.pdf).

## O que o cliente pediu no áudio

- **0–10 s.** Usar uma foto representativa por país e uma por momento relevante. O cliente cita Botafogo, Corinthians e Internacional.
- **10–23 s.** Reservar uma área para depoimentos em vídeo. Já chegou um vídeo e o cliente comentou que tentaria enviar mais dois.
- **23–32 s.** Usar fotos pequenas para compor as seções. Nas mensagens escritas, o cliente pede também o nome e a bandeira de cada país e diz que tem fotos de outros destinos para enviar.

## Marca, abertura e apresentação

- Usar a marca do arquivo `LOGO ALTA PERFOMANCE.pdf` no cabeçalho e no rodapé. O PDF contém uma imagem com transparência. Exportar a marca com o quadro justo em PNG ou WebP e testar o contraste da assinatura clara no fundo do cabeçalho. Usar o símbolo da própria marca no favicon e revisar os nomes acessíveis, os títulos, os metadados de compartilhamento e as páginas que herdam a marca global.
- Colocar `2.jpeg` como primeira opção de fundo do título **Treino personalizado. Onde você estiver.** A foto horizontal mostra Jériton com uma prancheta no campo. Usar um degradê atrás do texto e ajustar o enquadramento no celular para preservar o rosto, a chamada e o botão. `1.jpeg` é a alternativa horizontal. Usar como descrição “Receba seu treino no app e conte com Jériton para orientar a execução e ajustar o plano à sua rotina.”
- Trocar **A equipe** no menu por **Conheça o Jériton**, reaproveitando a âncora `#mentores`. Na seção, usar `3.jpeg` ou o recorte existente `jeriton.webp`, com formação, certificações e experiência descritas conforme o vínculo confirmado. Retirar Mário da biografia, das fotos, dos textos alternativos e das imagens de compartilhamento. Revisar as menções à equipe ao longo do método, da oferta e do FAQ para descrever quem acompanha o aluno.

## Países e trajetória no futebol

Colocar **Países que visitei** dentro da trajetória, em uma grade de cartões compactos com bandeira, nome do país e uma foto do acervo. Cidade ou clube entram na legenda quando fizerem parte do registro identificado. A legenda explica se foi viagem, visita, certificação ou trabalho conforme o contexto de cada foto.

| País | Foto indicada | Identificação |
| --- | --- | --- |
| Kuwait | `lugar mt doido.jpeg` | O interior corresponde à Grande Mesquita do Kuwait. Os lustres, o arco sob a cúpula e as portas coincidem com a foto de referência. [Kuwait Times, p. 4](https://kuwaittimes.com/uploads/imported_images/pdf/2019/jul/08/kt.pdf#page=4) |
| Irã | `time.jpeg` | Candidata para a passagem pelo Kheybar, citada no perfil atual do Jériton. A foto de grupo mostra o mesmo escudo verde e arquibancada do retrato `3.jpeg`. Confirmar o contexto da imagem antes de legendar. [Localização do clube](https://globalsportsarchive.com/en/soccer/team/fc-kheybar-khorramabad/28685/) |
| Emirados Árabes Unidos | `alnasr fc dubai.jpeg` | Dubai. Confirmar a natureza do registro antes de descrever qualquer vínculo com o clube. |
| França | `paris.jpeg` | Paris, com a Torre Eiffel. `paris 2.jpeg` é uma alternativa. |
| Espanha | `time2 espanha.jpeg` | O nome do arquivo indica o país. Confirmar a cidade ou o evento se for incluir a informação. |
| Portugal | Fotograma de `salgueiro portugal.mp4` ou outra foto do Jériton | O vídeo mostra uma orientação de treino. Como a página atual atribui o SC Salgueiros a Mário, validar quem orienta no vídeo e qual foi a passagem de Jériton por Portugal antes de usar o material. |
| Brasil | `time3 rioverde.jpeg` | Registro de Rio Verde para representar o país. |

`lugar mt doido 2.jpeg` é uma alternativa para o Kuwait. A fachada com arcadas e a torre ao fundo correspondem ao Palácio Seif. Usar uma só das duas fotos no cartão e completar a galeria com os demais destinos à medida que chegarem as imagens. [Kuwait Times, foto do Palácio Seif](https://kuwaittimes.com/uploads/imported_images/pdf/2019/oct/24/kt.pdf#page=4)

Logo após os países, usar uma foto por registro no futebol, começando pelos três citados no áudio.

| Registro | Arquivo | Legenda a confirmar |
| --- | --- | --- |
| Botafogo | `bota fogo certificacao.jpeg` | Nome da certificação ou contexto da visita. |
| Corinthians | `conrintians certificacao.jpeg` | Nome da certificação ou contexto da visita. |
| Internacional | `internacional certificacao.jpeg` | Nome da certificação ou contexto da visita. |
| Outros registros do acervo | `maringa fc.jpeg`, `jogo das estrelas convidade.jpeg` e `tony atleta dele no paulistao.jpeg` | Maringá, Jogo das Estrelas e Tony no Paulistão. Incluir conforme houver uma legenda que descreva a participação de Jériton. |

## Depoimentos em vídeo e casos reais

- Ativar **Depoimentos em vídeo** antes da inscrição. Começar com a Lê, corredora de trilha, em `testemunho.mp4` (cerca de 1 min). Entre 8–13 s, ela explica que treina com Jériton na MOV. Entre 35–52 s, fala da preparação para correr em montanha e relata seus resultados. Identificar como experiência de acompanhamento na MOV. Usar a legenda embutida e revisar uma transcrição acessível. O player vertical pode carregar com imagem de capa e abrir com os controles nativos. Usar uma grade que acomode de um a três vídeos.
- Usar `post.jpeg` em **Casos reais da consultoria online**. A peça identifica Mari e mostra dois registros datados. Acompanhar a imagem com um texto curto sobre o que está documentado e usar as fotos com autorização de publicação. Acrescentar medidas ou detalhes do plano quando forem fornecidos como parte do caso.

## Execução e aceite

1. **Marca, abertura e biografia.** Preparar os arquivos em `static/img`, atualizar `blocks/brand.html`, `base.html`, `sections/hero.html`, `sections/mentors.html` e `app/landing_content.py`. Revisar cabeçalho, rodapé, páginas de conta e de erro, compartilhamento e as animações ligadas à abertura. Alinhar o nome exibido no checkout, na mensagem do WhatsApp e no contato do rodapé quando o nome comercial e os canais estiverem definidos.
2. **Países e futebol.** Cadastrar os cartões em `app/landing_content.py` e renderizá-los na trajetória, usando arquivos WebP responsivos, texto alternativo e carregamento fora da primeira dobra. Conferir uma foto e uma bandeira por país, um registro por momento e legendas fiéis às imagens.
3. **Depoimentos e casos.** Atualizar `sections/testimonials.html` e `landing.html` para exibir o primeiro relato e o caso da consultoria com os contextos identificados. Preparar a capa e o vídeo comprimido com reprodução sob demanda. Aproveitar os dois vídeos adicionais quando chegarem e tiverem contexto de atendimento e autorização de uso confirmados.
4. **Validação da landing.** Conferir a primeira dobra em 320, 390, 768 e 1440 px, com foco no contraste do título, no recorte do rosto e no acesso ao CTA. Testar navegação por teclado, player e ausência de rolagem lateral. Validar `/` e `/landing/`, executar `manage.py check` e `manage.py test`, e conferir o CTA com visitante, conta sem pagamento e matrícula confirmada para cobrir checkout e WhatsApp.
