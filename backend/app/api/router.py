from fastapi import APIRouter

from app.api.routes.alunos import router as alunos_router
from app.api.routes.cursos import router as cursos_router
from app.api.routes.matriculas import router as matriculas_router

api_router = APIRouter()
api_router.include_router(alunos_router)
api_router.include_router(cursos_router)
api_router.include_router(matriculas_router)
