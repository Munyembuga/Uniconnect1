from functools import lru_cache
import logging

import google.generativeai as genai
from openai import OpenAI

from app.core.config import get_settings


SYSTEM_PROMPT = (
    "You are a student support assistant. Use ONLY the provided context to answer. "
    "If the answer is not in context, say you cannot find it. "
    "Cite source names from context when possible."
)

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.provider = self.settings.ai_provider.lower().strip()

        self.openai_client: OpenAI | None = None
        if self.settings.openai_api_key:
            self.openai_client = OpenAI(api_key=self.settings.openai_api_key)

        if self.settings.gemini_api_key:
            genai.configure(api_key=self.settings.gemini_api_key)

    def generate_answer(self, question: str, context: str) -> str:
        if self.provider == "gemini":
            answer = self._gemini_answer(question, context)
            if answer:
                return answer
            return self._openai_answer(question, context)

        answer = self._openai_answer(question, context)
        if answer:
            return answer
        return self._gemini_answer(question, context)

    def _openai_answer(self, question: str, context: str) -> str:
        if not self.openai_client:
            return ""

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                temperature=self.settings.llm_temperature,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Context:\n{context}\n\nQuestion:\n{question}",
                    },
                ],
            )
            return (response.choices[0].message.content or "").strip()
        except Exception as exc:
            logger.warning("OpenAI answer generation failed, falling back to Gemini: %s", exc)
            return ""

    def _gemini_answer(self, question: str, context: str) -> str:
        if not self.settings.gemini_api_key:
            return ""

        prompt = f"{SYSTEM_PROMPT}\n\nContext:\n{context}\n\nQuestion:\n{question}"
        for model_name in ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.0-flash"]:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                text = (response.text or "").strip()
                if text:
                    return text
            except Exception as exc:
                logger.warning("Gemini answer generation failed for %s: %s", model_name, exc)
                continue

        return ""


@lru_cache
def get_llm_service() -> LLMService:
    return LLMService()
