from fastapi import APIRouter, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .auth import COOKIE, PASSWORDS, authenticate, open_session, revoke_session
from .config import SESSION_SECONDS
from .dependencies import DB, User
from .models import Account, Book
from .schemas import AccountView, Login, Preferences

router = APIRouter(tags=["Comptes et sessions"])


def issue_cookie(request: Request, response: Response, db: DB, account: Account) -> None:
    token = open_session(db, account, request.cookies.get(COOKIE))
    response.set_cookie(
        COOKIE,
        token,
        httponly=True,
        secure=request.app.state.settings.secure_cookies,
        samesite="strict",
        max_age=SESSION_SECONDS,
        path="/api/v1",
    )


@router.post("/auth/register", response_model=AccountView, status_code=201)
def register(data: Login, request: Request, response: Response, db: DB) -> Account:
    account = Account(
        email=data.email.casefold(), password_hash=PASSWORDS.hash(data.password), role="reader"
    )
    db.add(account)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Impossible de créer ce compte.") from exc
    issue_cookie(request, response, db, account)
    return account


@router.post("/auth/login", response_model=AccountView)
def login(data: Login, request: Request, response: Response, db: DB) -> Account:
    account = authenticate(db, str(data.email), data.password)
    if account is None:
        raise HTTPException(401, "Identifiants incorrects.")
    issue_cookie(request, response, db, account)
    return account


@router.post("/auth/logout", status_code=204)
def logout(request: Request, response: Response, db: DB) -> None:
    revoke_session(db, request.cookies.get(COOKIE))
    db.commit()
    response.delete_cookie(
        COOKIE,
        path="/api/v1",
        samesite="strict",
        httponly=True,
        secure=request.app.state.settings.secure_cookies,
    )


@router.get("/auth/me", response_model=AccountView)
def me(account: User) -> Account:
    return account


@router.put("/profile/preferences", response_model=AccountView)
def preferences(data: Preferences, account: User, db: DB) -> Account:
    known = set(db.scalars(select(Book.genre).distinct().where(Book.genre.in_(data.genres))))
    if known != set(data.genres):
        raise HTTPException(422, "Choisissez des genres présents dans le catalogue.")
    account.genres = data.genres
    db.commit()
    return account
