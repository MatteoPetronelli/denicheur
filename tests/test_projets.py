from denicheur.redaction.projets import Projet, choisir_projet, lire_projets

RUST = Projet("VibeDiff", "https://x.test/v", "Rust, Tree-Sitter, Ollama ; diff de code analysé par un LLM")
REACT = Projet("recettes", "https://x.test/r", "Next.js, React, TypeScript ; partage de recettes")
JAVA = Projet("Let's Play", "https://x.test/l", "Java, Spring Boot ; API REST de produits")
CATALOGUE = (REACT, RUST, JAVA)


def test_lire_projets_avec_et_sans_description(tmp_path):
    f = tmp_path / "liens.md"
    f.write_text(
        """github: https://x.test/moi
projet VibeDiff: https://x.test/v | Rust, diff sémantique
projet JO Paris: https://x.test/jo
projet RiftMind: | Rust, Tauri
projet vide:
# NanoDrop | commentaire ignoré
""",
        encoding="utf-8",
    )
    assert lire_projets(f) == (
        Projet("VibeDiff", "https://x.test/v", "Rust, diff sémantique"),
        Projet("JO Paris", "https://x.test/jo", ""),
        Projet("RiftMind", "", "Rust, Tauri"),
    )


def test_fichier_absent(tmp_path):
    assert lire_projets(tmp_path / "absent.md") == ()


def test_offres_differentes_projets_differents():
    assert choisir_projet("Stage développeur Rust (Tree-Sitter)", CATALOGUE) == RUST
    assert choisir_projet("Alternance React et TypeScript", CATALOGUE) == REACT
    assert choisir_projet("Développeur backend Java / Spring Boot", CATALOGUE) == JAVA


def test_les_technologies_comptent_pas_la_prose():
    # « code », « LLM », « partage », « produits » sont après le « ; » : ils ne décident pas
    assert choisir_projet("Java : partage de code de produits LLM", CATALOGUE) == JAVA


def test_les_termes_courts_ia_et_c_diese_comptent():
    ia = Projet("agents", "", "IA, agents ; x")
    dotnet = Projet("garanties", "", "C#, Blazor ; x")
    assert choisir_projet("Stage en IA", (JAVA, ia, dotnet)) == ia
    assert choisir_projet("Développeur C# senior", (JAVA, ia, dotnet)) == dotnet


def test_les_mots_generiques_ne_comptent_pas():
    generique = Projet("a", "", "API, application, interface, local, développement")
    texte = "Stage développement application, API et interface en local, Java"
    assert choisir_projet(texte, (generique, JAVA)) == JAVA


def test_sans_indice_stable_pour_une_cible_et_varie_entre_cibles():
    cibles = [f"SOC{i}\nProgrammation informatique" for i in range(30)]
    choix = [choisir_projet(c, CATALOGUE) for c in cibles]
    assert choix == [choisir_projet(c, CATALOGUE) for c in cibles]
    assert set(choix) == set(CATALOGUE)


def test_catalogue_vide():
    assert choisir_projet("Rust", ()) is None
