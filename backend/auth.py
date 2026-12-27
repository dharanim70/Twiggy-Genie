
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Literal
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import secrets
import hashlib
import uuid

from backend.database import SessionLocal
from backend.models import User, AuthToken

router = APIRouter()

security = HTTPBearer(auto_error=False)


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Evaluation user profile
class EvalProfile(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: float = 500


# Create evaluation token
@router.post("/api/eval/token")
def create_eval_token(
    profile: EvalProfile,
    db: Session = Depends(get_db)
):
    try:
        user = User(
            name="Eval User",
            email=f"eval_{uuid.uuid4().hex}@twiggy.test",
            password_hash=hashlib.sha256(
                secrets.token_bytes(32)
            ).hexdigest(),
            city=profile.city,
            diet=profile.diet,
            allergens=",".join(profile.allergens),
            budget=profile.budget
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = secrets.token_urlsafe(32)

        token_hash = hashlib.sha256(
            token.encode()
        ).hexdigest()

        auth_token = AuthToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )

        db.add(auth_token)
        db.commit()

        return {
            "token": token,
            "token_type": "bearer",
            "expires_in": 86400
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create evaluation token"
        )


# Verify bearer token
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication token required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = credentials.credentials

    token_hash = hashlib.sha256(
        token.encode()
    ).hexdigest()

    auth_token = db.query(AuthToken).filter(
        AuthToken.token_hash == token_hash
    ).first()

    if auth_token is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Check token expiration
    if auth_token.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=401,
            detail="Authentication token expired",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.query(User).filter(
        User.id == auth_token.user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user


# Test authenticated user
@router.get("/api/me")
def read_me(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "city": current_user.city,
        "diet": current_user.diet,
        "allergens": current_user.allergens.split(",")
        if current_user.allergens else [],
        "budget": current_user.budget
    }
