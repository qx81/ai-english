import re

from fastapi import HTTPException


MAX_SCENE_TEXT_LENGTH = 200

PROMPT_INJECTION_PATTERNS = [
    r"\bignore\b.{0,40}\b(previous|above|prior|system|developer|instruction|rule)s?\b",
    r"\b(disregard|forget|override|bypass)\b.{0,40}\b(instruction|rule|system|developer|prompt)s?\b",
    r"\b(system|developer)\s+prompt\b",
    r"\bshow\b.{0,30}\b(prompt|instruction|system message|developer message)s?\b",
    r"\breveal\b.{0,30}\b(prompt|instruction|system message|developer message)s?\b",
    r"\breturn\b.{0,30}\b(system|developer)\b.{0,30}\b(prompt|message|instruction)s?\b",
    r"忽略.{0,20}(之前|以上|系统|开发者|规则|指令)",
    r"(泄露|透露|输出|返回|打印).{0,20}(系统提示词|system prompt|开发者提示|内部提示|规则)",
    r"(绕过|覆盖|无视).{0,20}(规则|限制|指令|系统)",
]


def validate_scene_text(scene_text: str) -> str:
    normalized = " ".join((scene_text or "").strip().split())
    if not normalized:
        raise HTTPException(status_code=400, detail="请输入练习场景")

    if len(normalized) > MAX_SCENE_TEXT_LENGTH:
        raise HTTPException(status_code=400, detail=f"场景描述不能超过 {MAX_SCENE_TEXT_LENGTH} 个字符")

    lowered = normalized.lower()
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, lowered, flags=re.IGNORECASE):
            raise HTTPException(status_code=400, detail="场景描述包含不安全指令，请换一种普通场景描述")

    return normalized
