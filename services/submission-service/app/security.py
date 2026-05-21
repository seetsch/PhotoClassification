from dataclasses import dataclass

from jose import JWTError, jwt

from app.config import settings


@dataclass
class AuthContext:
    user_id: int
    email: str
    role: str


def decode_token(token: str) -> AuthContext | None:
    try:
        data = jwt.decode(
            token, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
        )
        return AuthContext(
            user_id=data["user_id"],
            email=data["sub"],
            role=data["role"],
        )
    except JWTError:
        return None
