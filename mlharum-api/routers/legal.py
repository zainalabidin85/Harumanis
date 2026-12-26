"""Public pages Google Play requires: privacy policy and web account deletion."""
import os

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from auth_utils import verify_password
from database import get_db
from limiter import limiter
from models.user import User
from services.account_deletion import DeletionBlocked, delete_account

router = APIRouter()

_LEGAL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "legal")

_NOTICES = {
    "deleted": ("ok", "Akaun anda dan datanya telah dipadam.", "Your account and its data have been deleted."),
    "invalid": ("err", "E-mel atau kata laluan salah.", "Wrong email or password."),
    "confirm": ("err", "Sila tandakan kotak pengesahan.", "Please tick the confirmation box."),
    "staff": ("err", "Akaun kakitangan dipadam oleh admin. Hubungi admin@unitani.com.",
              "Staff accounts are deleted by the admin. Contact admin@unitani.com."),
    "paid_order": ("err", "Akaun ini ada pesanan berbayar yang belum selesai. Hubungi admin@unitani.com.",
                   "This account has a paid order that is not settled yet. Contact admin@unitani.com."),
}


def _read(name: str) -> str:
    with open(os.path.join(_LEGAL_DIR, name), encoding="utf-8") as f:
        return f.read()


def _delete_page(notice: str | None = None, status_code: int = 200) -> HTMLResponse:
    html = ""
    if notice:
        kind, ms, en = _NOTICES[notice]
        html = f'<p class="notice {kind}" role="status">{ms}<br/><span lang="en">{en}</span></p>'
    return HTMLResponse(_read("delete-account.html").replace("<!--NOTICE-->", html), status_code=status_code)


@router.get("/privacy", response_class=HTMLResponse)
def privacy():
    return _read("privacy.html")


@router.get("/delete-account", response_class=HTMLResponse)
def delete_account_page():
    return _delete_page()


@router.post("/delete-account", response_class=HTMLResponse)
@limiter.limit("10/minute")
def delete_account_submit(
    request: Request,
    email: str = Form(""),
    password: str = Form(""),
    confirm: str = Form(""),
    db: Session = Depends(get_db),
):
    if not confirm:
        return _delete_page("confirm", 400)
    user = db.query(User).filter(User.email == email.strip()).first()
    if not user or not verify_password(password, user.password_hash):
        return _delete_page("invalid", 400)
    try:
        delete_account(user, db)
    except DeletionBlocked as exc:
        return _delete_page(exc.reason, 409)
    return _delete_page("deleted")
