"""NimbusCloud Enterprise API - main app and health."""
from fastapi import FastAPI

import models
from database import engine, Base, SessionLocal
from auth import get_password_hash
from routers import auth, users, products, quotes

Base.metadata.create_all(bind=engine)

app = FastAPI(title="NimbusCloud Enterprise API")

# Optional: ensure one seed user exists so login works if seeder was never run
SEED_EMAIL = "admin1@nimbuscloud.com"
SEED_PASSWORD = "password123"


@app.on_event("startup")
def ensure_seed_user():
    """Create admin1@nimbuscloud.com with password123 if missing. All other users (seeded or signup) work the same way."""
    db = SessionLocal()
    try:
        if db.query(models.User).filter(models.User.email == SEED_EMAIL).first():
            return
        user = models.User(
            name="Admin User 1",
            email=SEED_EMAIL.lower(),
            company_name="NimbusCloud Demo",
            hashed_password=get_password_hash(SEED_PASSWORD),
        )
        db.add(user)
        db.commit()
    finally:
        db.close()


@app.get("/health")
def health():
    """Lightweight health check for Docker/load balancers (no DB)."""
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(products.router)
app.include_router(quotes.router)
