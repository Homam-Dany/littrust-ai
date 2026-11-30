import argparse
from getpass import getpass
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from .auth import PASSWORDS
from .config import MAX_BODY_BYTES, Settings
from .db import Database
from .ingestion import publish_catalog
from .models import Account
from .schemas import Login


def main() -> None:
    parser = argparse.ArgumentParser(description="Administration locale de LitTrust AI.")
    commands = parser.add_subparsers(dest="command", required=True)
    account = commands.add_parser("add-account")
    account.add_argument("email")
    account.add_argument("--role", choices=["reader", "researcher", "admin"], required=True)
    seed = commands.add_parser("load-demo")
    seed.add_argument("csv", type=Path)
    args = parser.parse_args()
    cfg = Settings.from_env()
    database = Database(cfg.database_url)
    database.bind_mode(cfg.mode)
    with database.sessions() as db:
        if args.command == "load-demo":
            if cfg.mode != "demo":
                parser.error("Le catalogue de démonstration exige le mode demo.")
            with args.csv.open("rb") as file:
                payload = file.read(MAX_BODY_BYTES + 1)
            entry = publish_catalog(
                db, payload, "Project Gutenberg", "Domaine public aux États-Unis", None
            )
            print(entry.quality)
            if entry.quality["status"] != "published":
                raise SystemExit(1)
            return

        password = getpass("Mot de passe (12 à 128 caractères) : ")
        if password != getpass("Confirmez le mot de passe : "):
            parser.error("Les mots de passe diffèrent.")
        try:
            data = Login(email=args.email, password=password)
        except ValidationError as exc:
            fields = {error["loc"][0] for error in exc.errors(include_input=False)}
            if "email" in fields:
                parser.error("Saisissez une adresse e-mail valide.")
            parser.error("Le mot de passe doit contenir entre 12 et 128 caractères.")
        db.add(
            Account(
                email=data.email.casefold(), role=args.role, password_hash=PASSWORDS.hash(password)
            )
        )
        try:
            db.commit()
        except IntegrityError:
            parser.error("Impossible de créer ce compte.")
        print(f"Compte créé. Adresse de connexion : {data.email.casefold()}")


if __name__ == "__main__":
    main()
