from langchain_openai import ChatOpenAI

from config import get_settings


def get_chat_model(*, temperature: float = 0.7) -> ChatOpenAI | None:
    settings = get_settings()
    if not settings.ai_api_key:
        return None

    return ChatOpenAI(
        model=settings.ai_model,
        api_key=settings.ai_api_key,
        base_url=settings.ai_base_url,
        temperature=temperature,
        timeout=settings.ai_timeout_seconds,
    )
