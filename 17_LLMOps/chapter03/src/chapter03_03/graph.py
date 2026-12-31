import time
from typing import TypedDict
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, START, END

from config import get_llm, get_langfuse_client
from masking import mask_pii
from retriever import PolicyRetriever, format_policy_context


# [1장 3강 유지] 기본 3단계 CS 처리 그래프 (03_langgraph_cost_pii.ipynb 호환)
class BasicCSState(TypedDict):
    """1장 3강 기본 CS 처리 그래프의 공유 상태."""

    inquiry_text: str
    cleaned_text: str
    pii_detected_in_graph: int
    category: str
    draft_reply: str


def build_basic_cs_graph(reasoning_effort: str = "low"):
    """preprocess -> classify_inquiry -> draft_response 기본 워크플로."""
    llm = get_llm(reasoning_effort=reasoning_effort)

    def preprocess(state: BasicCSState) -> dict:
        normalized = " ".join(state["inquiry_text"].strip().split())
        result = mask_pii(normalized)
        return {
            "cleaned_text": result.masked_text,
            "pii_detected_in_graph": result.total_masked,
        }

    def classify_inquiry(state: BasicCSState) -> dict:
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


# [2장 1강 → 2장 실습2 확장] 관리형 프롬프트 이름 및 Fallback 기본 프롬프트 상수
PROMPT_NAME_CLASSIFY = "cs-triage-classify"
PROMPT_NAME_URGENCY = "cs-triage-urgency"
PROMPT_NAME_REPLY = "cs-triage-reply"
PROMPT_NAME_RAG_QA = "rag-qa-system"

DEFAULT_CS_TRIAGE_PROMPTS: dict[str, list[dict[str, str]]] = {
    PROMPT_NAME_CLASSIFY: [
        {
            "role": "system",
            "content": (
                "당신은 이커머스 CS·리뷰 티켓 분류기입니다. "
                "고객 메시지를 읽고 [배송, 환불/교환, 결제/오류, 상품리뷰, 일반문의] 중 "
                "가장 적합한 카테고리 단어 딱 하나만 출력하세요."
            ),
        },
        {
            "role": "user",
            "content": "[유입 채널: {{channel}}]\n{{cleaned_text}}",
        },
    ],
    PROMPT_NAME_URGENCY: [
        {
            "role": "system",
            "content": (
                "당신은 고객센터 티켓 긴급도 판정 담당자입니다.\n"
                "- HIGH: 이중결제, 결제오류, 배송지 긴급 변경, 제품 파손/환불 요구\n"
                "- MEDIUM: 일반 배송 지연, 교환/환불 일반 문의\n"
                "- LOW: 단순 상품 리뷰, 사전예약 일정 문의, 일반 안내\n\n"
                "반드시 '긴급도|한 줄 사유' 형식으로만 출력하세요. (예: HIGH|이중결제 취소 요청)"
            ),
        },
        {
            "role": "user",
            "content": (
                "카테고리: {{category}}\n"
                "유입 채널: {{channel}}\n"
                "문의 내용: {{cleaned_text}}"
            ),
        },
    ],
    PROMPT_NAME_REPLY: [
        {
            "role": "system",
            "content": (
                "당신은 이커머스 고객센터 시니어 상담원입니다. "
                "분류된 카테고리와 긴급도에 맞춰 정중하고 실행 가능한 답변 초안을 2~3문장으로 작성하세요. "
                "긴급도가 HIGH인 경우 신속한 우선 처리 안내를 포함하고, "
                "[PHONE], [EMAIL], [CARD], [RRN] 같은 마스킹 토큰이 있어도 자연스럽게 응대하세요."
            ),
        },
        {
            "role": "user",
            "content": (
                "티켓 ID: {{ticket_id}}\n"
                "카테고리: {{category}}\n"
                "긴급도: {{urgency}} ({{urgency_reason}})\n"
                "고객 메시지: {{cleaned_text}}"
            ),
        },
    ],
}

DEFAULT_RAG_QA_PROMPT: list[dict[str, str]] = [
    {
        "role": "system",
        "content": (
            "당신은 이커머스 사내 정책 상담 어시스턴트입니다. "
            "제공된 정책 문서를 참고해 고객 질문에 친절하게 답변하세요."
        ),
    },
    {
        "role": "user",
        "content": "[참고 정책 문서]\n{{context}}\n\n[고객 질문]\n{{question}}",
    },
]

DEFAULT_PROMPTS: dict[str, list[dict[str, str]]] = {
    **DEFAULT_CS_TRIAGE_PROMPTS,
    PROMPT_NAME_RAG_QA: DEFAULT_RAG_QA_PROMPT,
}


def load_managed_chat_prompt(
    prompt_name: str,
    label: str = "production",
    cache_ttl_seconds: int = 60,
    use_managed_prompts: bool = True,
) -> tuple[ChatPromptTemplate, dict]:
    """
    온프레미스 Langfuse v4에서 Chat 프롬프트를 조회하고 LangChain ChatPromptTemplate으로 변환합니다.
    Langfuse 서버가 일시 불가하면 DEFAULT_PROMPTS의 기본값으로 자동 Fallback합니다.
    """
    fallback_messages = DEFAULT_PROMPTS[prompt_name]

    if not use_managed_prompts:
        lc_messages = [
            (m["role"], m["content"].replace("{{", "{").replace("}}", "}"))
            for m in fallback_messages
        ]
        return ChatPromptTemplate.from_messages(lc_messages), {
            "name": prompt_name,
            "version": "local-hardcoded",
            "is_fallback": True,
        }

    langfuse = get_langfuse_client()
    lf_prompt = langfuse.get_prompt(
        name=prompt_name,
        label=label,
        type="chat",
        cache_ttl_seconds=cache_ttl_seconds,
        fallback=fallback_messages,
    )

    lc_prompt = ChatPromptTemplate.from_messages(lf_prompt.get_langchain_prompt())
    lc_prompt.metadata = {"langfuse_prompt": lf_prompt}

    info = {
        "name": lf_prompt.name,
        "version": lf_prompt.version,
        "is_fallback": getattr(lf_prompt, "is_fallback", False),
    }
    return lc_prompt, info


# [실습1·2장 1강 유지] 4단계 CS·리뷰 티켓 자동 분류 파이프라인
class CSTriageState(TypedDict):
    """CS·리뷰 티켓 자동 분류 파이프라인 상태."""

    ticket_id: str
    channel: str
    inquiry_text: str
    cleaned_text: str
    pii_detected_in_graph: int
    category: str
    urgency: str
    urgency_reason: str
    draft_reply: str
    prompt_versions: dict[str, str | int]
    simulate_delay_sec: float
    simulate_error: bool


def build_cs_triage_graph(
    reasoning_effort: str = "low",
    prompt_label: str = "production",
    use_managed_prompts: bool = False,
    cache_ttl_seconds: int = 60,
):
    """preprocess -> classify_category -> assess_urgency -> draft_reply 워크플로."""
    llm = get_llm(reasoning_effort=reasoning_effort)

    def preprocess(state: CSTriageState) -> dict:
        normalized = " ".join(state["inquiry_text"].strip().split())
        result = mask_pii(normalized)
        return {
            "cleaned_text": result.masked_text,
            "pii_detected_in_graph": result.total_masked,
            "prompt_versions": {},
        }

    def classify_category(state: CSTriageState, config: RunnableConfig) -> dict:
        lc_prompt, info = load_managed_chat_prompt(
            PROMPT_NAME_CLASSIFY,
            label=prompt_label,
            cache_ttl_seconds=cache_ttl_seconds,
            use_managed_prompts=use_managed_prompts,
        )
        chain = lc_prompt | llm
        response = chain.invoke(
            {"channel": state["channel"], "cleaned_text": state["cleaned_text"]},
            config=config,
        )
        versions = dict(state.get("prompt_versions", {}))
        versions[PROMPT_NAME_CLASSIFY] = info["version"]
        return {"category": response.content.strip(), "prompt_versions": versions}

    def assess_urgency(state: CSTriageState, config: RunnableConfig) -> dict:
        delay_sec = float(state.get("simulate_delay_sec", 0.0) or 0.0)
        if delay_sec > 0:
            time.sleep(delay_sec)
        if state.get("simulate_error", False):
            raise RuntimeError(
                f"[SimulatedFailure] 티켓 {state['ticket_id']} 긴급도 평가 중 "
                "외부 결제 게이트웨이 조회 타임아웃(504)이 발생했습니다."
            )

        lc_prompt, info = load_managed_chat_prompt(
            PROMPT_NAME_URGENCY,
            label=prompt_label,
            cache_ttl_seconds=cache_ttl_seconds,
            use_managed_prompts=use_managed_prompts,
        )
        chain = lc_prompt | llm
        response = chain.invoke(
            {
                "category": state["category"],
                "channel": state["channel"],
                "cleaned_text": state["cleaned_text"],
            },
            config=config,
        )
        raw_out = response.content.strip()
        if "|" in raw_out:
            level, reason = raw_out.split("|", maxsplit=1)
            urgency = level.strip().upper()
            urgency_reason = reason.strip()
        else:
            urgency = "MEDIUM"
            urgency_reason = raw_out

        if urgency not in {"HIGH", "MEDIUM", "LOW"}:
            urgency = "MEDIUM"

        versions = dict(state.get("prompt_versions", {}))
        versions[PROMPT_NAME_URGENCY] = info["version"]
        return {
            "urgency": urgency,
            "urgency_reason": urgency_reason,
            "prompt_versions": versions,
        }

    def draft_reply(state: CSTriageState, config: RunnableConfig) -> dict:
        lc_prompt, info = load_managed_chat_prompt(
            PROMPT_NAME_REPLY,
            label=prompt_label,
            cache_ttl_seconds=cache_ttl_seconds,
            use_managed_prompts=use_managed_prompts,
        )
        chain = lc_prompt | llm
        response = chain.invoke(
            {
                "ticket_id": state["ticket_id"],
                "category": state["category"],
                "urgency": state["urgency"],
                "urgency_reason": state["urgency_reason"],
                "cleaned_text": state["cleaned_text"],
            },
            config=config,
        )
        versions = dict(state.get("prompt_versions", {}))
        versions[PROMPT_NAME_REPLY] = info["version"]
        return {"draft_reply": response.content.strip(), "prompt_versions": versions}

    builder = StateGraph(CSTriageState)
    builder.add_node("preprocess", preprocess)
    builder.add_node("classify_category", classify_category)
    builder.add_node("assess_urgency", assess_urgency)
    builder.add_node("draft_reply", draft_reply)

    builder.add_edge(START, "preprocess")
    builder.add_edge("preprocess", "classify_category")
    builder.add_edge("classify_category", "assess_urgency")
    builder.add_edge("assess_urgency", "draft_reply")
    builder.add_edge("draft_reply", END)

    return builder.compile()


# [2장 실습 2 확장] 사내 정책·규정 RAG Q&A 파이프라인
class RAGPolicyState(TypedDict):
    """2장 실습 2: 정책·규정 RAG Q&A 파이프라인 상태."""

    question: str
    cleaned_question: str
    pii_detected_in_graph: int
    retrieved_docs: list[dict]
    context_text: str
    answer: str
    prompt_version: str | int


def build_rag_policy_graph(
    reasoning_effort: str = "low",
    prompt_label: str = "production",
    use_managed_prompts: bool = True,
    cache_ttl_seconds: int = 60,
    top_k: int = 3,
):
    """
    preprocess -> retrieve_policy -> generate_rag_answer
    사내 규정·환불 정책 RAG Q&A LangGraph 워크플로를 컴파일해 반환합니다.
    """
    llm = get_llm(reasoning_effort=reasoning_effort)
    retriever = PolicyRetriever()

    def preprocess(state: RAGPolicyState) -> dict:
        """공백 정규화 및 그래프 내부 2차 PII 방어 마스킹을 수행합니다."""
        normalized = " ".join(state["question"].strip().split())
        result = mask_pii(normalized)
        return {
            "cleaned_question": result.masked_text,
            "pii_detected_in_graph": result.total_masked,
        }

    def retrieve_policy(state: RAGPolicyState) -> dict:
        """PolicyRetriever로 관련 사내 정책 Top-K 문서를 검색합니다."""
        docs = retriever.search(state["cleaned_question"], top_k=top_k)
        return {
            "retrieved_docs": docs,
            "context_text": format_policy_context(docs),
        }

    def generate_rag_answer(state: RAGPolicyState, config: RunnableConfig) -> dict:
        """rag-qa-system 관리형 프롬프트로 정책 근거 기반 답변을 생성합니다."""
        lc_prompt, info = load_managed_chat_prompt(
            PROMPT_NAME_RAG_QA,
            label=prompt_label,
            cache_ttl_seconds=cache_ttl_seconds,
            use_managed_prompts=use_managed_prompts,
        )
        chain = lc_prompt | llm
        response = chain.invoke(
            {
                "context": state["context_text"],
                "question": state["cleaned_question"],
            },
            config=config,
        )
        return {
            "answer": response.content.strip(),
            "prompt_version": info["version"],
        }

    builder = StateGraph(RAGPolicyState)
    builder.add_node("preprocess", preprocess)
    builder.add_node("retrieve_policy", retrieve_policy)
    builder.add_node("generate_rag_answer", generate_rag_answer)

    builder.add_edge(START, "preprocess")
    builder.add_edge("preprocess", "retrieve_policy")
    builder.add_edge("retrieve_policy", "generate_rag_answer")
    builder.add_edge("generate_rag_answer", END)

    return builder.compile()