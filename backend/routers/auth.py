"""Auth router: JWT-аутентификация с ролями."""
import os
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext

from ..models import AuthRequest, AuthResponse, UserResponse

router = APIRouter()

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "genbi-dev-secret-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer(auto_error=False)

# Demo users (replace with DB in production)
DEMO_USERS = {
    "admin": {
        "username": "admin",
        "password_hash": pwd_context.hash("admin123"),
        "role": "admin",
        "display_name": "Администратор",
    },
    "analyst": {
        "username": "analyst",
        "password_hash": pwd_context.hash("analyst123"),
        "role": "analyst",
        "display_name": "Аналитик",
    },
    "viewer": {
        "username": "viewer",
        "password_hash": pwd_context.hash("viewer123"),
        "role": "viewer",
        "display_name": "Наблюдатель",
    },
}


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> dict | None:
    if not credentials:
        return None
    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        return None
    username = payload.get("sub")
    if not username or username not in DEMO_USERS:
        return None
    return DEMO_USERS[username]


async def require_auth(user: dict | None = Depends(get_current_user)) -> dict:
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


async def current_user_if_required(
    user: dict | None = Depends(get_current_user),
) -> dict | None:
    """If AUTH_REQUIRED=true, enforce authentication; otherwise allow anonymous."""
    auth_required = os.getenv("AUTH_REQUIRED", "false").lower() == "true"
    if auth_required and not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


def require_role(role: str):
    async def checker(user: dict = Depends(require_auth)) -> dict:
        if user["role"] != role and user["role"] != "admin":
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return checker


@router.post("/login", response_model=AuthResponse)
def login(request: AuthRequest):
    user = DEMO_USERS.get(request.username)
    if not user or not pwd_context.verify(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token({"sub": user["username"], "role": user["role"]})
    refresh_token = create_refresh_token({"sub": user["username"]})

    return AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserResponse(
            username=user["username"],
            role=user["role"],
            display_name=user["display_name"],
        ),
    )


@router.post("/refresh", response_model=AuthResponse)
def refresh_token(refresh_token: str):
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    username = payload.get("sub")
    user = DEMO_USERS.get(username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    access_token = create_access_token({"sub": user["username"], "role": user["role"]})
    new_refresh_token = create_refresh_token({"sub": user["username"]})

    return AuthResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        user=UserResponse(
            username=user["username"],
            role=user["role"],
            display_name=user["display_name"],
        ),
    )


@router.get("/me", response_model=UserResponse)
def get_me(user: dict = Depends(require_auth)):
    return UserResponse(
        username=user["username"],
        role=user["role"],
        display_name=user["display_name"],
    )
