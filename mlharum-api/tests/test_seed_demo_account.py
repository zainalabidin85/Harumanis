from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base
from models.farm import Farm, GrowthPhase
from models.fruit import Detection, Fruit
from models.tree import Tree
from models.user import User
from routers.dashboard import get_dashboard
from scripts.seed_demo_account import seed


def test_seeding_twice_refreshes_only_the_demo_farm():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, autoflush=False)()
    db.add(GrowthPhase(stage=2, size_min_cm=4.0, days_to_harvest=56))
    db.add(GrowthPhase(stage=3, size_min_cm=4.51, days_to_harvest=49))
    real = User(name="Real", email="real@x.com", password_hash="x")
    db.add(real)
    db.flush()
    db.add(Farm(user_id=real.id, name="Real farm"))
    db.commit()

    farm_id = seed(db, "password1").farms[0].id
    user = seed(db, "password2")
    assert user.farms[0].id == farm_id

    assert db.query(User).count() == db.query(Farm).count() == 2
    assert db.query(Tree).count() == 8
    assert db.query(Fruit).count() == db.query(Detection).count() == 17
    board = get_dashboard(user.farms[0].id, db=db, current_user=user)
    assert (board.total_active_fruits, board.total_harvested_fruits, board.total_aborted_fruits) == (13, 2, 2)
    db.close()
