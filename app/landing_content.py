"""Conteúdo da mentoria online do Jériton."""

METHOD = (
    (
        "Anamnese e avaliação inicial",
        "Avaliação do seu histórico, rotina, nível atual, limitações, equipamentos disponíveis e objetivos.",
    ),
    (
        "Prescrição individualizada",
        "Exercícios, séries, repetições, intervalos e progressão entram no plano de acordo com o seu objetivo.",
    ),
    (
        "Treino no aplicativo",
        "Consulte o planejamento no celular e veja vídeos demonstrativos dos exercícios.",
    ),
    (
        "Suporte e correção técnica",
        "Orientação para tirar dúvidas e corrigir a execução dos exercícios a partir dos vídeos que você enviar.",
    ),
    (
        "Ajustes ao longo do acompanhamento",
        "O plano é revisto conforme você evolui e quando sua rotina ou suas necessidades mudam.",
    ),
)

TRAINING_WEEK = (
    {
        "title": "Plano inicial",
        "days": ("Seg", "Qua", "Sex"),
        "sessions": (
            ("Segunda", "Pernas"),
            ("Quarta", "Braços e costas"),
            ("Sexta", "Corpo inteiro"),
        ),
        "note": "O plano foi montado para três dias. E se nesta semana você só puder treinar na terça e na quinta?",
    },
    {
        "title": "Plano ajustado",
        "days": ("Ter", "Qui"),
        "sessions": (
            ("Terça", "Corpo inteiro · foco em pernas"),
            ("Quinta", "Corpo inteiro · foco em braços e costas"),
        ),
        "note": "Exercícios redistribuídos em dois treinos, com menos séries para caber no tempo disponível.",
    },
)

AUDIENCES = (
    {
        "title": "Está começando?",
        "description": "Veja como fazer os exercícios no app e envie um vídeo seu para receber orientações sobre a execução.",
    },
    {
        "title": "Já treina, mas parou de evoluir?",
        "description": "Revisão de cargas, séries e repetições para identificar o que pode estar limitando sua evolução.",
    },
    {
        "title": "Sua rotina muda toda semana?",
        "description": "Ajustes no plano quando os horários apertam ou quando você precisa treinar em casa.",
    },
)

MENTOR = {
    "formation": "Licenciatura e Bacharelado em Educação Física — FESURV/UNIRV",
    "experience": "Eu atuo na preparação física de atletas e sou proprietário da MOV, centro de reabilitação, prevenção e performance. Também trabalhei no Kheybar Club, no Irã.",
    "credentials": ("FBS Level 1/2", "Especialização em Personal Trainer — IBRAP"),
}

COUNTRIES = (
    ("Brasil", "br", "brasil", "Equipe reunida no gramado em Rio Verde"),
    ("Irã", "ir", "ira", "Jériton com jogadores em campo"),
    ("Kuwait", "kw", "kuwait", "Jériton na Grande Mesquita do Kuwait"),
    ("Emirados Árabes Unidos", "ae", "emirados", "Encontro no estádio em Dubai"),
    ("Espanha", "es", "espanha", "Equipe reunida na quadra de futsal"),
    ("França", "fr", "franca", "Jériton em frente à Torre Eiffel, em Paris"),
)

FOOTBALL = (
    ("Botafogo", "botafogo", "Jériton na arquibancada do estádio"),
    ("Corinthians", "corinthians", "Jériton à beira do campo"),
    ("Internacional", "internacional", "Jériton no campo de treinamento"),
)

TESTIMONIALS = (
    {
        "name": "Lê",
        "role": "Corredora de montanha",
        "video": "video/le.webm",
        "poster": "img/le.webp",
        "summary": (
            "Da musculação às corridas de montanha, com preparação na MOV. "
            "Um relato sobre a transição para as trilhas e os pódios conquistados."
        ),
        "transcript": (
            "Eu sou a Lê, corredora de trail. Subo as montanhas por aí afora no Brasil. "
            "Ainda, em breve, fora do Brasil, né? E eu treino com o Jériton aqui na MOV faz algum tempo. "
            "Alguns anos eu já conheço ele. Jériton me conhece há algum tempo, desde a época que eu era mais musculosa, tipo fisiculturista.",
            "E quando eu decidi ser corredora mesmo, subir montanha, eu busquei ele, busquei o trabalho dele, "
            "que eu sabia da capacidade dele. Sei o quanto ele é um profissional exemplar e busca sempre melhorar o que ele faz.",
            "E desde quando eu comecei a querer subir a montanha eu busquei ele, e desde então a gente faz um trabalho "
            "para prevenir lesão e para ter mais performance. Então, com isso, qual foi o resultado? "
            "O resultado foi nunca ter lesão, ter performance aonde que eu vou, pegar alguns pódios.",
            "E o trabalho aqui na MOV é dinâmico, é alegre, é feliz. E eu te convido a fazer parte dessa equipe "
            "e desse lugar que para mim transformou.",
        ),
    },
)

FAQS = (
    (
        "Como funciona a mentoria online?",
        "Você começa com uma avaliação inicial e recebe seu treino personalizado no app. Durante a mentoria, pode tirar dúvidas, enviar vídeos da execução e receber ajustes conforme evolui.",
    ),
    (
        "O treino é individual?",
        "Sim. O plano considera seu histórico, nível, objetivo, limitações, rotina e os equipamentos a que você tem acesso.",
    ),
    (
        "Posso treinar em casa ou no condomínio?",
        "Sim. O espaço e os equipamentos disponíveis são considerados na montagem do seu plano.",
    ),
    (
        "Como recebo os treinos?",
        "O planejamento é entregue por um aplicativo, onde você consulta seus exercícios e vídeos demonstrativos.",
    ),
    (
        "Posso enviar vídeos dos exercícios?",
        "Sim. Envie vídeos dos exercícios para receber orientações e correções de execução.",
    ),
    (
        "Como funcionam os ajustes?",
        "Ajustes no planejamento a partir da execução dos exercícios, da sua evolução, do seu retorno sobre os treinos e de mudanças na rotina.",
    ),
    (
        "A mentoria funciona para iniciantes?",
        "Sim. A avaliação inicial orienta a escolha de exercícios e a progressão de acordo com seu nível.",
    ),
    (
        "E se eu já treinar e estiver estagnado?",
        "A avaliação ajuda a identificar pontos que podem ser ajustados, como a escolha de exercícios, o volume e a progressão de cargas.",
    ),
    (
        "Como é o suporte?",
        "Você tem um canal direto para tirar dúvidas e enviar vídeos de execução para correção técnica.",
    ),
)

LANDING_CONTEXT = {
    "method": METHOD,
    "weekdays": ("Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"),
    "training_week": TRAINING_WEEK,
    "audiences": AUDIENCES,
    "mentor": MENTOR,
    "countries": COUNTRIES,
    "football": FOOTBALL,
    "testimonials": TESTIMONIALS,
    "faqs": FAQS,
}
