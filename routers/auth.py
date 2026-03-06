import os
import time
import bcrypt
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session, select
from jose import jwt

from database import get_session
from models import Usuario, LoginRequest

router = APIRouter()

JWT_ALGORITHM  = "HS256"
JWT_EXPIRE_H   = int(os.getenv("JWT_EXPIRE_HOURS", "8"))


def _jwt_secret() -> str:
    secret = os.getenv("JWT_SECRET", "")
    if not secret:
        raise RuntimeError("JWT_SECRET no configurado")
    return secret


def verificar_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


@router.post("/auth/login")
def login(req: LoginRequest, session: Session = Depends(get_session)):
    usuario = session.exec(
        select(Usuario).where(Usuario.username == req.username.strip())
    ).first()

    if not usuario or not usuario.activo:
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    if not verificar_password(req.password, usuario.password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    exp = int(time.time()) + JWT_EXPIRE_H * 3600
    token = jwt.encode(
        {"sub": usuario.username, "role": usuario.rol,
         "display": usuario.nombre, "exp": exp},
        _jwt_secret(),
        algorithm=JWT_ALGORITHM,
    )

    return {
        "token":   token,
        "user":    usuario.nombre,
        "role":    usuario.rol,
        "expires": exp,
    }
