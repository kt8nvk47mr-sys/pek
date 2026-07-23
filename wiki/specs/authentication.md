---
title: "Аутентификация: JWT + роли"
type: spec
created: 2026-07-20
updated: 2026-07-20
sources:
  - backend/main.py
  - backend/models.py
tags: [authentication, jwt, security, roles, authorization]
---

# Аутентификация: JWT + роли

## Проблема

Сейчас нет авторизации:
- Любой может обращаться ко всем API
- Нет ролей (admin/viewer)
- Нет audit trail

## Решение

JWT-авторизация с ролями.

## Архитектура

```
Client → Login → JWT Token → Protected Endpoints
                ↓
         Role-based access
                ↓
         Audit logging
```

## Роли

| Роль | Описание | Эндпоинты |
|------|----------|-----------|
| `admin` | Полный доступ | Все |
| `analyst` | Аналитика, просмотр | GET все, POST chat/pricing |
| `viewer` | Только просмотр | GET все |

## Backend

### JWT Setup

```python
from jose import JWTError, jwt
from datetime import datetime, timedelta

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
```

### Protected Endpoints

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.get("/api/protected")
async def protected_route(user = Depends(get_current_user)):
    return {"user": user}
```

### Role Decorator

```python
def require_role(role: str):
    async def role_checker(user = Depends(get_current_user)):
        if user.get("role") != role:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return role_checker

@app.get("/api/admin")
async def admin_route(user = Depends(require_role("admin"))):
    return {"admin": True}
```

## Frontend

### Auth Context

```typescript
interface AuthContext {
  token: string | null;
  user: { role: string } | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

function AuthProvider({ children }) {
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
  
  const login = async (username: string, password: string) => {
    const response = await fetch('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    const { access_token } = await response.json();
    localStorage.setItem('token', access_token);
    setToken(access_token);
  };
  
  return (
    <AuthContext.Provider value={{ token, user: parseJWT(token), login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}
```

### Protected Route

```typescript
function ProtectedRoute({ children, requiredRole }) {
  const { user } = useAuth();
  
  if (!user) return <Navigate to="/login" />;
  if (requiredRole && user.role !== requiredRole) return <Navigate to="/" />;
  
  return children;
}
```

## API Endpoints

| Метод | Путь | Описание | Роль |
|-------|------|----------|------|
| POST | `/api/auth/login` | Вход | Public |
| POST | `/api/auth/refresh` | Обновление токена | Authenticated |
| GET | `/api/auth/me` | Текущий пользователь | Authenticated |
| GET | `/api/admin/users` | Список пользователей | Admin |

## Миграция

1. Добавить таблицу `users` в SQLite
2. Создать `/api/auth/login` endpoint
3. Добавить JWT middleware
4. Защитить эндпоинты по ролям
5. Добавить login страницу во фронтенде
6. Настроить AuthContext

## Безопасность

- Password hashing: bcrypt
- Token expiry: 30 минут
- Refresh token: 7 дней
- CORS: только trusted origins
- Rate limiting: 5 login attempts per minute

## Связанные страницы

- [[code/backend-overview]]
- [[code/frontend-overview]]
