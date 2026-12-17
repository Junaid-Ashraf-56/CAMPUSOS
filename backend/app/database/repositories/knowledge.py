from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models.knowledge import PolicyChunk, PolicyDocument


class KnowledgeRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_documents(self) -> list[PolicyDocument]:
        return list(
            self.db.scalars(select(PolicyDocument).order_by(PolicyDocument.title.asc())).all()
        )

    def list_all_chunks(self) -> list[PolicyChunk]:
        return list(self.db.scalars(select(PolicyChunk)).all())

    def search_similar_chunks(
        self, query_embedding: list[float], top_k: int = 3
    ) -> list[tuple[PolicyChunk, float]]:
        distance_expr = PolicyChunk.embedding.cosine_distance(query_embedding)
        stmt = select(PolicyChunk, distance_expr.label("distance")).order_by(distance_expr).limit(
            top_k
        )
        rows = self.db.execute(stmt).all()
        return [(row[0], float(row[1])) for row in rows]

    def create_document(self, doc: PolicyDocument) -> PolicyDocument:
        self.db.add(doc)
        self.db.flush()
        return doc

    def create_chunk(self, chunk: PolicyChunk) -> PolicyChunk:
        self.db.add(chunk)
        self.db.flush()
        return chunk
