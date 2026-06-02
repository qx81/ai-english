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
) -> dict | None:
    settings = get_settings()
    if not settings.ai_api_key:
        print("AI sentence generation skipped: AI_API_KEY is missing.")
        return None

    prompt = build_prompt(
        scene_name=scene_name,
        scene_prompt=scene_prompt,
        word_book_name=word_book_name,
        target_words=target_words,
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
        translation = payload.get("translation")
        if isinstance(sentence, str) and sentence.strip():
            return {
                "sentence": sentence.strip(),
                "translation": translation.strip() if isinstance(translation, str) else "",
            }
        print("AI sentence generation failed: response JSON has no sentence.")
    except httpx.HTTPStatusError as exc:
        print(f"AI sentence generation failed: HTTP {exc.response.status_code} {exc.response.text}")
    except httpx.TimeoutException:
        print(f"AI sentence generation failed: request timed out after {settings.ai_timeout_seconds}s.")
    except Exception as exc:
        print(f"AI sentence generation failed: {exc.__class__.__name__}: {exc}")

    return None


def build_prompt(
    *,
    scene_name: str,
    scene_prompt: str,
    word_book_name: str,
    target_words: list[str],
) -> str:
    return f"""你是一个精准的英语教学助手。
请根据以下要求生成一句英文句子，并给出对应的自然中文翻译。

场景：{scene_name}
场景说明：{scene_prompt}
词库等级：{word_book_name}
目标单词：{", ".join(target_words) if target_words else "无"}

要求：
1. 只生成一句英文句子。
2. 句子必须符合该场景。
3. 句子难度要符合词库等级。
4. 句子要自然，不要生硬堆砌单词。
5. 句子中至少包含 1 到 3 个目标单词。
6. 英文句子长度控制在 8 到 18 个单词之间。
7. 中文翻译要准确、自然，不要添加解释。
8. 只返回 JSON。

返回格式：
{{
  "sentence": "英文句子",
  "translation": "对应的中文翻译",
  "used_words": ["使用到的目标词"]
}}"""


def parse_json_payload(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))
