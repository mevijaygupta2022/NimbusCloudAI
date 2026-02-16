"""Auth router: login and signup."""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func

import models

logger = logging.getLogger(__name__)
from database import get_db
from schemas import UserCreate
from auth import (
    get_password_hash,
    verify_password,
    create_access_token,
)

router = APIRouter(tags=["auth"])


@router.post("/signup")
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user account with a hashed password."""
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = models.User(
        name=user.name,
        email=user.email,
        company_name=user.company_name,
        hashed_password=get_password_hash(user.password),
    )
    db.add(new_user)
    db.commit()
    return {"message": "User created successfully"}


@router.post("/login")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Authenticate by email + password.
    Look up user by email (case-insensitive, trimmed); verify supplied password
    against stored hashed_password (bcrypt); issue JWT valid for 30 minutes.
    Works for any user (seeded or signed up).
    """
    email = (form_data.username or "").strip().lower()
    password = (form_data.password or "").strip()
    logger.info("Login attempt email=%r password_len=%s", email, len(password))
    if not email or not password:
        logger.warning("Login rejected: empty email or password")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.query(models.User).filter(func.lower(models.User.email) == email).first()
    if not user:
        logger.warning("Login rejected: user not found for email=%r", email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    password_ok = verify_password(password, user.hashed_password)
    if not password_ok:
        logger.warning("Login rejected: password verification failed for email=%r", email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": user.email, "company": user.company_name or ""}
    )
    logger.info("Login success for email=%r", email)
    return {"access_token": access_token, "token_type": "bearer"}
