from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.embedding_service import get_embedding_service
from app.ai.llm_service import get_llm_service
from app.ai.vector_service import get_vector_service
from app.core.config import get_settings
from app.models.chat import ChatMessage, UnresolvedQuestion
from app.models.faq import FAQMemory
from app.models.user import User
from app.services.nlp_service import NLPService
from app.utils.text import sanitize_text

logger = logging.getLogger(__name__)


@dataclass
class RAGResult:
    answer: str
    confidence: float
    source: str | None
    unresolved: bool = False


class RAGService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.embedding_service = get_embedding_service()
        self.vector_service = get_vector_service()
        self.llm_service = get_llm_service()
        self.nlp_service = NLPService()

    async def ask(self, db: AsyncSession, user: User, question: str) -> RAGResult:
        question = sanitize_text(question)
        _question_class = self.nlp_service.classify_question(question)

        duplicate = await self._find_duplicate_question(db, user.id, question)
        if duplicate:
            return RAGResult(
                answer=duplicate.answer,
                confidence=duplicate.confidence,
                source=duplicate.source,
                unresolved=False,
            )

        query_embedding = self.embedding_service.embed_query(question)
        results = self.vector_service.search(query_embedding=query_embedding, top_k=5)

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        logger.info(f"Question: '{question}' | Found {len(documents)} document chunks | Distances: {distances}")

        if not documents:
            logger.warning(f"No documents found for question: '{question}'")
            return await self._handle_unresolved(db, user.id, question)

        confidence = self._calculate_confidence(distances)
        if confidence < self.settings.confidence_threshold:
            logger.warning(f"Low confidence ({confidence}) for question: '{question}'")
            return await self._handle_unresolved(db, user.id, question)

        context_blocks = []
        sources = []
        for text, metadata in zip(documents, metadatas):
            source = metadata.get("source", "unknown") if metadata else "unknown"
            context_blocks.append(f"[Source: {source}] {text}")
            sources.append(source)

        logger.info(f"Using {len(context_blocks)} context blocks with confidence {confidence}")
        answer = self.llm_service.generate_answer(question, "\n\n".join(context_blocks))
        source = ", ".join(sorted(set(sources))) if sources else None

        message = ChatMessage(
            user_id=user.id,
            question=question,
            answer=answer,
            confidence=confidence,
            source=source,
        )
        db.add(message)
        await db.commit()

        return RAGResult(answer=answer, confidence=confidence, source=source)

    async def save_admin_response(self, db: AsyncSession, question: str, answer: str) -> None:
        faq = FAQMemory(question=question, answer=answer, source="admin")
        db.add(faq)
        await db.flush()

        text = f"Q: {question}\nA: {answer}"
        vector = self.embedding_service.embed_texts([text])[0]
        self.vector_service.add_chunks(
            chunk_ids=[f"faq_{faq.id}_{uuid4().hex}"],
            texts=[text],
            embeddings=[vector],
            metadatas=[{"source": "faq_memory", "document_id": str(faq.id)}],
        )

        await db.commit()

    async def _handle_unresolved(self, db: AsyncSession, user_id: int, question: str) -> RAGResult:
        unresolved = UnresolvedQuestion(user_id=user_id, question=question)
        db.add(unresolved)

        fallback = "I couldn't find this information. Admin will review your question."
        chat_log = ChatMessage(
            user_id=user_id,
            question=question,
            answer=fallback,
            confidence=0.0,
            source=None,
        )
        db.add(chat_log)
        await db.commit()

        return RAGResult(answer=fallback, confidence=0.0, source=None, unresolved=True)

    async def _find_duplicate_question(
        self, db: AsyncSession, user_id: int, question: str
    ) -> ChatMessage | None:
        query_vector = self.embedding_service.embed_query(question)

        stmt = (
            select(ChatMessage)
            .where(ChatMessage.user_id == user_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(20)
        )
        result = await db.execute(stmt)
        recent_messages = list(result.scalars().all())

        exact = next(
            (msg for msg in recent_messages if msg.question.lower() == question.lower()),
            None,
        )
        if exact:
            return exact

        best_match: ChatMessage | None = None
        best_score = 0.0
        for message in recent_messages:
            candidate_vec = self.embedding_service.embed_query(message.question)
            score = self.nlp_service.cosine_similarity(query_vector, candidate_vec)
            if score > best_score:
                best_score = score
                best_match = message

        if best_match and best_score >= 0.93:
            return best_match
        return None

    @staticmethod
    def _calculate_confidence(distances: list[float]) -> float:
        if not distances:
            return 0.0
        avg_distance = sum(distances) / len(distances)
        score = max(0.0, 1.0 - float(avg_distance))
        return round(score, 4)


def get_rag_service() -> RAGService:
    return RAGService()
