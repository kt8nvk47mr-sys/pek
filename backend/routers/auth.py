"""Auth router: JWT-аутентификация с ролями."""
import os
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext

from ..models import AuthRequest, AuthResponse, UserResponse
from ..services.db import get_conn

router = APIRouter()

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "genbi-dev-secret-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer(auto_error=False)


def _get_user(username: str) -> dict | None:
    with get_conn() as conn:
        conn.row_factory = None
        cur = conn.execute("SELECT id, username, password_hash, role, display_name FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        if not row:
            return None
        return {"id": row[0], "username": row[1], "password_hash": row[2], "role": row[3], "display_name": row[4]}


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
    if not username:
        return None
    return _get_user(username)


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


def get_user_id(user: dict | None) -> int:
    """Return user id, or default admin id if no user."""
    if user and "id" in user:
        return user["id"]
    with get_conn() as conn:
        row = conn.execute("SELECT id FROM users WHERE username = 'admin'").fetchone()
        return row[0] if row else 1


@router.post("/login", response_model=AuthResponse)
def login(request: AuthRequest):
    user = _get_user(request.username)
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
    user = _get_user(username)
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
