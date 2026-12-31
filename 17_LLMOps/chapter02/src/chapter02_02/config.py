import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from langfuse import Langfuse, get_client

DEFAULT_MODEL = "openai:gpt-6-luna"
DEFAULT_REASONING_EFFORT = "low"


def load_env() -> None:
    """프로젝트 루트의 .env 파일을 강제 리로드합니다."""
    load_dotenv(override=True)


def get_llm(
    model: str = DEFAULT_MODEL,
    reasoning_effort: str = DEFAULT_REASONING_EFFORT,
) -> BaseChatModel:
    """
    표준 LLM 인스턴스를 반환합니다.
    gpt-6-luna 모델 기준에 따라 temperature 대신 reasoning_effort를 사용합니다.
    """
    load_env()
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

    return init_chat_model(
        model=model,
        reasoning_effort=reasoning_effort,
    )


def get_langfuse_client() -> Langfuse:
    """Langfuse 싱글톤 클라이언트를 반환합니다."""
    load_env()
    return get_client()