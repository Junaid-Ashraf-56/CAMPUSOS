from sqlalchemy import delete, distinct, select
from sqlalchemy.orm import Session

from app.database.models.operations import WorkloadForecast, WorkloadHistory


class OperationsRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_departments(self) -> list[str]:
        stmt = select(WorkloadHistory.department).distinct().order_by(WorkloadHistory.department.asc())
        return list(self.db.scalars(stmt).all())

    def get_history_by_department(self, department: str) -> list[WorkloadHistory]:
        stmt = (
            select(WorkloadHistory)
            .where(WorkloadHistory.department == department)
            .order_by(WorkloadHistory.date.asc())
        )
        return list(self.db.scalars(stmt).all())

    def bulk_add_history(self, records: list[WorkloadHistory]) -> None:
        self.db.add_all(records)
        self.db.flush()

    def replace_forecasts(
        self, department: str, forecasts: list[WorkloadForecast]
    ) -> list[WorkloadForecast]:
        self.db.execute(
            delete(WorkloadForecast).where(WorkloadForecast.department == department)
        )
        self.db.add_all(forecasts)
        self.db.flush()
        return forecasts
