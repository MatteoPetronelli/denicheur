"""Données fictives de la démo d'entretien : aucune entreprise, personne ni SIRET réels.

Les communes sont réelles (zone de recherche) ; les noms d'entreprises sont inventés.
Les âges sont en jours avant le jour de lancement de la démo.
"""

from typing import NamedTuple


class Entreprise(NamedTuple):
    nom: str
    activite: str
    naf: str
    effectif: str
    commune: str
    distance_km: float
    origine: str  # csv | lba | sirene


class Offre(NamedTuple):
    titre: str
    entreprise: int  # indice dans ENTREPRISES
    piste: str  # alternance | stage
    source: str
    age: int
    score: int
    points_forts: list[str]
    points_faibles: list[str]
    resume: str
    projet: str
    alerte: str | None
    statut: str | None  # None = nouvelle (pas de candidature)
    description: str


ENTREPRISES = [
    Entreprise(
        "Atelier Quatre-Vents",
        "Édition de logiciels applicatifs",
        "58.29C",
        "20-49",
        "Saint-Germain-en-Laye",
        2.1,
        "lba",
    ),
    Entreprise(
        "Brumeval Data", "Traitement de données, hébergement", "63.11Z", "10-19", "Chatou", 5.4, "sirene"
    ),
    Entreprise("Coteaux Logiciels", "Programmation informatique", "62.01Z", "20-49", "Le Pecq", 3.7, "csv"),
    Entreprise(
        "Dunelle Studio", "Programmation informatique", "62.01Z", "10-19", "Rueil-Malmaison", 6.8, "lba"
    ),
    Entreprise(
        "Écluse Numérique", "Conseil en systèmes et logiciels", "62.02A", "50-99", "Nanterre", 9.9, "sirene"
    ),
    Entreprise(
        "Fenaison Technologies",
        "Édition de logiciels applicatifs",
        "58.29C",
        "20-49",
        "Versailles",
        9.6,
        "csv",
    ),
    Entreprise(
        "Grésil Applications", "Programmation informatique", "62.01Z", "10-19", "Le Vésinet", 3.3, "sirene"
    ),
    Entreprise(
        "Houle Informatique",
        "Conseil en systèmes et logiciels",
        "62.02A",
        "100-199",
        "Saint-Cloud",
        10.7,
        "sirene",
    ),
    Entreprise(
        "Isard Logiciel",
        "Édition de logiciels applicatifs",
        "58.29C",
        "20-49",
        "Montigny-le-Bretonneux",
        10.9,
        "lba",
    ),
    Entreprise(
        "Javelot Web", "Programmation informatique", "62.01Z", "10-19", "Maisons-Laffitte", 8.8, "csv"
    ),
    Entreprise("Kermesse Labs", "Programmation informatique", "62.01Z", "20-49", "Suresnes", 11.2, "sirene"),
    Entreprise(
        "Lisière Data", "Traitement de données, hébergement", "63.11Z", "20-49", "Guyancourt", 11.4, "sirene"
    ),
    Entreprise(
        "Mirabelle Systèmes", "Conseil en systèmes et logiciels", "62.02A", "50-99", "Puteaux", 11.6, "lba"
    ),
    Entreprise(
        "Noroît Solutions", "Programmation informatique", "62.01Z", "10-19", "Croissy-sur-Seine", 4.2, "csv"
    ),
    Entreprise(
        "Orée Logiciels", "Édition de logiciels applicatifs", "58.29C", "20-49", "Louveciennes", 3.4, "sirene"
    ),
    Entreprise("Passerelle Code", "Programmation informatique", "62.01Z", "10-19", "Bougival", 4.6, "sirene"),
    Entreprise(
        "Quinconce Informatique", "Conseil en systèmes et logiciels", "62.02A", "20-49", "Poissy", 6.5, "lba"
    ),
    Entreprise(
        "Rivage Interactif",
        "Programmation informatique",
        "62.01Z",
        "10-19",
        "Le Chesnay-Rocquencourt",
        6.9,
        "sirene",
    ),
    Entreprise(
        "Sablier Technologies",
        "Édition de logiciels applicatifs",
        "58.29C",
        "50-99",
        "Vélizy-Villacoublay",
        12.8,
        "sirene",
    ),
    Entreprise(
        "Tamaris Numérique", "Programmation informatique", "62.01Z", "20-49", "Sartrouville", 7.9, "csv"
    ),
    Entreprise(
        "Ubac Data", "Traitement de données, hébergement", "63.11Z", "10-19", "Houilles", 8.6, "sirene"
    ),
    Entreprise(
        "Vallon Applications", "Programmation informatique", "62.01Z", "20-49", "Marly-le-Roi", 1.9, "lba"
    ),
    Entreprise(
        "Wagram Logiciels",
        "Édition de logiciels applicatifs",
        "58.29C",
        "100-199",
        "Boulogne-Billancourt",
        13.0,
        "sirene",
    ),
    Entreprise(
        "Yeuse Informatique", "Conseil en systèmes et logiciels", "62.02A", "20-49", "Plaisir", 11.3, "sirene"
    ),
]

# (indice d'entreprise, statut) : candidatures spontanées, sans offre.
SPONTANEES = [
    (0, "candidature_envoyee"),
    (13, "candidature_envoyee"),
    (21, "interessante"),
    (14, "sans_reponse"),
]
LISTEES = [2, 6, 9, 15, 17, 19]  # proposées dans la liste du jour, pas encore traitées

_W = "Application web"
OFFRES = [
    Offre(
        "Alternance développeur full stack React / Node.js",
        3,
        "alternance",
        "lba",
        1,
        88,
        [
            "Stack React, TypeScript et Node.js identique à la tienne",
            "Équipe produit de 6 développeurs",
            "12 mois, dès que possible",
        ],
        ["Tests end-to-end demandés, peu pratiqués"],
        "Développement des nouvelles fonctionnalités d'une plateforme de réservation en React et Node.js.",
        "Application de recettes",
        None,
        "entretien",
        "Au sein de l'équipe produit, tu développes les écrans et l'API d'une plateforme de réservation.",
    ),
    Offre(
        "Développeur web en alternance – SvelteKit",
        21,
        "alternance",
        "lba",
        2,
        91,
        [
            "SvelteKit en production",
            "À 2 km du domicile",
            "Rythme une semaine école, deux semaines entreprise accepté",
        ],
        ["Petite équipe : peu d'encadrement senior"],
        "Refonte d'un portail client en SvelteKit avec une API Python.",
        "Dénicheur",
        None,
        "candidature_envoyee",
        "Refonte complète d'un portail client : composants SvelteKit, API FastAPI, tests.",
    ),
    Offre(
        "Alternant développeur Python / FastAPI",
        1,
        "alternance",
        "lba",
        3,
        84,
        ["FastAPI et PostgreSQL, déjà pratiqués en stage", "Projet data concret"],
        ["Pandas avancé attendu"],
        "Développement d'API de traitement de données pour des clients industriels.",
        "Infrastructure & analyse de données (DVF)",
        None,
        "relancee",
        "Conception d'API FastAPI qui exposent des traitements de données, conteneurisées avec Docker.",
    ),
    Offre(
        "Alternance développeur IA générative",
        10,
        "alternance",
        "email:indeed",
        2,
        86,
        ["Intégration de LLM via API", "Systèmes multi-agents", "Équipe IA dédiée"],
        ["Niveau Bac+3 minimum, Bac+4 apprécié"],
        "Intégration de modèles de langage dans les outils internes : prompts, évaluation, API.",
        "Assistant boursier multi-agents",
        None,
        "interessante",
        "Tu participes à l'intégration de modèles de langage dans les outils internes.",
    ),
    Offre(
        "Développeur front-end React – alternance 12 mois",
        0,
        "alternance",
        "lba",
        5,
        79,
        ["React et Vite au quotidien", "Proche du domicile"],
        ["Design system maison à apprendre"],
        "Maintenance et évolution de l'interface d'un logiciel métier en React.",
        "Application de recettes",
        None,
        "candidature_envoyee",
        "Évolution de l'interface d'un logiciel métier, en lien avec l'équipe design.",
    ),
    Offre(
        "Alternance développeur TypeScript",
        6,
        "alternance",
        "email:linkedin",
        6,
        76,
        ["TypeScript strict", "Revue de code systématique"],
        ["Mobile React Native en plus du web"],
        "Développement d'une application web et mobile pour des artisans.",
        "Web app JO Paris 2024",
        None,
        "refus",
        "Application web et mobile en TypeScript pour la gestion de chantiers.",
    ),
    Offre(
        "Alternant développeur outils internes et automatisation",
        13,
        "alternance",
        "lba",
        4,
        82,
        ["Automatisation de processus, ton point fort", "Python et API REST"],
        ["Environnement Windows Server"],
        "Automatisation des tâches répétitives des équipes support avec Python.",
        "Dénicheur",
        None,
        "offre",
        "Création de scripts et d'outils internes pour automatiser le support.",
    ),
    Offre(
        "Alternance développeur web PHP / Symfony",
        9,
        "alternance",
        "lba",
        8,
        58,
        ["Équipe bienveillante"],
        ["PHP et Symfony absents du profil", "Maintenance de code ancien"],
        "Maintenance d'un site e-commerce en Symfony.",
        "Application de recettes",
        "Technologie principale absente du profil.",
        None,
        "Maintenance évolutive d'un site e-commerce en PHP Symfony.",
    ),
    Offre(
        "Développeur Java Spring en alternance",
        4,
        "alternance",
        "email:indeed",
        9,
        61,
        ["Java vu en cours"],
        ["Spring jamais pratiqué", "Grande ESN, missions chez le client"],
        "Développement de services Java pour un client bancaire.",
        "Application de recettes",
        None,
        "sans_reponse",
        "Développement de micro-services Java Spring en régie chez un client.",
    ),
    Offre(
        "Alternance développeur Rust / systèmes",
        18,
        "alternance",
        "lba",
        3,
        81,
        ["Rust, ton langage de projet personnel", "Outils desktop"],
        ["Plus éloigné (13 km)"],
        "Développement d'un outil desktop performant en Rust.",
        "RiftMind",
        None,
        "entretien",
        "Développement d'un outil de bureau en Rust avec une interface Tauri.",
    ),
    Offre(
        "Alternant développeur data et tableaux de bord",
        11,
        "alternance",
        "lba",
        7,
        73,
        ["Visualisation de données", "Python et SQL"],
        ["Power BI demandé"],
        "Création de tableaux de bord pour le suivi d'activité.",
        "Infrastructure & analyse de données (DVF)",
        None,
        "candidature_envoyee",
        "Création de tableaux de bord et de pipelines de données.",
    ),
    Offre(
        "Alternance DevOps junior",
        7,
        "alternance",
        "email:indeed",
        10,
        64,
        ["CI/CD GitHub Actions déjà pratiquée"],
        ["Kubernetes et Terraform absents du profil"],
        "Automatisation des déploiements d'applications web.",
        "Infrastructure & analyse de données (DVF)",
        None,
        "refus",
        "Mise en place de pipelines de déploiement et supervision.",
    ),
    Offre(
        "Développeur web Vue.js – alternance",
        12,
        "alternance",
        "lba",
        12,
        69,
        ["Front-end moderne", "Équipe de 10 développeurs"],
        ["Vue.js non pratiqué, proche de Svelte"],
        "Développement d'un back-office en Vue.js.",
        "Web app JO Paris 2024",
        None,
        "sans_reponse",
        "Développement d'un back-office en Vue.js et Laravel.",
    ),
    Offre(
        "Alternance développeur Node.js API",
        16,
        "alternance",
        "lba",
        1,
        80,
        ["Node.js et API REST", "Projet neuf"],
        ["Astreintes ponctuelles"],
        "Construction d'une API pour une application de logistique.",
        "Dénicheur",
        None,
        None,
        "Construction de l'API d'une nouvelle application de logistique.",
    ),
    Offre(
        "Alternant développeur web et IA",
        22,
        "alternance",
        "email:linkedin",
        0,
        87,
        ["Web et IA générative", "Grand éditeur, bon encadrement"],
        ["13 km, trajet plus long"],
        "Intégration d'assistants IA dans un logiciel de gestion.",
        "Assistant boursier multi-agents",
        None,
        None,
        "Intégration d'assistants IA dans un logiciel de gestion utilisé par des PME.",
    ),
    Offre(
        "Alternance développeur applications métier C#",
        23,
        "alternance",
        "lba",
        6,
        70,
        ["C# Blazor déjà utilisé en stage"],
        ["Peu de web moderne"],
        "Évolution d'applications métier en C# et Blazor.",
        "Application de gestion de garanties (stage)",
        None,
        "relancee",
        "Évolution d'applications métier internes en C# et Blazor.",
    ),
    Offre(
        "Alternance technicien support informatique",
        19,
        "alternance",
        "email:indeed",
        4,
        32,
        ["Proche"],
        ["Pas de développement", "Poste de support"],
        "Support utilisateurs et gestion de parc.",
        "Aucun",
        "Poste sans développement.",
        None,
        "Support de niveau 1 et gestion du parc informatique.",
    ),
    Offre(
        "Alternance développeur Angular",
        8,
        "alternance",
        "lba",
        11,
        66,
        ["Éditeur de logiciels stable"],
        ["Angular non pratiqué"],
        "Développement d'écrans Angular pour un logiciel de santé.",
        "Application de recettes",
        None,
        "ignoree",
        "Développement d'écrans Angular pour un logiciel destiné aux cliniques.",
    ),
    Offre(
        "Développeur full stack – alternance startup",
        15,
        "alternance",
        "email:linkedin",
        2,
        83,
        ["Startup, grande autonomie", "React et Python"],
        ["Rythme soutenu"],
        "Développement full stack d'un SaaS de planification.",
        "Dénicheur",
        None,
        "interessante",
        "Tu développes de bout en bout les fonctionnalités d'un SaaS de planification.",
    ),
    Offre(
        "Alternance intégrateur web",
        17,
        "alternance",
        "lba",
        9,
        55,
        ["Front-end"],
        ["Intégration HTML/CSS surtout, peu de logique"],
        "Intégration de maquettes pour des sites vitrines.",
        "Web app JO Paris 2024",
        None,
        None,
        "Intégration de maquettes Figma en HTML, CSS et JavaScript.",
    ),
    Offre(
        "Stage développeur web React – 6 mois",
        5,
        "stage",
        "adzuna",
        2,
        85,
        ["React et TypeScript", "Début en janvier possible"],
        ["Stage, pas alternance"],
        "Développement de nouvelles fonctionnalités d'un logiciel de facturation.",
        "Application de recettes",
        None,
        None,
        "Stage de 6 mois dans l'équipe front-end d'un logiciel de facturation.",
    ),
    Offre(
        "Stage développeur Python – automatisation",
        2,
        "stage",
        "adzuna",
        3,
        78,
        ["Automatisation en Python", "Équipe de 4 développeurs"],
        ["Stage de 4 mois seulement"],
        "Automatisation de traitements de fichiers clients.",
        "Dénicheur",
        None,
        None,
        "Automatisation de traitements de fichiers et d'imports clients.",
    ),
    Offre(
        "Stage développeur IA / LLM",
        10,
        "stage",
        "adzuna",
        1,
        89,
        ["LLM locaux et API", "Sujet de recherche appliquée"],
        ["Stage, pas alternance"],
        "Évaluation et intégration de modèles de langage locaux.",
        "Dénicheur",
        None,
        None,
        "Évaluation de modèles de langage locaux et intégration dans un prototype.",
    ),
    Offre(
        "Stage développeur mobile Flutter",
        20,
        "stage",
        "adzuna",
        5,
        60,
        ["Application grand public"],
        ["Flutter non pratiqué"],
        "Développement d'une application mobile Flutter.",
        "Web app JO Paris 2024",
        None,
        None,
        "Développement d'une application mobile en Flutter.",
    ),
    Offre(
        "Stage analyste de données",
        11,
        "stage",
        "email:indeed",
        7,
        67,
        ["Python et SQL"],
        ["Plus analyse que développement"],
        "Analyse de données de ventes et création de rapports.",
        "Infrastructure & analyse de données (DVF)",
        None,
        None,
        "Analyse des données de ventes et automatisation des rapports.",
    ),
    Offre(
        "Stage développeur web WordPress",
        9,
        "stage",
        "adzuna",
        8,
        41,
        ["Proche"],
        ["WordPress uniquement", "Peu de code"],
        "Création de sites vitrines sous WordPress.",
        "Aucun",
        "Peu de développement réel.",
        None,
        "Création et maintenance de sites vitrines WordPress.",
    ),
    Offre(
        "Stage développeur back-end Node.js",
        16,
        "stage",
        "adzuna",
        4,
        74,
        ["Node.js", "API REST"],
        ["Stage de 5 mois"],
        "Développement d'API pour une application de logistique.",
        "Dénicheur",
        None,
        None,
        "Développement d'API Node.js pour une application de logistique.",
    ),
    Offre(
        "Stage QA automatisation de tests",
        7,
        "stage",
        "email:indeed",
        6,
        63,
        ["Tests automatisés, point fort du profil"],
        ["Poste orienté tests, peu de développement produit"],
        "Écriture de tests automatisés Playwright.",
        "Dénicheur",
        None,
        None,
        "Écriture et maintenance de tests automatisés de bout en bout.",
    ),
]

# Offres écartées par les filtres avant notation : (titre, indice d'entreprise, motif de rejet).
REJETEES = [
    ("Commercial terrain en alternance", 4, "piste_autre"),
    ("Assistant ressources humaines", 7, "piste_autre"),
    ("Chargé de communication alternance", 12, "piste_autre"),
    ("Comptable en alternance", 22, "piste_autre"),
    ("Alternance chargé de recrutement", 18, "piste_autre"),
    ("Technicien de maintenance", 23, "mots_cles_absents"),
    ("Alternance acheteur junior", 8, "mots_cles_absents"),
    ("Gestionnaire de paie", 11, "mots_cles_absents"),
    ("Développeur web confirmé", 4, "mot_exclu:confirme"),
    ("Manager d'équipe technique", 7, "mot_exclu:manager"),
    ("Alternance ingénieur logiciel Bac+5", 18, "diplome_trop_eleve"),
    ("Développeur React à Lyon", 1, "hors_zone"),
    ("Développeur Python à Lille", 16, "hors_zone"),
    ("Développeur full stack 100 % télétravail", 10, "teletravail"),
    ("Alternance développeur web (publiée il y a 2 mois)", 20, "trop_ancienne"),
]

BROUILLONS = {
    # indice d'offre -> (type, contenu)
    1: (
        "email",
        "Madame, Monsieur,\n\nÉtudiant en 3ème année de Bachelor Informatique, je vous propose ma candidature "
        "pour l'alternance de développeur web SvelteKit. Votre refonte de portail client correspond à ce que je "
        "construis déjà : Dénicheur, mon outil de veille d'offres, possède un tableau de bord SvelteKit branché sur "
        "une base SQLite et couvert par des tests automatisés.\n\nDisponible dès que possible, je reste à votre "
        "disposition pour un échange.\n\nCordialement,",
    ),
    2: (
        "relance",
        "Madame, Monsieur,\n\nJe me permets de revenir vers vous au sujet de ma candidature pour "
        "l'alternance de développeur Python / FastAPI, envoyée il y a une semaine. Le poste m'intéresse toujours "
        "beaucoup et je serais heureux d'en parler avec vous.\n\nCordialement,",
    ),
    0: (
        "lettre",
        "Madame, Monsieur,\n\nÉtudiant en 3ème année de Bachelor Informatique, je vous propose ma "
        "candidature pour l'alternance de développeur full stack React / Node.js. Lors de mon stage, j'ai "
        "développé seul une application de gestion de garanties, de l'API à l'interface, avec une intégration "
        "continue.\n\nDans l'attente de vous lire, je vous prie d'agréer, Madame, Monsieur, l'expression de mes "
        "salutations distinguées.",
    ),
}
BROUILLONS_SPONTANES = {
    0: (
        "spontanee",
        "Madame, Monsieur,\n\nÉtudiant en 3ème année de Bachelor Informatique, je vous adresse ma "
        "candidature spontanée pour une alternance de développeur web d'un an. Vos logiciels applicatifs "
        "m'intéressent : je construis des applications complètes en React, SvelteKit et Python.\n\nCordialement,",
    ),
}

# (âge en jours, mode, collectées, retenues, notées, notifiées, durée LLM en s, erreurs)
EXECUTIONS = [
    (14, "auto", 52, 9, 9, 5, 151.0, []),
    (13, "auto", 47, 6, 6, 3, 98.0, []),
    (12, "stage", 31, 4, 4, 2, 70.0, []),
    (11, "auto", 58, 11, 11, 6, 187.0, []),
    (10, "auto", 44, 5, 5, 2, 83.0, ["source adzuna : délai dépassé"]),
    (9, "auto", 39, 3, 3, 2, 51.0, []),
    (8, "auto", 61, 8, 8, 4, 134.0, []),
    (7, "stage", 28, 3, 3, 1, 49.0, []),
    (6, "auto", 49, 7, 7, 4, 120.0, []),
    (5, "auto", 55, 6, 6, 3, 101.0, []),
    (4, "auto", 42, 4, 4, 2, 66.0, []),
    (3, "auto", 50, 7, 7, 5, 118.0, []),
    (2, "auto", 46, 5, 5, 3, 85.0, []),
    (1, "auto", 53, 6, 6, 4, 104.0, []),
    (0, "auto", 40, 4, 4, 2, 69.0, []),
]
