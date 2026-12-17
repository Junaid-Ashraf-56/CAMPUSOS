from app.database.repositories.academics import AcademicRepository
from app.database.repositories.knowledge import KnowledgeRepository
from app.database.repositories.operations import OperationsRepository
from app.database.repositories.resources import ResourceRepository
from app.database.repositories.users import UserRepository
from app.database.repositories.workflows import WorkflowRepository

__all__ = [
    "UserRepository",
    "WorkflowRepository",
    "AcademicRepository",
    "ResourceRepository",
    "OperationsRepository",
    "KnowledgeRepository",
]
