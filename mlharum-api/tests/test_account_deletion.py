import os

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from auth_utils import create_access_token, hash_password
from config import settings
from database import Base, get_db
from limiter import limiter
from models.device_token import DeviceToken
from models.farm import Farm
from models.farm_image import FarmImage
from models.fruit import Detection, Fruit
from models.order import Order
from models.testimonial import Testimonial
from models.tree import Tree
from models.user import User
from routers import auth, legal
from services import account_deletion

PASSWORD = "harumanis123"
HASH = hash_password(PASSWORD)


@pytest.fixture
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    event.listen(engine, "connect", lambda c, _: c.execute("PRAGMA foreign_keys=ON"))
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False)()
    yield session
    session.close()


@pytest.fixture
def client(db):
    app = FastAPI()
    app.state.limiter = limiter
    app.include_router(auth.router, prefix="/auth")
    app.include_router(legal.router)
    app.dependency_overrides[get_db] = lambda: db
    limiter.reset()
    return TestClient(app)


@pytest.fixture
def photo_dirs(tmp_path, monkeypatch):
    originals, thumbs = tmp_path / "farms", tmp_path / "thumbs"
    originals.mkdir()
    thumbs.mkdir()
    monkeypatch.setattr(settings, "farm_images_path", str(originals))
    monkeypatch.setattr(account_deletion, "THUMB_DIR", str(thumbs))
    return originals, thumbs


def _user(db, email, role="farmer"):
    user = User(name=email, email=email, password_hash=HASH, role=role)
    db.add(user)
    db.commit()
    return user


def _farm_with_everything(db, owner, buyer, photo="a.jpg", **order):
    farm = Farm(user_id=owner.id, name="Kebun")
    db.add(farm)
    db.flush()
    tree = Tree(farm_id=farm.id, tree_number="T01")
    db.add(tree)
    db.flush()
    det = Detection(tree_id=tree.id, mango_count=1)
    db.add(det)
    db.flush()
    db.add_all([
        Fruit(detection_id=det.id, tree_id=tree.id, label="T01-001", season=2026),
        FarmImage(farm_id=farm.id, filename=photo),
        Testimonial(farm_id=farm.id, buyer_id=buyer.id, rating=5),
        Order(farm_id=farm.id, buyer_id=buyer.id, quantity_kg=1, price_per_kg=20, total_price=20, **order),
        DeviceToken(user_id=owner.id, token=f"tok-{owner.id}"),
    ])
    db.commit()
    return farm


def _auth(user):
    return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}


def _delete(client, user, password=PASSWORD):
    return client.post("/auth/me/delete", json={"password": password}, headers=_auth(user))


def test_farmer_deletion_removes_everything_of_theirs_only(client, db, photo_dirs):
    farmer, other, buyer = _user(db, "f@x.com"), _user(db, "o@x.com"), _user(db, "b@x.com", "buyer")
    _farm_with_everything(db, farmer, buyer, "a.jpg")
    _farm_with_everything(db, other, buyer, "b.jpg")
    for folder in photo_dirs:
        for name in ("a.jpg", "b.jpg"):
            (folder / name).write_bytes(b"x")
    headers = _auth(farmer)

    assert _delete(client, farmer).status_code == 204

    for model in (Farm, Tree, Detection, Fruit, FarmImage, Testimonial, Order, DeviceToken):
        assert db.query(model).count() == 1, model.__name__
    assert {u.email for u in db.query(User)} == {"o@x.com", "b@x.com"}
    for folder in photo_dirs:
        assert os.listdir(folder) == ["b.jpg"]
    assert client.get("/auth/me", headers=headers).status_code == 401


def test_buyer_deletion_keeps_the_farm(client, db, photo_dirs):
    farmer, buyer = _user(db, "f@x.com"), _user(db, "b@x.com", "buyer")
    _farm_with_everything(db, farmer, buyer)
    assert _delete(client, buyer).status_code == 204
    assert db.query(Order).count() == db.query(Testimonial).count() == 0
    assert db.query(Farm).count() == db.query(Fruit).count() == 1


def test_wrong_password_is_400_and_deletes_nothing(client, db):
    user = _user(db, "f@x.com")
    res = _delete(client, user, "wrong")
    assert (res.status_code, res.json()["detail"]) == (400, "wrong_password")
    assert db.query(User).count() == 1


def test_deletion_needs_a_login(client):
    assert client.post("/auth/me/delete", json={"password": "x"}).status_code == 401


@pytest.mark.parametrize("who", ["farmer", "buyer"])
@pytest.mark.parametrize("order,blocked", [
    ({"is_paid": True, "status": "confirmed"}, True),
    ({"is_paid": True, "status": "delivered"}, True),
    ({"is_paid": True, "status": "delivered", "payout_status": "paid"}, False),
    ({"is_paid": True, "status": "cancelled"}, False),
    ({"is_paid": False, "status": "pending"}, False),
])
def test_only_unsettled_paid_orders_block_deletion(client, db, photo_dirs, who, order, blocked):
    users = {"farmer": _user(db, "f@x.com"), "buyer": _user(db, "b@x.com", "buyer")}
    _farm_with_everything(db, users["farmer"], users["buyer"], **order)
    res = _delete(client, users[who])
    assert res.status_code == (409 if blocked else 204)
    assert db.query(User).count() == (2 if blocked else 1)
    if blocked:
        assert res.json()["detail"] == "paid_order"


@pytest.mark.parametrize("role", ["admin", "doa"])
def test_staff_accounts_are_refused(client, db, role):
    res = _delete(client, _user(db, "s@x.com", role))
    assert (res.status_code, res.json()["detail"]) == (409, "staff")


def _web(client, **data):
    return client.post("/delete-account", data=data)


def test_web_page_deletes_with_email_and_password(client, db):
    _user(db, "f@x.com")
    res = _web(client, email="f@x.com", password=PASSWORD, confirm="yes")
    assert res.status_code == 200 and "have been deleted" in res.text
    assert db.query(User).count() == 0


@pytest.mark.parametrize("data", [
    {"email": "f@x.com", "password": "wrong", "confirm": "yes"},
    {"email": "nobody@x.com", "password": PASSWORD, "confirm": "yes"},
    {"email": "f@x.com", "password": PASSWORD},
])
def test_web_page_refuses_bad_requests(client, db, data):
    _user(db, "f@x.com")
    assert _web(client, **data).status_code == 400
    assert db.query(User).count() == 1


def test_public_pages_name_the_app_and_link_up(client):
    privacy, page = client.get("/privacy"), client.get("/delete-account")
    assert privacy.status_code == page.status_code == 200
    for text in (privacy.text, page.text):
        assert "Ai-Harumanis" in text and "admin@unitani.com" in text
    assert "/delete-account" in privacy.text
    assert "<form" in page.text
