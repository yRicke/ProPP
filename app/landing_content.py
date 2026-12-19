"""Conteúdo da mentoria online do Jériton."""

METHOD = (
    (
        "Anamnese e avaliação inicial",
        "Jériton avalia seu histórico, rotina, nível atual, limitações, equipamentos e metas.",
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
        "Tire dúvidas com Jériton e envie vídeos da execução para receber orientações.",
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
        "note": "Jériton redistribuiu os exercícios em dois treinos e reduziu o número de séries para caber no tempo disponível.",
    },
)

AUDIENCES = (
    {
        "title": "Estou começando",
        "description": "Veja como fazer os exercícios no app e envie um vídeo seu para receber orientações sobre a execução.",
    },
    {
        "title": "Já treino, mas parei de evoluir",
        "description": "Vamos revisar suas cargas, séries e repetições para entender onde o treino parou de funcionar.",
    },
    {
        "title": "Minha rotina muda toda semana",
        "description": "Se os horários apertarem ou você precisar treinar em casa, Jériton adapta o plano ao que estiver disponível.",
    },
)

MENTOR = {
    "formation": "Licenciatura e Bacharelado em Educação Física — FESURV/UNIRV",
    "experience": "Jériton atua na preparação física de atletas e é proprietário da MOV, centro de reabilitação, prevenção e performance. Sua trajetória inclui o trabalho no Kheybar Club, no Irã.",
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
            "Quando decidiu correr em montanhas, Lê procurou Jériton na MOV. "
            "Ela conta como passou da musculação à preparação para as trilhas "
            "e relembra os pódios que conquistou."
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
        "Você começa com uma avaliação inicial. A partir dela, Jériton prepara seu treino no aplicativo e acompanha dúvidas, execução e evolução para orientar os ajustes.",
    ),
    (
        "O treino é individual?",
        "Sim. O plano considera seu histórico, nível, objetivo, limitações, rotina e os equipamentos a que você tem acesso.",
    ),
    (
        "Posso treinar em casa ou no condomínio?",
        "Sim. Jériton considera o espaço e os equipamentos disponíveis na hora de montar o seu plano.",
    ),
    (
        "Como recebo os treinos?",
        "O planejamento é entregue por um aplicativo, onde você consulta seus exercícios e vídeos demonstrativos.",
    ),
    (
        "Posso enviar vídeos dos exercícios?",
        "Sim. Você pode enviar vídeos da execução para receber orientações e correções de Jériton.",
    ),
    (
        "Como funcionam os ajustes?",
        "Jériton ajusta o planejamento conforme a execução, a evolução, o retorno sobre os treinos e mudanças na sua rotina.",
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
    (
        "O que acontece depois de confirmar minha inscrição?",
        "Depois que o Mercado Pago confirma o pagamento, sua matrícula e o contato de Jériton pelo WhatsApp ficam disponíveis no site.",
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
