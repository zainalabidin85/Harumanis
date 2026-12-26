"""Tree and farm GPS positions are for the farm owner only, never for Beli Harumanis users."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base
from models import announcement, device_token, farm_image, fruit, order, testimonial  # noqa: F401
from models.farm import Farm
from models.tree import Tree
from models.user import User
from routers.dashboard import get_dashboard
from routers.marketplace import get_public_farm, list_public_farms


def test_buyers_get_no_positions_but_the_owner_still_does():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    owner = User(name="F", email="f@x.com", password_hash="x")
    db.add(owner)
    db.flush()
    farm = Farm(user_id=owner.id, name="Kebun", is_public=True, gps_lat=6.44, gps_lng=100.2)
    db.add(farm)
    db.flush()
    db.add(Tree(farm_id=farm.id, tree_number="T01", gps_lat=6.441234, gps_lng=100.201234))
    db.commit()

    summary = list_public_farms(db=db, _=None)[0]
    detail = get_public_farm(farm.id, db=db, _=None)
    tree = detail["trees"][0]
    assert tree.tree_number == "T01"
    # The keys stay, as null, for Beli apps already installed.
    for value in (summary["gps_lat"], summary["gps_lng"], detail["gps_lat"], detail["gps_lng"], tree.gps_lat, tree.gps_lng):
        assert value is None

    assert get_dashboard(farm.id, db=db, current_user=owner).trees[0].gps_lat is not None
    db.close()
