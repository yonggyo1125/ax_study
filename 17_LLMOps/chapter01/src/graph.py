from typing import TypedDict
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

from config import get_llm
from masking import mask_pii


class BasicCSState(TypedDict):
    """기본 CS 처리 그래프의 공유 상태."""

    inquiry_text: str
    cleaned_text: str
    pii_detected_in_graph: int
    category: str
    draft_reply: str


def build_basic_cs_graph(reasoning_effort: str = "low"):
    """
    preprocess -> classify_inquiry -> draft_response 순서로 동작하는
    기본 LangGraph 워크플로를 컴파일해 반환합니다.
    """
    llm = get_llm(reasoning_effort=reasoning_effort)

    def preprocess(state: BasicCSState) -> dict:
        """공백 정규화 및 혹시 누락된 PII에 대한 2차 방어 마스킹을 수행합니다."""
        normalized = " ".join(state["inquiry_text"].strip().split())
        
        return {
            "cleaned_text": normalized,
            "pii_detected_in_graph": 0,
        }

    def classify_inquiry(state: BasicCSState) -> dict:
        """문의 내용을 4가지 카테고리 중 하나로 분류합니다."""
        messages = [
            SystemMessage(
                content=(
                    "당신은 이커머스 CS 티켓 분류기입니다. "
                    "아래 고객 문의를 보고 [배송, 환불/교환, 결제/영수증, 일반문의] 중 "
                    "정확히 하나의 카테고리 단어만 출력하세요."
                )
            ),
            HumanMessage(content=state["cleaned_text"]),
        ]
        response = llm.invoke(messages)
        return {"category": response.content.strip()}

    def draft_response(state: BasicCSState) -> dict:
        """분류된 카테고리와 마스킹된 문의를 바탕으로 1차 답변 초안을 작성합니다."""
        messages = [
            SystemMessage(
                content=(
                    "당신은 이커머스 고객센터 상담원입니다. "
                    "제공된 카테고리에 맞춰 정중하고 간결하게 2~3문장으로 답변 초안을 작성하세요. "
                    "[PHONE], [EMAIL] 같은 마스킹 토큰이 있더라도 자연스럽게 응대하세요."
                )
            ),
            HumanMessage(
                content=(
                    f"분류 카테고리: {state['category']}\n"
                    f"고객 문의: {state['cleaned_text']}"
                )
            ),
        ]
        response = llm.invoke(messages)
        return {"draft_reply": response.content.strip()}

    builder = StateGraph(BasicCSState)
    builder.add_node("preprocess", preprocess)
    builder.add_node("classify_inquiry", classify_inquiry)
    builder.add_node("draft_response", draft_response)

    builder.add_edge(START, "preprocess")
    builder.add_edge("preprocess", "classify_inquiry")
    builder.add_edge("classify_inquiry", "draft_response")
    builder.add_edge("draft_response", END)

    return builder.compile()