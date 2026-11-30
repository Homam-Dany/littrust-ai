from hashlib import sha256
from secrets import token_urlsafe
from time import time

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .config import SESSION_SECONDS
from .models import Account, WebSession

PASSWORDS = PasswordHasher(time_cost=3, memory_cost=19456, parallelism=1)
DUMMY_HASH = PASSWORDS.hash(token_urlsafe(32))
COOKIE = "littrust_session"


def token_hash(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def lookup_account(db: Session, email: str) -> Account | None:
    return db.scalar(select(Account).where(Account.email == email.casefold()))


def authenticate(db: Session, email: str, password: str) -> Account | None:
    account = lookup_account(db, email)
    try:
        PASSWORDS.verify(account.password_hash if account else DUMMY_HASH, password)
    except VerifyMismatchError:
        return None
    if account and PASSWORDS.check_needs_rehash(account.password_hash):
        account.password_hash = PASSWORDS.hash(password)
    return account


def open_session(db: Session, account: Account, previous: str | None) -> str:
    now = int(time())
    db.execute(delete(WebSession).where(WebSession.expires_at <= now))
    revoke_session(db, previous)
    token = token_urlsafe(32)
    db.add(
        WebSession(
            token_hash=token_hash(token), account_id=account.id, expires_at=now + SESSION_SECONDS
        )
    )
    db.commit()
    return token


def revoke_session(db: Session, token: str | None) -> None:
    if token and len(token) == 43:
        db.execute(delete(WebSession).where(WebSession.token_hash == token_hash(token)))


def session_account(db: Session, token: str | None) -> Account | None:
    if token is None or len(token) != 43:
        return None
    query = (
        select(Account)
        .join(WebSession)
        .where(WebSession.token_hash == token_hash(token), WebSession.expires_at > int(time()))
    )
    return db.scalar(query)
