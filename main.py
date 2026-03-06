"""
backend-web — Gestión de usuarios y autenticación para mbcpredictive.com
"""

from dotenv import load_dotenv
load_dotenv()

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import create_tables
from routers import auth, usuarios


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="MBC Web API",
    description="Gestión de usuarios y autenticación",
    version="1.0.0",
    lifespan=lifespan,
)

ALLOWED_ORIGINS = [
    "http://localhost:4321",
    "http://localhost:4322",
    "https://mbcpredictive.com",
    "https://www.mbcpredictive.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,     prefix="/api", tags=["Auth"])
app.include_router(usuarios.router, prefix="/api", tags=["Usuarios"])


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": "mbc-web-api"}
