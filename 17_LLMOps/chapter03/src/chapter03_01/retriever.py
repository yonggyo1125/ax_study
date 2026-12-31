import json
import re
import os 
from dataclasses import dataclass
from pathlib import Path
from langfuse import observe

@dataclass
class PolicyDocument:
    """검색된 단일 사내 정책 문서."""

    policy_id: str
    title: str
    category: str
    content: str
    score: float


def _tokenize_ko(text: str) -> set[str]:
    """
    한국어 조사 변화에 강건하도록 공백 단어 토큰과 2-gram 문자 조각을 함께 추출합니다.
    외부 형태소 분석기나 임베딩 서버 없이도 100% 결정론적으로 동작합니다.
    """
    cleaned = re.sub(r"[^0-9A-Za-z가-힣\s]", " ", text.lower())
    words = [w for w in cleaned.split() if len(w) >= 2]
    tokens: set[str] = set(words)
    for w in words:
        if len(w) >= 3:
            for i in range(len(w) - 1):
                tokens.add(w[i : i + 2])
    return tokens


class PolicyRetriever:
    """data/refund_policies.json 기반 사내 규정·환불 정책 로컬 검색기."""

    def __init__(self, policy_path: Path | str | None = None):
        if policy_path is None:
            policy_path = Path("data") / "refund_policies.json"
        self.policy_path = Path(policy_path)
        if not self.policy_path.exists():
            raise FileNotFoundError(
                f"정책 문서 파일을 찾을 수 없습니다: {self.policy_path}"
            )
        with self.policy_path.open("r", encoding="utf-8") as f:
            self._raw_docs: list[dict] = json.load(f)

    @observe(name="retrieve-policy-docs", as_type="retriever")
    def search(
        self,
        query: str,
        top_k: int = 3,
        min_score: float = 0.08,
    ) -> list[dict]:
        """
        질의와 연관도가 높은 사내 정책 문서 Top-K를 반환합니다.
        관련 점수가 min_score 미만인 문서는 제외해 무관한 문서 주입을 방지합니다.
        """
        query_tokens = _tokenize_ko(query)
        if not query_tokens:
            return []

        scored: list[PolicyDocument] = []
        for doc in self._raw_docs:
            searchable = f"{doc['title']} {doc['category']} {' '.join(doc.get('keywords', []))} {doc['content']}"
            doc_tokens = _tokenize_ko(searchable)

            overlap = query_tokens & doc_tokens
            base_score = len(overlap) / max(len(query_tokens), 1)

            # 명시적 키워드가 원문 질의에 그대로 포함되면 가산점 부여
            keyword_bonus = 0.0
            q_lower = query.lower()
            for kw in doc.get("keywords", []):
                if kw.lower() in q_lower:
                    keyword_bonus += 0.25

            total_score = round(min(base_score + keyword_bonus, 1.5), 4)
            if total_score >= min_score:
                scored.append(
                    PolicyDocument(
                        policy_id=doc["policy_id"],
                        title=doc["title"],
                        category=doc["category"],
                        content=doc["content"],
                        score=total_score,
                    )
                )

        scored.sort(key=lambda d: d.score, reverse=True)
        top_docs = scored[:top_k]

        return [
            {
                "policy_id": d.policy_id,
                "title": d.title,
                "category": d.category,
                "content": d.content,
                "score": d.score,
            }
            for d in top_docs
        ]


def format_policy_context(docs: list[dict]) -> str:
    """검색된 정책 문서 목록을 LLM 프롬프트 주입용 문자열로 포맷합니다."""
    if not docs:
        return "(검색된 관련 사내 정책 문서 없음)"
    lines = []
    for doc in docs:
        lines.append(f"- {doc['content']}")
    return "\n".join(lines)