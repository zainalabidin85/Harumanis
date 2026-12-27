"""Create or refresh the demo farmer account used by Google Play reviewers.

    DEMO_PASSWORD=... venv/bin/python scripts/seed_demo_account.py

Run from mlharum-api/. Touches only DEMO_EMAIL's own farm. Run it again after
1 January: unharvested fruit from an earlier season is closed automatically,
which would leave the demo farm looking empty.
"""
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session

from auth_utils import hash_password
from models import announcement, device_token, farm_image, order, testimonial  # noqa: F401 (register tables)
from models.farm import Farm
from models.fruit import Detection, Fruit
from models.tree import Tree
from models.user import User
from services.harvest_predictor import predict_harvest

DEMO_EMAIL = "playreview@unitani.com"
LAT, LNG = 6.65375, 100.26290
STEP = 0.0002  # about 22 m between trees

# Per tree: (size_cm, days since scanned, state, bagging colour)
TREES = [
    [(4.2, 3, "", "red"), (4.4, 3, "", "red"), (4.9, 9, "", "blue")],
    [(5.3, 12, "", "blue"), (4.1, 2, "", "red")],
    [(4.6, 6, "", "yellow"), (4.3, 6, "", "yellow"), (6.8, 40, "harvested", "blue")],
    [(4.0, 1, "", None)],
    [(5.8, 20, "", "blue"), (4.2, 15, "aborted", None)],
    [(4.5, 5, "", "yellow"), (4.7, 8, "", "yellow")],
    [(7.1, 45, "harvested", "blue"), (4.4, 4, "", "red")],
    [(4.3, 10, "aborted", None), (5.0, 11, "", "blue")],
]


def seed(db: Session, password: str) -> User:
    now = datetime.utcnow()
    user = db.query(User).filter(User.email == DEMO_EMAIL).first()
    if user is None:
        user = User(email=DEMO_EMAIL, role="farmer")
        db.add(user)
    elif user.role != "farmer":
        raise SystemExit(f"{DEMO_EMAIL} is not a farmer account; nothing changed")
    user.name = "Pekebun Demo"
    user.password_hash = hash_password(password)
    user.knuckle_span_cm = 6.5
    db.flush()
    db.refresh(user)

    # Keep the farm row: a signed-in app remembers its id.
    farm = user.farms[0] if user.farms else Farm(user_id=user.id)
    farm.name, farm.location = "Ladang Demo", "Perlis, Malaysia"
    farm.is_public, farm.total_trees = False, len(TREES)
    db.add(farm)
    for old in list(farm.trees):
        db.delete(old)
    db.flush()
    for i, fruits in enumerate(TREES):
        tree = Tree(farm_id=farm.id, tree_number=f"T{i + 1:02d}",
                    gps_lat=LAT + (i // 4) * STEP, gps_lng=LNG + (i % 4) * STEP)
        db.add(tree)
        db.flush()
        for n, (size, age, state, colour) in enumerate(fruits, 1):
            scanned = now - timedelta(days=age)
            det = Detection(tree_id=tree.id, mango_count=1, reference_type="circle",
                            reference_span_cm=1.5, detected_at=scanned)
            db.add(det)
            db.flush()
            harvest_date, _, stage = predict_harvest(size, db)
            db.add(Fruit(
                detection_id=det.id, tree_id=tree.id, label=f"{tree.tree_number}-{n:03d}",
                size_cm=size, growth_stage=stage, harvest_date=harvest_date - timedelta(days=age),
                bbox_x=0, bbox_y=0, bbox_w=0, bbox_h=0, season=now.year, flush_color=colour,
                created_at=scanned,
                is_harvested=state == "harvested", harvested_at=now if state == "harvested" else None,
                is_aborted=state == "aborted", aborted_at=now if state == "aborted" else None,
            ))
    db.commit()
    return user


if __name__ == "__main__":
    from database import SessionLocal

    if len(os.environ.get("DEMO_PASSWORD", "")) < 8:
        raise SystemExit("Set DEMO_PASSWORD (at least 8 characters)")
    session = SessionLocal()
    try:
        u = seed(session, os.environ["DEMO_PASSWORD"])
        print(f"{DEMO_EMAIL}: user {u.id}, farm {u.farms[0].id}, {len(TREES)} trees, {sum(map(len, TREES))} fruit")
    finally:
        session.close()
