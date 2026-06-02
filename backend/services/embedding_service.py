import httpx
import asyncio

from config import get_settings


class EmbeddingConfigError(RuntimeError):
    pass


class EmbeddingRequestError(RuntimeError):
    pass


async def get_embedding(text: str) -> list[float]:
    settings = get_settings()
    if not settings.embedding_api_key:
        raise EmbeddingConfigError("缺少 EMBEDDING_API_KEY 配置")
    if not settings.embedding_base_url:
        raise EmbeddingConfigError("缺少 EMBEDDING_BASE_URL 配置")
    if not settings.embedding_model:
        raise EmbeddingConfigError("缺少 EMBEDDING_MODEL 配置")

    last_error: Exception | None = None
    for attempt in range(1, 4):
        try:
            async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
                response = await client.post(
                    f"{settings.embedding_base_url.rstrip('/')}/embeddings",
                    headers={
                        "Authorization": f"Bearer {settings.embedding_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": settings.embedding_model,
                        "input": text,
                    },
                )
            response.raise_for_status()
            payload = response.json()
            embedding = payload["data"][0]["embedding"]
            if not isinstance(embedding, list) or not embedding:
                raise EmbeddingRequestError("Embedding API returned an empty embedding.")
            return [float(value) for value in embedding]
        except EmbeddingConfigError:
            raise
        except httpx.HTTPStatusError as exc:
            raise EmbeddingRequestError(
                f"Embedding API request failed with HTTP {exc.response.status_code}."
            ) from exc
        except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as exc:
            last_error = exc
            if attempt < 3:
                await asyncio.sleep(attempt * 2)
                continue
        except Exception as exc:
            raise EmbeddingRequestError(f"Embedding API request failed: {exc.__class__.__name__}.") from exc

    raise EmbeddingRequestError(
        f"Embedding API request failed after retries: {last_error.__class__.__name__}."
    ) from last_error
