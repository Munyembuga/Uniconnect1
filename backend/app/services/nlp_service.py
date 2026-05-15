import math


class NLPService:
    def classify_question(self, question: str) -> str:
        text = question.lower()
        admin_keywords = ["fee", "admission", "deadline", "hostel", "office", "document"]
        if any(word in text for word in admin_keywords):
            return "administrative"
        return "academic"

    def cosine_similarity(self, v1: list[float], v2: list[float]) -> float:
        if not v1 or not v2 or len(v1) != len(v2):
            return 0.0
        dot = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
