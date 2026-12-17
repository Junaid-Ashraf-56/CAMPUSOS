from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models.users import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: str) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_first_by_role(self, role: str) -> User | None:
        return self.db.scalar(select(User).where(User.role == role).order_by(User.created_at.asc()))

    def list_all(self, role: str | None = None) -> list[User]:
        stmt = select(User).order_by(User.role.asc(), User.name.asc())
        if role:
            stmt = stmt.where(User.role == role)
        return list(self.db.scalars(stmt).all())

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user
