"""
Authentication routes — signup, login, and me.
JWT is issued on signup and login.
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session as DBSession
import bcrypt

from database import get_db
from models.user import User, UserProfile
from schemas.auth import SignupRequest, LoginRequest, TokenResponse, UserOut, UserProfileOut
from agents.profiler_agent import ProfilerAgent
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from jose import jwt, JWTError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

router = APIRouter(prefix="/auth", tags=["auth"])

bearer_scheme = HTTPBearer()
profiler = ProfilerAgent()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(data: dict) -> str:
    payload = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload["exp"] = expire
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: DBSession = Depends(get_db),
) -> int:
    """Dependency: extract and validate JWT, return user_id."""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return int(user_id)
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


@router.post("/signup", response_model=TokenResponse, status_code=201)
def signup(body: SignupRequest, db: DBSession = Depends(get_db)):
    # Check email uniqueness
    existing = db.query(User).filter(User.email == body.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        name=body.name,
        email=body.email,
        hashed_password=hash_password(body.password),
        user_type=body.user_type,
        created_at=datetime.utcnow(),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Build initial empty profile
    initial_profile_data = profiler.build_initial_profile(
        user_type=body.user_type,
        topic_selections=[],
    )
    import json
    profile = UserProfile(
        user_id=user.id,
        xp=0.0,
        level="Beginner",
        profile_json=json.dumps(initial_profile_data),
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user=UserOut.model_validate(user),
        profile=UserProfileOut.model_validate(profile),
    )


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: DBSession = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    user.last_active = datetime.utcnow()
    db.commit()

    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    token = create_access_token({"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user=UserOut.model_validate(user),
        profile=UserProfileOut.model_validate(profile) if profile else None,
    )


@router.get("/me", response_model=TokenResponse)
def get_me(
    user_id: int = Depends(get_current_user_id),
    db: DBSession = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    # Return a dummy token (me endpoint doesn't re-issue token)
    return TokenResponse(
        access_token="",
        user=UserOut.model_validate(user),
        profile=UserProfileOut.model_validate(profile) if profile else None,
    )
