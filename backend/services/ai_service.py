import json
import re

import httpx

from config import get_settings


def generate_sentence_with_ai(
    *,
    scene_name: str,
    scene_prompt: str,
    word_book_name: str,
    target_words: list[str],
    retrieved_words: list[dict] | None = None,
) -> dict | None:
    settings = get_settings()
    if not settings.ai_api_key:
        print("AI sentence generation skipped: AI_API_KEY is missing.")
        return None

    prompt = build_prompt(
        scene_text=scene_prompt or scene_name,
        word_book_name=word_book_name,
        retrieved_words=retrieved_words or build_retrieved_words_from_targets(target_words),
    )

    try:
        response = httpx.post(
            f"{settings.ai_base_url.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.ai_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.ai_model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a precise English teaching assistant. Return valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.7,
                "response_format": {"type": "json_object"},
            },
            timeout=settings.ai_timeout_seconds,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        payload = parse_json_payload(content)
        sentence = payload.get("sentence")
        if isinstance(sentence, str) and sentence.strip():
            used_words = payload.get("used_words")
            translation = payload.get("translation")
            return {
                "sentence": sentence.strip(),
                "translation": translation.strip() if isinstance(translation, str) else "",
                "used_words": used_words if isinstance(used_words, list) else [],
            }
        print("AI sentence generation failed: response JSON has no sentence.")
    except httpx.HTTPStatusError as exc:
        print(f"AI sentence generation failed: HTTP {exc.response.status_code} {exc.response.text}")
    except httpx.TimeoutException:
        print(f"AI sentence generation failed: request timed out after {settings.ai_timeout_seconds}s.")
    except Exception as exc:
        print(f"AI sentence generation failed: {exc.__class__.__name__}: {exc}")

    return None


def build_prompt(*, scene_text: str, word_book_name: str, retrieved_words: list[dict]) -> str:
    return f"""你是一个英语教学助手。

请根据用户输入的场景和检索到的词库单词，生成一句英文句子，并给出对应的中文翻译。

用户输入场景：
{scene_text}

词库等级：
{word_book_name}

检索到的词库单词：
{format_retrieved_words(retrieved_words)}

要求：
1. 只生成一句英文句子。
2. 句子必须符合用户输入的场景。
3. 句子难度要符合词库等级。
4. 句子中自然使用 1 到 3 个检索到的单词。
5. 不要为了使用单词而让句子变得生硬。
6. 句子长度控制在 8 到 18 个单词之间。
7. 中文翻译要准确、自然，不要添加解释。
8. 只返回 JSON。
9. 如果检索到的单词不适合该场景，可以少用，但至少使用 1 个。

返回格式：
{{
  "sentence": "英文句子",
  "translation": "对应的中文翻译",
  "used_words": ["使用到的词"]
}}"""


def format_retrieved_words(retrieved_words: list[dict]) -> str:
    if not retrieved_words:
        return "无"

    lines = []
    for item in retrieved_words:
        lines.append(
            f"- {item.get('word', '')}: {item.get('meaning') or ''} "
            f"(difficulty: {item.get('difficulty', '')}, example: {item.get('example') or ''})"
        )
    return "\n".join(lines)


def build_retrieved_words_from_targets(target_words: list[str]) -> list[dict]:
    return [{"word": word} for word in target_words]


def parse_json_payload(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))
