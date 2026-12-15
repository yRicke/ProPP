"""Conteúdo da mentoria online da PRO."""

METHOD = (
    (
        "Anamnese e avaliação inicial",
        "A equipe avalia seu histórico, rotina, nível atual, limitações, equipamentos e metas.",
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
        "Tire dúvidas com a equipe e envie vídeos da execução para receber orientações.",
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
        "note": "A equipe redistribuiu os exercícios em dois treinos e reduziu o número de séries para caber no tempo disponível.",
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
        "description": "Se os horários apertarem ou você precisar treinar em casa, a equipe adapta o plano ao que estiver disponível.",
    },
)

MENTORS = (
    {
        "name": "Mario de Andrade",
        "role": "Preparador físico",
        "location": "Portugal",
        "image": "img/mario-de-andrade.webp",
        "width": 675,
        "height": 900,
        "alt": "Mario de Andrade orientando atletas durante um treino no campo",
        "formation": "Bacharelado em Educação Física — UNISUAM",
        "experience": "Preparador físico do SC Salgueiros, em Portugal.",
        "credentials": (
            "FBS Level 1/2 — Sistemas Complexos",
            "EXOS Level 1/2",
            "CFSC Level 1 — Michael Boyle",
        ),
    },
    {
        "name": "Jériton",
        "role": "Prevenção & performance",
        "location": "Irã",
        "image": "img/jeriton.webp",
        "width": 720,
        "height": 900,
        "alt": "Jériton no campo de futebol, acompanhando uma sessão de preparação física",
        "formation": "Licenciatura e Bacharelado em Educação Física — FESURV/UNIRV",
        "experience": "Prevenção e performance no KHEYBAR CLUB (Irã). Proprietário da MOV — Centro de Reabilitação, Prevenção e Performance. Preparador físico de atletas de elite.",
        "credentials": ("FBS Level 1/2", "Especialização em Personal Trainer — IBRAP"),
    },
)

# Publique aqui depoimentos específicos da mentoria, quando estiverem disponíveis.
TESTIMONIALS = ()

FAQS = (
    (
        "Como funciona a mentoria online?",
        "Você começa com uma avaliação inicial. A partir dela, a equipe prepara seu treino no aplicativo e acompanha dúvidas, execução e evolução para orientar os ajustes.",
    ),
    (
        "O treino é individual?",
        "Sim. O plano considera seu histórico, nível, objetivo, limitações, rotina e os equipamentos a que você tem acesso.",
    ),
    (
        "Posso treinar em casa ou no condomínio?",
        "Sim. A equipe considera o espaço e os equipamentos disponíveis na hora de montar o seu plano.",
    ),
    (
        "Como recebo os treinos?",
        "O planejamento é entregue por um aplicativo, onde você consulta seus exercícios e vídeos demonstrativos.",
    ),
    (
        "Posso enviar vídeos dos exercícios?",
        "Sim. Você pode enviar vídeos da execução para receber orientações e correções da equipe.",
    ),
    (
        "Como funcionam os ajustes?",
        "A equipe ajusta o planejamento conforme a execução, a evolução, o retorno sobre os treinos e mudanças na sua rotina.",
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
        "Depois que o Mercado Pago confirma o pagamento, sua matrícula e o contato da equipe pelo WhatsApp ficam disponíveis no site.",
    ),
)

LANDING_CONTEXT = {
    "method": METHOD,
    "weekdays": ("Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"),
    "training_week": TRAINING_WEEK,
    "audiences": AUDIENCES,
    "mentors": MENTORS,
    "testimonials": TESTIMONIALS,
    "faqs": FAQS,
}
