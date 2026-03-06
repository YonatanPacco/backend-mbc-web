import bcrypt
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session, select

from database import get_session
from models import Usuario, UsuarioCreate, UsuarioUpdate, UsuarioResponse

router = APIRouter()


def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


@router.get("/usuarios", response_model=list[UsuarioResponse])
def listar_usuarios(session: Session = Depends(get_session)):
    return session.exec(select(Usuario)).all()


@router.post("/usuarios", response_model=UsuarioResponse, status_code=201)
def crear_usuario(data: UsuarioCreate, session: Session = Depends(get_session)):
    # Verificar que username y email no existan
    existente = session.exec(
        select(Usuario).where(
            (Usuario.username == data.username) | (Usuario.email == data.email)
        )
    ).first()
    if existente:
        raise HTTPException(status_code=400, detail="Username o email ya existe")

    usuario = Usuario(
        username=data.username,
        email=data.email,
        password=_hash_password(data.password),
        nombre=data.nombre,
        rol=data.rol,
    )
    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    return usuario


@router.patch("/usuarios/{usuario_id}", response_model=UsuarioResponse)
def actualizar_usuario(
    usuario_id: int,
    data: UsuarioUpdate,
    session: Session = Depends(get_session),
):
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(usuario, field, value)

    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    return usuario


@router.patch("/usuarios/{usuario_id}/password")
def cambiar_password(
    usuario_id: int,
    body: dict,
    session: Session = Depends(get_session),
):
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    nueva = body.get("password", "")
    if len(nueva) < 6:
        raise HTTPException(status_code=400, detail="La contraseña debe tener al menos 6 caracteres")

    usuario.password = _hash_password(nueva)
    session.add(usuario)
    session.commit()
    return {"ok": True}


@router.delete("/usuarios/{usuario_id}")
def eliminar_usuario(usuario_id: int, session: Session = Depends(get_session)):
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    session.delete(usuario)
    session.commit()
    return {"ok": True}
