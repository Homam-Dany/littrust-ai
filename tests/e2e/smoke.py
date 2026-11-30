"""Parcours navigateur sur une instance Compose dédiée aux essais."""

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
        expect(page.get_by_role("heading", level=1)).to_contain_text("Comment découvre-t-on")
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
        expect(page.get_by_role("heading", level=1)).to_have_text("Imports bibliographiques")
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
