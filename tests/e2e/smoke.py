"""Parcours navigateur sur une instance Compose dédiée aux essais."""

import json
import os
import subprocess
from pathlib import Path
from secrets import token_hex, token_urlsafe

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
BASE = "http://127.0.0.1:18080"
PROJECT = "littrust-e2e"


def create_account(email: str, password: str, role: str) -> None:
    subprocess.run(
        ["docker", "compose", "-p", PROJECT, "exec", "-T", "api",
         "python", "-m", "littrust.cli", "add-account", email, "--role", role],
        input=f"{password}\n{password}\n".encode(), cwd=ROOT, check=True, timeout=60,
    )


def exercise_lab(page, suffix: str) -> None:
    title = f"Étude pilote {suffix}"
    page.get_by_label("Titre de l’étude").fill(title)
    page.get_by_label("Problématique").fill("Comment les lecteurs découvrent-ils ce roman ?")
    page.get_by_label("Hypothèses").fill("Les mentions d’expertise seront codées.")
    page.get_by_label("Population cible").fill("18 à 25 ans déclarés")
    page.get_by_role("button", name="Créer l’étude", exact=True).click()
    expect(page.get_by_role("heading", name=title)).to_be_visible()

    page.get_by_role("button", name="Questionnaire", exact=True).click()
    page.get_by_role("button", name="Enregistrer une version", exact=True).click()
    expect(page.get_by_text("Version 1 · Questionnaire pilote", exact=True)).to_be_visible()

    page.get_by_role("button", name="Corpus", exact=True).click()
    with page.expect_download() as pilot:
        page.get_by_role("link", name="Télécharger le corpus pilote fictif").click()
    assert pilot.value.suggested_filename == "lab-pilot-synthetique.csv"
    # Preserve the advertised filename; Playwright may store the download under a UUID.
    page.get_by_label("Fichier du corpus").set_input_files({
        "name": pilot.value.suggested_filename, "mimeType": "text/csv",
        "buffer": Path(pilot.value.path()).read_bytes(),
    })
    page.get_by_label("Provenance", exact=True).fill("Cas fictifs de l’audit")
    page.get_by_role("checkbox", name="J’atteste la provenance", exact=False).check()
    page.get_by_role("button", name="Valider et importer le corpus", exact=True).click()
    expect(page.get_by_text("Lot accepté", exact=True)).to_be_visible()
    page.get_by_role("button", name="Lancer l’analyse lexicale", exact=True).click()
    expect(page.get_by_text("Analyse lexicale terminée.", exact=True)).to_be_visible()

    page.get_by_role("button", name="Annotations", exact=True).click()
    page.get_by_role("button", name="J’ai découvert ce livre à la bibliothèque.", exact=False).click()
    expect(page.get_by_text("Goodreads", exact=True)).to_be_visible()
    page.get_by_text("Indices lexicaux · fr-lexical-1", exact=True).click()
    expect(page.get_by_text("« bibliothèque »", exact=False)).to_be_visible()
    page.get_by_role("checkbox", name="Bibliothèque", exact=True).check()
    page.get_by_label("Extrait · Bibliothèque", exact=True).fill("à la bibliothèque")
    page.get_by_role("button", name="Enregistrer l’annotation", exact=True).click()
    expect(page.get_by_text("Annotation enregistrée.", exact=True)).to_be_visible()
    expect(page.get_by_text("Révision 1", exact=True)).to_be_visible()

    page.get_by_role("button", name="Résultats et exports", exact=True).click()
    expect(page.get_by_text("Aucune mesure directe de confiance", exact=False)).to_be_visible()
    page.get_by_label("Origine des étiquettes").select_option("lexical")
    expect(page.get_by_text("12 observation(s) avec cette méthode", exact=False)).to_be_visible()
    with page.expect_download() as export:
        page.get_by_role("button", name="Télécharger le rapport JSON").click()
    report = json.loads(Path(export.value.path()).read_text(encoding="utf-8"))
    assert report["summary"]["sources"]["library"] == 1
    assert report["summary"]["labeled_n"] == 12 and report["mode"] == "demo"
    assert "observations" not in report
    page.get_by_role("button", name="Mes études", exact=True).click()
    page.get_by_role("button", name=f"Ouvrir {title}", exact=True).click()
    expect(page.get_by_role("heading", name=title)).to_be_visible()


def smoke() -> None:
    suffix = token_hex(4)
    researcher = f"researcher-{suffix}@example.com"
    reader = f"reader-{suffix}@example.com"
    password = token_urlsafe(30)
    admin = f"admin-{suffix}@example.com"
    create_account(researcher, password, "researcher")
    create_account(admin, password, "admin")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1050})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(BASE)
        expect(page.get_by_role("heading", level=1)).to_have_text("Laboratoire de recherche littéraire")
        sample = page.get_by_role("region", name="Une analyse en exemple")
        expect(sample.get_by_text("Plateforme de publication · Goodreads")).to_be_visible()
        sample.get_by_label("Choisir un cas").select_option("distrust")
        sample.get_by_role("button", name="Analyser l’exemple").click()
        expect(sample.get_by_text("Négative", exact=True)).to_be_visible()

        page.get_by_role("link", name="Ouvrir le laboratoire").click()
        expect(page.get_by_role("link", name="Connexion chercheur")).to_be_visible()
        expect(page.get_by_role("heading", name="Nouvelle étude")).to_have_count(0)
        assert page.request.get(BASE + "/laboratoire").headers.get("cache-control") == "no-store"
        page.get_by_role("link", name="Accueil", exact=True).click()
        expect(page.get_by_text("Mode démonstration", exact=False)).to_be_visible()
        expect(page.get_by_role("heading", name="À lire dans le catalogue")).to_be_visible()

        if os.getenv("LITTRUST_SCREENSHOTS") == "1":
            screenshots = ROOT / "test-results"
            screenshots.mkdir(exist_ok=True)
            page.screenshot(path=screenshots / "accueil.png")

        page.get_by_role("link", name="Connexion", exact=True).click()
        login = page.get_by_role("button", name="Se connecter", exact=True)
        login.click()
        expect(page.get_by_text("Saisissez votre adresse e-mail.")).to_be_visible()
        expect(page.get_by_text("Saisissez votre mot de passe.")).to_be_visible()
        page.get_by_label("Adresse e-mail").fill("adresse-invalide")
        page.get_by_label("Mot de passe").fill("court")
        login.click()
        expect(page.get_by_text("Saisissez une adresse e-mail valide.")).to_be_visible()
        expect(page.get_by_text("Utilisez entre 12 et 128 caractères.")).to_be_visible()
        page.get_by_label("Adresse e-mail").fill(f"absent-{suffix}@example.com")
        page.get_by_label("Mot de passe").fill(password)
        login.click()
        expect(page.get_by_role("alert")).to_have_text("Identifiants incorrects.")
        page.get_by_label("Adresse e-mail").fill(researcher)
        login.click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Laboratoire de recherche littéraire")
        exercise_lab(page, suffix)
        page.get_by_role("link", name="Imports", exact=True).click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Imports bibliographiques")

        title = f"Le Voyage de test {suffix}"
        data = (
            "title,author,genre,language,year,description,url\n"
            f"{title},Auteur exemple,Aventure,fr,2025,Notice de test,\n"
        )
        file = page.get_by_label("Fichier CSV")
        file.set_input_files({"name": "test.csv", "mimeType": "text/csv", "buffer": data.encode()})
        page.get_by_label("Source", exact=True).fill("Jeu du test navigateur")
        page.get_by_label("Licence ou statut des droits").fill("Fixture")
        page.get_by_role("checkbox", name="J’ai vérifié", exact=False).check()
        page.get_by_role("button", name="Valider et publier").click()
        expect(page.get_by_text("Import validé", exact=True)).to_be_visible()
        expect(page.get_by_role("button", name="Ouvrir le rapport").first).to_be_visible()

        page.get_by_role("link", name="Catalogue", exact=True).click()
        page.get_by_label("Titre ou auteur").fill(suffix)
        page.get_by_role("button", name="Rechercher", exact=True).last.click()
        page.get_by_role("link", name=title, exact=False).click()
        expect(page.get_by_role("heading", level=1)).to_have_text(title)
        expect(page.get_by_text("Jeu du test navigateur", exact=True)).to_be_visible()

        page.get_by_role("button", name="Déconnexion").click()
        page.get_by_role("link", name="Espace lecteur", exact=True).click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Se connecter")
        page.get_by_role("link", name="Créer un compte lecteur", exact=True).click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Créer un compte lecteur")
        page.get_by_label("Adresse e-mail").fill(reader)
        page.get_by_label("Mot de passe").fill(password)
        page.get_by_role("button", name="Créer mon compte").click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Espace lecteur")
        page.get_by_role("checkbox", name="Aventure").check()
        page.get_by_role("button", name="Enregistrer mes préférences").click()
        expect(page.get_by_text("Votre préférence · Aventure").first).to_be_visible()
        page.goto(BASE + "/recherche")
        expect(page.get_by_text("L’import est réservé aux comptes chercheurs.")).to_be_visible()
        page.get_by_role("button", name="Activer le thème sombre").click()
        page.reload()
        expect(page.locator("html")).to_have_attribute("data-theme", "dark")
        page.goto(BASE + "/admin")
        expect(page.get_by_role("heading", level=1)).to_have_text("Espace lecteur")
        assert page.get_by_role("link", name="Administration").count() == 0

        admin_page = browser.new_page(viewport={"width": 1440, "height": 1050})
        admin_page.on("pageerror", lambda error: errors.append(str(error)))
        admin_page.goto(BASE + "/admin")
        expect(admin_page.get_by_role("heading", level=1)).to_have_text("Se connecter")
        admin_page.get_by_label("Adresse e-mail").fill(admin)
        admin_page.get_by_label("Mot de passe").fill(password)
        admin_page.get_by_role("button", name="Se connecter", exact=True).click()
        expect(admin_page.get_by_role("heading", level=1)).to_have_text("Administration")
        admin_page.reload()
        expect(admin_page.get_by_role("heading", level=1)).to_have_text("Administration")
        admin_page.get_by_role("link", name="Laboratoire", exact=True).click()
        expect(admin_page.get_by_role("heading", name="Une analyse en exemple")).to_be_visible()
        expect(admin_page.get_by_role("heading", name="Nouvelle étude")).to_have_count(0)
        admin_page.get_by_role("link", name="Gérer les accès chercheurs").click()
        expect(admin_page.get_by_role("heading", level=1)).to_have_text("Administration")

        accounts = admin_page.get_by_role("region", name="Comptes utilisateurs")
        accounts.get_by_label("Rechercher par e-mail").fill(reader)
        accounts.get_by_role("button", name="Rechercher", exact=True).click()
        expect(accounts.get_by_text("1 compte", exact=True)).to_be_visible()
        accounts.get_by_label(f"Nouveau rôle pour {reader}").select_option("researcher")
        accounts.get_by_role("button", name=f"Enregistrer le rôle de {reader}").click()
        expect(accounts.get_by_text("Le rôle du compte a été mis à jour.")).to_be_visible()
        expect(accounts.locator(".account-identity").get_by_text("Chercheur", exact=True)).to_be_visible()

        if os.getenv("LITTRUST_SCREENSHOTS") == "1":
            admin_page.screenshot(path=screenshots / "administration.png")

        page.reload()
        expect(page.get_by_role("heading", level=1)).to_have_text("Se connecter")
        page.goto(BASE + "/connexion")
        page.get_by_label("Adresse e-mail").fill(reader)
        page.get_by_label("Mot de passe").fill(password)
        page.get_by_role("button", name="Se connecter", exact=True).click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Laboratoire de recherche littéraire")
        assert not errors, errors
        page.close()
        admin_page.close()

        mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True)
        mobile.goto(BASE)
        expect(mobile.get_by_role("link", name="Explorer le catalogue")).to_be_visible()
        assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        if os.getenv("LITTRUST_SCREENSHOTS") == "1":
            mobile.screenshot(path=screenshots / "accueil-mobile.png")
        mobile.get_by_role("link", name="Créer un compte", exact=True).click()
        expect(mobile.get_by_role("heading", level=1)).to_have_text("Créer un compte lecteur")
        assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        browser.close()
    print("Parcours navigateur validé sur ordinateur et mobile.")


if __name__ == "__main__":
    smoke()
