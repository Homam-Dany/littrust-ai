from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .auth import COOKIE, session_account
from .models import Account


def transaction(request: Request) -> Iterator[Session]:
    with request.app.state.database.sessions() as db:
        yield db


DB = Annotated[Session, Depends(transaction)]


def current_user(request: Request, db: DB) -> Account:
    account = session_account(db, request.cookies.get(COOKIE))
    if account is None:
        raise HTTPException(401, "Connexion requise.")
    return account


User = Annotated[Account, Depends(current_user)]


def research_user(account: User) -> Account:
    if account.role != "researcher":
        raise HTTPException(403, "Un compte chercheur est requis.")
    return account


Researcher = Annotated[Account, Depends(research_user)]


def admin_user(account: User) -> Account:
    if account.role != "admin":
        raise HTTPException(403, "Un compte administrateur est requis.")
    return account


Admin = Annotated[Account, Depends(admin_user)]
