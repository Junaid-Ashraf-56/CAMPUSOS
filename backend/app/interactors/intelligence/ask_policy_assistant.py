from sqlalchemy.orm import Session

from app.database.repositories.knowledge import KnowledgeRepository
from app.schemas.intelligence.request import AskPolicyRequest
from app.schemas.intelligence.response import AskPolicyResponse, PolicyCitationResponse
from app.services.llm import LLMService


class AskPolicyAssistantInteractor:
    def __init__(self, db: Session):
        self.repo = KnowledgeRepository(db)
        self.llm = LLMService()

    def execute(self, payload: AskPolicyRequest) -> AskPolicyResponse:
        query_embedding = self.llm.embed_text(payload.question)
        matches = self.repo.search_similar_chunks(
            query_embedding=query_embedding, top_k=payload.top_k
        )

        citations: list[PolicyCitationResponse] = []
        chunk_dicts = []
        for chunk, distance in matches:
            relevance = round(max(0.0, min(1.0, 1.0 - distance)), 3)
            citations.append(
                PolicyCitationResponse(
                    chunk_id=chunk.id,
                    doc_title=chunk.doc_title,
                    section=chunk.section,
                    content=chunk.content,
                    relevance_score=relevance,
                )
            )
            chunk_dicts.append(
                {
                    "doc_title": chunk.doc_title,
                    "section": chunk.section,
                    "content": chunk.content,
                }
            )

        answer, model_source = self.llm.answer_policy_question(
            question=payload.question, retrieved_chunks=chunk_dicts
        )

        return AskPolicyResponse(
            question=payload.question,
            answer=answer,
            model_source=model_source,
            citations=citations,
        )
