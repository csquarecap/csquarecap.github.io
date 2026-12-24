"""French text for the site: English text as it appears in build.py -> French.

Written to read as natural French, not word for word. Plain apostrophes and spaces are fine here:
typo() turns them into typographic ones (’ and non-breaking spaces before ? ! : ;).
The French pages fail to build if a text is missing here, so nothing stays in English by accident.
"""
import re


def typo(text):
    text = text.replace("'", "’")
    text = re.sub(r" ([?!:;])", "\u00a0\\1", text)
    return re.sub(r"(\d) k€", "\\1\u00a0k€", text)


def strings(n, email):
    return {english: typo(french) for english, french in texts(n, email).items()}


def texts(n, email):
    return {
        # ----- Page titles and descriptions in Google results
        'C Square Capital | Family Office for B2B Tech & AI Startups': "C Square Capital | Family office pour la tech B2B et l'IA",
        'C Square Capital is a Paris-based family office of operators investing €10K-€50K in B2B technology and AI startups with early traction, from pre-seed to Series A, worldwide.': "C Square Capital, family office parisien, investit de 10 k€ à 50 k€ dans des startups B2B et IA qui ont déjà de premiers clients, du pre-seed à la série A, partout dans le monde.",
        f"Portfolio: {n} B2B Tech & AI Startups | C Square Capital": f"Portefeuille : {n} startups B2B et IA | C Square Capital",
        f"The {n} B2B technology and AI startups backed by C Square Capital, including Brickwise, Karumi, Amera, LunaBill, Autoresearch, Metorial, Nebula Security and Zaplar.": f"Les {n} startups B2B et IA soutenues par C Square Capital, dont Brickwise, Karumi, Amera, LunaBill, Autoresearch, Metorial, Nebula Security et Zaplar.",
        "Team: Michel Combes & Partners | C Square Capital": "Notre équipe | C Square Capital",
        "Meet the operators behind C Square Capital, led by Chairman & Founder Michel Combes, CEO of Lambda.ai and former CEO of SoftBank International.": "Les entrepreneurs et dirigeants de C Square Capital, réunis autour de son président-fondateur Michel Combes, CEO de Lambda.ai et ancien CEO de SoftBank International.",
        "Contact & Pitch Us | C Square Capital": "Contact | C Square Capital",
        'Raising a pre-seed to Series A round in B2B tech or AI, with early traction? Send your deck to contact@csquarecap.com. Based in Paris, investing globally, reply in 2-3 business days.': "Vous levez des fonds dans la tech B2B ou l'IA et avez déjà de premiers clients ? Envoyez votre deck à contact@csquarecap.com. Réponse sous 2 à 3 jours ouvrés.",
        "Page not found | C Square Capital": "Page introuvable | C Square Capital",
        "C Square Capital, smart capital from builders": "C Square Capital, un family office d'entrepreneurs",
        "Smart Capital from Builders": "Un family office d'entrepreneurs",

        # ----- Navigation, header, footer
        "Skip to content": "Aller au contenu",
        "C Square Capital, home": "C Square Capital, accueil",
        "Main": "Navigation principale",
        "Home": "Accueil",
        "Portfolio": "Portefeuille",
        "Our Team": "Équipe",
        "Contact": "Contact",

        # ----- Home
        "Smart Capital": "Un family office",
        "from Builders": "d'entrepreneurs",
        'C Square Capital brings capital and hands-on operating experience to ambitious B2B technology and AI founders, from pre-seed to Series A.': "C Square Capital investit dans des startups B2B et IA, du pre-seed à la série A, et accompagne leurs fondateurs avec une expérience de dirigeants et d'entrepreneurs.",
        "View Portfolio": "Voir le portefeuille",
        'Founded in 2025 by the Combes and Comets families, we bring our experience as operators in technology, finance, pharmaceuticals, and infrastructure to early-stage B2B technology and AI companies.': "Fondé en 2025 par les familles Combes et Comets, C Square Capital investit dans de jeunes entreprises B2B et IA. Ses associés ont dirigé des entreprises dans la tech, la finance, la pharma et les infrastructures.",
        "What We Look For": "Ce que nous recherchons",
        "Builder Mindset": "Un profil d'entrepreneur",
        'Founders with the courage and resilience to build from scratch, who see problems as opportunities.': "Des fondateurs capables de partir de zéro, avec le courage et la ténacité que cela demande.",
        'Real-World Impact': "Un problème concret",
        'Technology companies solving genuine pain points for businesses, not solutions searching for problems.': "Des entreprises technologiques qui répondent à un besoin avéré de leurs clients professionnels.",
        'Coachable Ambition': "De l'ambition et de l'écoute",
        'Teams that dream big but stay grounded, value honest feedback, and iterate quickly.': "Des équipes ambitieuses et lucides, ouvertes à la critique et capables d'itérer vite.",
        "Investment Thesis": "Notre thèse d'investissement",
        "Check Size": "Ticket",
        "€10K - €50K": "10 k€ à 50 k€",
        "Initial investment per company": "Premier investissement par entreprise",
        "Stage": "Stade",
        "Pre-seed to Series A": "Du pre-seed à la série A",
        'Early-stage focus with follow-on capacity': "Avec possibilité de réinvestir aux tours suivants",
        "Geography": "Géographie",
        "Global": "Partout dans le monde",
        "Location agnostic, talent first": "Sans restriction géographique",
        "Sectors": "Secteurs",
        "B2B Tech &amp; AI": "Tech B2B et IA",
        "Focus on enterprise software, biotech, fintech, infrastructure": "Logiciels d'entreprise, biotech, fintech et infrastructure",
        f"{n} Companies Backed": f"{n} participations",
        "More Than Just Capital": "Ce que nous apportons",
        "Operational Expertise": "Une expérience de dirigeants",
        "35+ years scaling telecoms, tech, and industrial companies. We've sat in your seat, from CEO to board member across multiple continents.": "Plus de 35 ans à la direction et au conseil d'administration d'entreprises des télécoms, de la tech et de l'industrie, sur plusieurs continents.",
        'Strategic Network': "Un réseau de décideurs",
        'Direct access to decision-makers across telecommunications, enterprise software, pharma, and infrastructure. Warm intros that open doors.': "Un accès direct à des dirigeants des télécoms, du logiciel, de la pharma et des infrastructures, et des mises en relation ciblées.",
        'Patient Capital': "Un horizon long",
        'Family office structure means no fund timelines, no pressure for premature exits. We move at the pace your business requires.': "Nous investissons un capital familial, sans échéance de fonds ni pression pour une sortie anticipée. Nous nous adaptons au rythme de l'entreprise.",
        "Questions Founders Ask": "Questions fréquentes",
        'Ready to scale together?': "Présentez-nous votre projet",

        "Meet the team": "Voir l'équipe",
        "CEO of Lambda.ai, former CEO of SoftBank International": "CEO de Lambda.ai, ancien CEO de SoftBank International",
        "Entrepreneur, tech and AI expertise": "Entrepreneur, spécialiste de la tech et de l'IA",
        "Consulting and startup growth": "Consulting et croissance des startups",
        "Serial entrepreneur, ~20 patents": "Entrepreneur en série, une vingtaine de brevets",
        "Tech platforms and data products": "Plateformes tech et produits data",
        "Science, regulation and innovation": "Science, réglementation et innovation",
        "We reply within 2-3 business days": "Réponse sous 2 à 3 jours ouvrés",

        # ----- FAQ
        "What is C Square Capital?": "Qu'est-ce que C Square Capital ?",
        'C Square Capital is a Paris-based family office founded in 2025 by the Combes and Comets families. We invest our own capital in early-stage B2B technology and AI startups, and support founders with our experience as operators.': "C Square Capital est un family office parisien fondé en 2025 par les familles Combes et Comets. Nous investissons nos propres capitaux dans des startups B2B et IA, et nous accompagnons leurs fondateurs avec notre expérience de dirigeants.",
        'What stage and check size do you invest at?': "À quel stade et pour quel montant investissez-vous ?",
        'We invest from pre-seed to Series A, in companies with early traction such as first revenue or paying customers. Initial checks range from €10K to €50K per company, with capacity to follow on in later rounds.': "Nous investissons du pre-seed à la série A, dans des entreprises qui ont déjà un premier chiffre d'affaires ou des clients payants. Le premier ticket est compris entre 10 k€ et 50 k€, avec possibilité de réinvestir aux tours suivants.",
        "Which sectors and geographies do you cover?": "Quels secteurs et quels pays couvrez-vous ?",
        'B2B technology and AI: enterprise software, biotech, fintech and infrastructure. We are location agnostic and invest globally.': "La tech B2B et l'IA : logiciels d'entreprise, biotech, fintech et infrastructure. Nous investissons dans tous les pays.",
        "How is a family office different from a venture capital fund?": "Quelle est la différence avec un fonds de capital-risque ?",
        'We invest family capital, so there are no fund timelines and no pressure for premature exits. We move at the pace the business requires.': "Nous investissons un capital familial : il n'y a ni échéance de fonds, ni pression pour une sortie anticipée. Nous nous adaptons au rythme de l'entreprise.",
        "How do I pitch C Square Capital?": "Comment vous présenter mon projet ?",
        f"Email your deck to {email} with the problem you solve, your solution, traction, team and the round you are raising. We reply within 2-3 business days.": f"Envoyez votre deck à {email}, en précisant le problème traité, votre solution, votre traction, votre équipe et le montant de la levée. Nous répondons sous 2 à 3 jours ouvrés.",

        # ----- Portfolio page
        'Backing exceptional founders building the future of B2B technology and AI. From biotech to fintech, these companies are solving real problems with breakthrough innovation.': "Des startups B2B et IA, de la biotech à la fintech, retenues pour la qualité de leurs fondateurs et l'importance du problème qu'elles résolvent.",
        "Portfolio companies": "Startups du portefeuille",
        "C Square Capital portfolio companies": "Startups du portefeuille de C Square Capital",

        # sectors
        "All": "Tous",
        "Filter by sector": "Filtrer par secteur",
        "Healthcare & Life Sciences": "Santé et sciences de la vie",
        "Finance & Legal": "Finance et juridique",
        "Software Infrastructure & Security": "Infrastructure logicielle et sécurité",
        "Sales & Marketing": "Vente et marketing",
        "Industry & Robotics": "Industrie et robotique",
        "Real Estate, Services & Government": "Immobilier, services et collectivités",
        "Travel & Hospitality": "Voyage et hôtellerie",
        "Content & Productivity": "Contenus et productivité",

        # company descriptions
        "Automating claims processing workflows for health insurance payers": "Automatise le traitement des demandes de remboursement pour les assureurs santé",
        "Agentic case workup for personal injury firms": "Des agents IA qui montent les dossiers des avocats en préjudice corporel",
        "AI agents that handle quotes and orders for manufacturers": "Des agents IA qui traitent les devis et les commandes des industriels",
        "AI that plans and runs chemical synthesis for pharma and biotech": "Une IA qui planifie et réalise la synthèse de molécules pour la pharma et la biotech",
        "Dynamic pricing software for service businesses": "Un logiciel de prix dynamiques pour les entreprises de services",
        "AI assistant for building-product manufacturers: technical answers and quotes": "Un assistant IA pour les fabricants du bâtiment : réponses techniques et devis",
        "AI property manager for landlords and estate agents": "Un gestionnaire IA pour les propriétaires bailleurs et les agences immobilières",
        "Verifiable / confidential compute platform (open-core)": "Une plateforme de calcul confidentiel et vérifiable (open core)",
        "AI agents that build and launch campaigns in marketing teams' own tools": "Des agents IA qui créent et lancent les campagnes des équipes marketing, dans leurs propres outils",
        "Voice AI for local government": "Une IA qui répond au téléphone pour les collectivités locales",
        "AI-native linear": "Linear, repensé pour l'IA",
        "Automated research for the formal verification of software": "La recherche automatisée appliquée à la vérification formelle des logiciels",
        "AI marketing campaigns tailored to hundreds of audiences": "Des campagnes marketing créées par l'IA et déclinées pour des centaines d'audiences",
        "AI agents that give live, personalized product demos": "Des agents IA qui font des démos produit en direct, adaptées à chaque prospect",
        "AI filmmaking platform, from script to finished film": "Une plateforme de création de films par IA, du scénario au film fini",
        "AI agents that chase unpaid claims for hospital billing teams": "Des agents IA qui relancent les assureurs pour les équipes de facturation des hôpitaux",
        "Open-source gateway connecting AI agents to company tools via MCP": "La passerelle open source qui relie les agents IA aux outils de l'entreprise, via MCP",
        "AI security platform that finds and fixes flaws in code and cloud": "Une plateforme de sécurité par IA qui trouve et corrige les failles du code et du cloud",
        "Robots for electronics assembly, deployed as a managed service": "Des robots d'assemblage électronique, installés et exploités pour le client",
        "Attraction tickets with a personalized guide included": "Des billets pour les sites touristiques, avec un guide personnalisé inclus",
        "AI back office for fintechs and banks: fraud, KYC and underwriting": "L'IA qui automatise le back-office des fintechs et des banques : fraude, KYC et octroi de crédit",
        'Publishing platform for AI agent skills': "La plateforme où publier des skills pour agents IA",
        "AI assistant for your email and calendar": "Un assistant IA pour vos e-mails et votre agenda",
        "Managed local-creator marketing for independent restaurants": "Des campagnes clés en main avec des créateurs locaux, pour les restaurants indépendants",
        "AI-native operating system for hotels": "Le logiciel de gestion des hôtels, repensé pour l'IA",

        'Open-source GitHub alternative in Rust for OSS maintainers': "Une alternative à GitHub, open source et écrite en Rust, pour ceux qui maintiennent des projets libres",
        "Turns any process into a step-by-step guide, then runs it": "Transforme n'importe quel processus en guide pas à pas, puis l'exécute",
        "AI-native tax firm for US R&D tax credits": "Un cabinet fiscal construit sur l'IA, spécialiste du crédit d'impôt recherche américain",
        'The pit crew for deployed machines and robots': "La maintenance des machines et des robots en service",
        'Travel search & booking infrastructure for AI agents': "Permet aux agents IA de chercher et de réserver des voyages",
        "AI-led buyer interviews, turned into marketing campaigns": "Interroge les acheteurs grâce à l'IA et en tire des campagnes marketing",
        'AI operations for private & structured credit': "L'IA qui gère les opérations du crédit privé et structuré",
        'Professional Services': "Services aux entreprises",
        'Robotics': "Robotique",
        # ----- Team page
        "Meet the Team": "L'équipe",
        "Founders, operators, and industry veterans who've built, scaled, and exited companies across telecommunications, technology, pharmaceuticals, and infrastructure. We bring battle-tested experience to every partnership.": "Les membres de l'équipe ont créé, développé et cédé des entreprises dans les télécoms, la tech, la pharma et les infrastructures. Ils mettent cette expérience au service des fondateurs.",
        "Chairman & Founder": "Président-fondateur",
        "Managing Partner": "Managing Partner",
        "Partner": "Partner",
        "Advisor": "Advisor",
        "View profile on Wikipedia": "Voir sa page Wikipédia",
        "{name} on LinkedIn": "{name} sur LinkedIn",
        "{name}, {role} at C Square Capital": "{name}, {role} chez C Square Capital",
        'Former Fortune 500 CEO with over 35 years of executive leadership in telecommunications and technology. Michel is CEO of Lambda.ai and a board member at Philip Morris, after serving as CEO of SoftBank International and leading global companies including Sprint, Altice, Vodafone, and Alcatel-Lucent.': "Ancien CEO d'un groupe du Fortune 500, Michel dirige des entreprises de télécoms et de tech depuis plus de 35 ans. Il est aujourd'hui CEO de Lambda.ai et administrateur de Philip Morris. Il a été CEO de SoftBank International et a fait partie des dirigeants de Sprint, Altice, Vodafone et Alcatel-Lucent.",
        'Michel brings strategic depth, operational excellence, and a lifelong passion for technology and innovation. His experience spans multiple continents, industries, and stages of company growth, from turnarounds to scale-ups to public markets.': "Redressement, forte croissance, sociétés cotées : Michel a dirigé des entreprises à tous les stades, dans plusieurs secteurs et sur plusieurs continents. Il apporte à C Square Capital sa vision stratégique et son expérience opérationnelle.",
        "Adrien runs C Square Capital day to day, from selecting startups to following the portfolio. Works at Contentsquare on the value that software brings to large companies, after a background in M&A. Also develops gyms in Spain.": "Adrien gère C Square Capital au quotidien, de la sélection des startups au suivi des participations. Il travaille chez Contentsquare, sur la valeur que le logiciel apporte aux grandes entreprises, après une expérience en fusions-acquisitions. Il développe aussi des salles de sport en Espagne.",
        'Startup scaling experience through data, operations, and venture capital. Growth expert with a founder-first approach to early-stage support.': "Thibault a contribué à la croissance de startups par la data, les opérations et le capital-risque. Il apporte cette expertise aux fondateurs dès les premiers stades.",
        'Serial entrepreneur with multiple exits and ~20 patents. Deep product thinking and operational pragmatism for early-stage founders.': "Entrepreneur, Olivier a revendu plusieurs entreprises et déposé une vingtaine de brevets. Il conseille les fondateurs sur le produit et l'opérationnel.",
        "Experience scaling tech platforms and building data-driven products in global teams. Brings a builder's mindset and data expertise to help founders turn vision into scalable systems.": "Antoine a développé des plateformes tech et des produits data dans des équipes internationales. Son apport : l'expertise data et la construction de produits capables de passer à l'échelle.",
        'Career bridging science, executive roles in regulation, and innovation. Provides strategic oversight and bridges the gap between research, regulation, and entrepreneurship.': "Recherche scientifique, postes de direction dans la régulation, innovation : Marie-Pierre apporte un regard stratégique et fait le lien entre recherche, régulation et entrepreneuriat.",

        # ----- Contact page
        "Let's Build": "Présentez-nous",
        "Together": "votre projet",
        "Whether you're raising your first round or looking for strategic partners who've been in your shoes, we'd love to hear from you.": "Vous préparez une levée ou cherchez des investisseurs qui ont une expérience de dirigeants ? Écrivez-nous.",
        "Follow us on LinkedIn": "Notre page LinkedIn",
        "Send your deck": "Envoyer un deck",
        'What to Include': "Le contenu de votre deck",
        "The Problem": "Le problème",
        "What pain point are you solving? Why now?": "Quel problème traitez-vous, et pourquoi maintenant ?",
        "Your Solution": "La solution",
        "How does your product uniquely address this problem?": "En quoi votre produit est-il différent ?",
        "Traction": "La traction",
        "Revenue, users, partnerships: share what you've achieved so far": "Chiffre d'affaires, utilisateurs, partenariats : vos résultats à ce jour",
        "The Team": "L'équipe",
        "Who's building this? What makes your team special?": "Qui sont les fondateurs, et quelle est leur expérience du sujet ?",
        "The Ask": "La levée",
        "How much are you raising? What terms?": "Combien levez-vous, et à quelles conditions ?",

        # ----- Legal page
        "Legal Notice & Privacy | C Square Capital": "Mentions légales et confidentialité | C Square Capital",
        "Publisher, hosting and privacy information for the C Square Capital website.": "Éditeur, hébergeur et protection des données du site de C Square Capital.",
        "Legal Notice & Privacy": "Mentions légales et confidentialité",
        "Publisher": "Éditeur",
        "Hosting": "Hébergement",
        "Privacy": "Confidentialité",
        "Company": "Société",
        "Publication director": "Directeur de la publication",
        "Email": "E-mail",
        "C Square Capital, a French société civile with share capital of {capital}": "C Square Capital, société civile au capital de {capital}",
        "{name}, manager (gérant)": "{name}, gérant",
        "When you write to us": "Quand vous nous écrivez",
        "We use the information you send us (contact details, pitch deck, company data) to assess your project and reply to you. The legal basis is our legitimate interest in reviewing investment opportunities.": "Nous utilisons les informations que vous nous envoyez (coordonnées, deck, données sur votre entreprise) pour étudier votre projet et vous répondre. La base légale est notre intérêt légitime à examiner des opportunités d'investissement.",
        "Who has access": "Qui y a accès",
        "The partners and advisors of C Square Capital, and the providers we use for email, storage and document analysis, including artificial intelligence tools. Some are based in the United States. We do not sell your data.": "Les associés et advisors de C Square Capital, et les prestataires que nous utilisons pour la messagerie, le stockage et l'analyse de documents, y compris des outils d'intelligence artificielle. Certains sont établis aux États-Unis. Nous ne vendons pas vos données.",
        "How long we keep it": "Durée de conservation",
        "Up to three years after our last contact, or for as long as we are an investor in your company.": "Jusqu'à trois ans après notre dernier contact, ou aussi longtemps que nous sommes investisseurs dans votre entreprise.",
        "Cookies and visits": "Cookies et mesure d'audience",
        "This site does not measure its audience. Your browser may remember your choice of language. Our host keeps technical logs to run and secure the site.": "Ce site ne mesure pas son audience. Votre navigateur peut retenir votre choix de langue. Notre hébergeur conserve des journaux techniques pour faire fonctionner et sécuriser le site.",
        "Visits are counted with Cloudflare Web Analytics, which uses no cookies and does not identify visitors. Your browser may remember your choice of language. Our host keeps technical logs to run and secure the site.": "Les visites sont comptées avec Cloudflare Web Analytics, sans cookies et sans identifier les visiteurs. Votre navigateur peut retenir votre choix de langue. Notre hébergeur conserve des journaux techniques pour faire fonctionner et sécuriser le site.",
        "Your rights": "Vos droits",
        f"You can ask to access, correct or delete your data, or object to its use, by writing to {email}. You can also file a complaint with the CNIL (cnil.fr), the French data protection authority.": f"Vous pouvez demander l'accès à vos données, leur correction ou leur suppression, ou vous opposer à leur utilisation, en écrivant à {email}. Vous pouvez aussi adresser une réclamation à la CNIL (cnil.fr).",

        # ----- 404
        "Not raising yet?": "Vous ne levez pas encore ?",
        "We're always happy to meet interesting founders early. Building relationships takes time, and we invest in people first.": "Nous rencontrons volontiers les fondateurs en amont d'une levée. Une relation se construit dans la durée, et nous investissons d'abord dans des personnes.",
        "Page not found": "Page introuvable",
        "This page doesn't exist or has moved.": "Cette page n'existe pas ou a été déplacée.",
        "Go to the home page": "Retour à l'accueil",
    }
