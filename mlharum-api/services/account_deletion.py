import logging
import os

from sqlalchemy import or_
from sqlalchemy.orm import Session

from config import settings
from models.announcement import Announcement  # noqa: F401 (registers the table)
from models.device_token import DeviceToken
from models.farm import Farm
from models.farm_image import FarmImage
from models.order import Order
from models.testimonial import Testimonial
from models.user import User

logger = logging.getLogger(__name__)

THUMB_DIR = "./storage/thumbnails/farms"


class DeletionBlocked(Exception):
    """reason: "staff" (admin/DOA accounts are managed by the admin) or "paid_order"."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def _is_unsettled(order: Order) -> bool:
    """Money has changed hands but the mango or the farmer's payout is still owed."""
    if not order.is_paid or order.status == "cancelled":
        return False
    return order.status != "delivered" or order.payout_status != "paid"


def delete_account(user: User, db: Session) -> None:
    """Permanently erases the user and everything tied to the account, photo files included."""
    if user.role not in ("farmer", "buyer"):
        raise DeletionBlocked("staff")

    farm_ids = [f.id for f in user.farms]
    orders = db.query(Order).filter(
        or_(Order.buyer_id == user.id, Order.farm_id.in_(farm_ids))
    ).all()
    if any(_is_unsettled(o) for o in orders):
        raise DeletionBlocked("paid_order")

    filenames = [
        name for (name,) in
        db.query(FarmImage.filename).filter(FarmImage.farm_id.in_(farm_ids)).all()
    ]

    db.query(DeviceToken).filter(DeviceToken.user_id == user.id).delete(synchronize_session=False)
    db.query(Testimonial).filter(Testimonial.buyer_id == user.id).delete(synchronize_session=False)
    # Explicit because an order can hang off both the buyer and the farm being removed.
    for farm in db.query(Farm).filter(Farm.id.in_(farm_ids)).all():
        db.delete(farm)
    db.flush()
    db.expire(user)
    db.delete(user)
    db.commit()

    # Only after the commit: a rolled-back deletion must not lose the photos.
    for name in filenames:
        for folder in (settings.farm_images_path, THUMB_DIR):
            try:
                os.remove(os.path.join(folder, name))
            except FileNotFoundError:
                pass
            except OSError as exc:
                logger.error("Could not remove farm photo %s: %s", name, exc)
