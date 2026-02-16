"""Products router: catalog."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import models
from database import get_db
from auth import get_current_user

router = APIRouter(prefix="/products", tags=["products"])


@router.get("")
def get_products(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Fetch the active SaaS product catalog."""
    return db.query(models.Product).filter(models.Product.is_active == True).all()
