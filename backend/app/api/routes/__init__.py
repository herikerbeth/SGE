from app.api.routes.alunos import router as alunos_router
from app.api.routes.cursos import router as cursos_router
from app.api.routes.matriculas import router as matriculas_router

__all__ = [
    "alunos_router",
    "cursos_router",
    "matriculas_router",
]
