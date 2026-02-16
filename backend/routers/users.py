"""Users router: profile and password change."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
from database import get_db
from schemas import PasswordChange
from auth import get_current_user, get_password_hash, verify_password

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def read_users_me(current_user: models.User = Depends(get_current_user)):
    """Return the currently logged-in user's profile."""
    return {
        "email": current_user.email,
        "name": current_user.name,
        "company": current_user.company_name,
    }


@router.post("/me/password")
def change_password(
    passwords: PasswordChange,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Change the current user's password."""
    if not verify_password(passwords.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect current password")

    current_user.hashed_password = get_password_hash(passwords.new_password)
    db.commit()
    return {"message": "Password updated successfully"}
