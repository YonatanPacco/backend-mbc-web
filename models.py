from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class Usuario(SQLModel, table=True):
    __tablename__ = "usuarios"

    id:         Optional[int] = Field(default=None, primary_key=True)
    username:   str           = Field(index=True, unique=True)
    email:      str           = Field(index=True, unique=True)
    password:   str           # hash bcrypt
    nombre:     str
    rol:        str           = Field(default="viewer")  # admin | viewer
    activo:     bool          = Field(default=True)
    created_at: datetime      = Field(default_factory=datetime.utcnow)


# --- Schemas de request/response ---

class UsuarioCreate(SQLModel):
    username: str
    email:    str
    password: str
    nombre:   str
    rol:      str = "viewer"


class UsuarioUpdate(SQLModel):
    email:   Optional[str]  = None
    nombre:  Optional[str]  = None
    rol:     Optional[str]  = None
    activo:  Optional[bool] = None


class UsuarioResponse(SQLModel):
    id:         int
    username:   str
    email:      str
    nombre:     str
    rol:        str
    activo:     bool
    created_at: datetime


class LoginRequest(SQLModel):
    username: str
    password: str
