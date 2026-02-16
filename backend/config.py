"""Application configuration."""
SECRET_KEY = "super-secret-enterprise-key-do-not-share"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Token expires in 30 minutes; user must log in again
