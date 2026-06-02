import json
import re

import httpx

from config import get_settings


DEFAULT_AI_GRADING_RESULT = {
    "sentence_is_correct": False,
    "ai_score": 0,
    "ai_feedback": "AI 评分暂时不可用，本次仅使用填词准确率评分。",
    "corrected_sentence": "",
    "ai_available": False,
}


async def grade_sentence_by_ai(
    original_sentence: str,
    reconstructed_sentence: str,
    scene_name: str,
    word_book_name: str,
) -> dict:
    settings = get_settings()
    if not settings.ai_api_key:
        return build_default_result(original_sentence)

    prompt = build_grading_prompt(
        original_sentence=original_sentence,
        reconstructed_sentence=reconstructed_sentence,
        scene_name=scene_name,
        word_book_name=word_book_name,
    )

    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(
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
                            "content": "You are a careful English teacher. Return valid JSON only.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.2,
                    "response_format": {"type": "json_object"},
                },
            )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        payload = parse_json_payload(content)
        return normalize_ai_result(payload, original_sentence)
    except httpx.HTTPStatusError as exc:
        print(f"AI grading failed: HTTP {exc.response.status_code} {exc.response.text}")
    except httpx.TimeoutException:
        print(f"AI grading failed: request timed out after {settings.ai_timeout_seconds}s.")
    except Exception as exc:
        print(f"AI grading failed: {exc.__class__.__name__}: {exc}")

    return build_default_result(original_sentence)


def build_grading_prompt(
    *,
    original_sentence: str,
    reconstructed_sentence: str,
    scene_name: str,
    word_book_name: str,
) -> str:
    return f"""你是一个英语老师，请判断学生填写后的英文句子是否正确。

场景：{scene_name}
词库等级：{word_book_name}

标准句子：
{original_sentence}

学生填写后的句子：
{reconstructed_sentence}

请你判断学生句子是否：
1. 语法基本正确
2. 意思和标准句子基本一致
3. 表达自然
4. 适合当前场景

评分规则：
1. 如果句子语法正确，并且意思和标准句子基本一致，可以给 80 到 100 分。
2. 如果句子有小语法错误，但还能理解，可以给 60 到 79 分。
3. 如果句子语法问题较多，或者意思明显偏离，给 0 到 59 分。
4. 如果学生使用了同义词，只要意思正确，也可以判为正确。
5. 不要过度严格。
6. 反馈请使用中文。
7. 只返回 JSON，不要返回其他解释。

返回格式必须是：
{{
  "sentence_is_correct": true,
  "ai_score": 85,
  "ai_feedback": "你的句子整体正确，意思和标准句子基本一致，但表达可以更自然一些。",
  "corrected_sentence": "I would like to reserve a room for tonight."
}}"""


def normalize_ai_result(payload: dict, original_sentence: str) -> dict:
    ai_score = payload.get("ai_score", 0)
    try:
        ai_score = int(ai_score)
    except (TypeError, ValueError):
        ai_score = 0

    return {
        "sentence_is_correct": bool(payload.get("sentence_is_correct", False)),
        "ai_score": max(0, min(100, ai_score)),
        "ai_feedback": str(payload.get("ai_feedback") or "AI 已完成评分。"),
        "corrected_sentence": str(payload.get("corrected_sentence") or original_sentence),
        "ai_available": True,
    }


def build_default_result(original_sentence: str) -> dict:
    return {
        **DEFAULT_AI_GRADING_RESULT,
        "corrected_sentence": original_sentence,
    }


def parse_json_payload(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))
