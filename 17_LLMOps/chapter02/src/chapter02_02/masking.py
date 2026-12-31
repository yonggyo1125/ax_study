import re
from dataclasses import dataclass, field

# 매칭 우선순위가 중요합니다: 길이가 길고 구체적인 패턴(주민번호, 카드번호)을 먼저 적용합니다.
PII_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    (
        "rrn",
        "[RRN]",
        re.compile(r"(?<!\d)\d{6}-[1-4]\d{6}(?!\d)"),
    ),
    (
        "card",
        "[CARD]",
        re.compile(r"(?<!\d)(?:\d{4}[-\s]?){3}\d{4}(?!\d)"),
    ),
    (
        "phone",
        "[PHONE]",
        re.compile(r"(?<!\d)01[016789][-\s]?\d{3,4}[-\s]?\d{4}(?!\d)"),
    ),
    (
        "email",
        "[EMAIL]",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    ),
]


@dataclass
class MaskingResult:
    """PII 마스킹 결과와 탐지 통계(원문은 저장하지 않음)."""

    masked_text: str
    detected_counts: dict[str, int] = field(default_factory=dict)

    @property
    def total_masked(self) -> int:
        return sum(self.detected_counts.values())

    @property
    def has_pii(self) -> bool:
        return self.total_masked > 0


def mask_pii(text: str) -> MaskingResult:
    """
    입력 텍스트에서 PII를 탐지해 표준 토큰([RRN], [CARD], [PHONE], [EMAIL])으로 치환합니다.
    원문 PII는 결과 객체에 보관하지 않는 비가역 마스킹 정책을 따릅니다.
    """
    masked = text
    detected_counts: dict[str, int] = {}

    for pii_type, token, pattern in PII_PATTERNS:
        matches = pattern.findall(masked)
        if matches:
            detected_counts[pii_type] = len(matches)
            masked = pattern.sub(token, masked)

    return MaskingResult(masked_text=masked, detected_counts=detected_counts)


def mask_text(text: str) -> str:
    """치환된 문자열만 빠르게 필요할 때 사용하는 편의 함수."""
    return mask_pii(text).masked_text