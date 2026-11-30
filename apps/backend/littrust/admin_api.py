import json
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import delete, func, select

from .dependencies import DB, Admin
from .http import LOGGER
from .models import Account, WebSession
from .schemas import Role

router = APIRouter(prefix="/admin", tags=["Administration"])


class AdminOverview(BaseModel):
    readers: int
    researchers: int
    admins: int


class AdminAccount(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: Role


class AdminAccountPage(BaseModel):
    items: list[AdminAccount]
    total: int
    offset: int
    limit: int


class RoleChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Literal["reader", "researcher"]


@router.get("/overview", response_model=AdminOverview)
def admin_overview(_admin: Admin, db: DB) -> AdminOverview:
    totals = dict(
        db.execute(select(Account.role, func.count()).group_by(Account.role)).tuples().all()
    )
    return AdminOverview(
        readers=totals.get("reader", 0),
        researchers=totals.get("researcher", 0),
        admins=totals.get("admin", 0),
    )


@router.get("/accounts", response_model=AdminAccountPage)
def list_accounts(
    _admin: Admin,
    db: DB,
    q: Annotated[str, Query(max_length=254)] = "",
    role: Role | None = None,
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 15,
) -> dict:
    filters = []
    if q.strip():
        filters.append(Account.email.contains(q.strip().casefold(), autoescape=True))
    if role:
        filters.append(Account.role == role)
    total = db.scalar(select(func.count(Account.id)).where(*filters))
    accounts = db.scalars(
        select(Account)
        .where(*filters)
        .order_by(Account.email, Account.id)
        .offset(offset)
        .limit(limit)
    ).all()
    return {"items": accounts, "total": total, "offset": offset, "limit": limit}


@router.patch("/accounts/{account_id}/role", response_model=AdminAccount)
def change_role(account_id: int, data: RoleChange, admin: Admin, db: DB) -> Account:
    target = db.get(Account, account_id, with_for_update=True)
    if target is None:
        raise HTTPException(404, "Compte introuvable.")
    if target.role == "admin":
        raise HTTPException(403, "Ce compte est administrateur.")
    if target.role == data.role:
        return target

    previous = target.role
    target.role = data.role
    db.execute(delete(WebSession).where(WebSession.account_id == target.id))
    db.commit()
    LOGGER.info(
        json.dumps(
            {
                "event": "account_role_changed",
                "admin_id": admin.id,
                "account_id": target.id,
                "previous_role": previous,
                "new_role": target.role,
            }
        )
    )
    return target
