import random
import re

from services.ai_service import generate_sentence_with_ai


SIMPLE_WORDS = {
    "i",
    "you",
    "he",
    "she",
    "it",
    "we",
    "they",
    "am",
    "is",
    "are",
    "was",
    "were",
    "a",
    "an",
    "the",
    "to",
    "of",
    "in",
    "on",
    "at",
    "for",
    "with",
    "and",
    "or",
    "but",
    "can",
    "do",
    "does",
    "did",
    "this",
    "that",
    "these",
    "those",
    "like",
    "need",
}

LOCAL_SENTENCES = {
    "酒店": [
        "I would like to reserve a room for tonight.",
        "We need convenient accommodation before the conference starts.",
    ],
    "餐厅": [
        "Could you recommend a local specialty?",
        "I would like to order something suitable for dinner.",
    ],
    "机场": [
        "We need to check in before the flight departs.",
        "The passenger should arrive early for the international flight.",
    ],
    "面试": [
        "I believe my experience makes me suitable for this position.",
        "This position requires strong communication and analysis skills.",
    ],
}

LOCAL_TRANSLATIONS = {
    "I would like to reserve a room for tonight.": "我想预订一个今晚入住的房间。",
    "We need convenient accommodation before the conference starts.": "会议开始前，我们需要方便的住宿。",
    "Could you recommend a local specialty?": "你能推荐一道当地特色菜吗？",
    "I would like to order something suitable for dinner.": "我想点一些适合晚餐吃的东西。",
    "We need to check in before the flight departs.": "我们需要在航班起飞前办理登机手续。",
    "The passenger should arrive early for the international flight.": "这位乘客应该为国际航班提前到达。",
    "I believe my experience makes me suitable for this position.": "我相信我的经验让我适合这个职位。",
    "This position requires strong communication and analysis skills.": "这个职位需要很强的沟通和分析能力。",
}


def pick_local_sentence(scene_name: str) -> tuple[str, str, str, list[str]]:
    sentences = LOCAL_SENTENCES.get(scene_name, LOCAL_SENTENCES["酒店"])
    sentence = random.choice(sentences)
    return sentence, LOCAL_TRANSLATIONS.get(sentence, ""), "local", []


def build_sentence(
    *,
    scene_name: str,
    scene_prompt: str,
    word_book_name: str,
    target_words: list[str],
    retrieved_words: list[dict] | None = None,
) -> tuple[str, str, str, list[str]]:
    ai_result = generate_sentence_with_ai(
        scene_name=scene_name,
        scene_prompt=scene_prompt,
        word_book_name=word_book_name,
        target_words=target_words,
        retrieved_words=retrieved_words or [],
    )
    if ai_result:
        return (
            ai_result["sentence"],
            ai_result.get("translation", ""),
            "ai",
            normalize_used_words(ai_result.get("used_words")),
        )

    return pick_local_sentence(scene_name)


def normalize_used_words(used_words: object) -> list[str]:
    if not isinstance(used_words, list):
        return []
    return [str(word).strip() for word in used_words if str(word).strip()]


def tokenize_sentence(sentence: str) -> tuple[list[dict], dict[str, str]]:
    parts = re.findall(r"[A-Za-z']+|[.,!?;]", sentence)
    display_tokens: list[dict] = []
    blank_answers: dict[str, str] = {}
    blank_id = 1

    for part in parts:
        if re.fullmatch(r"[.,!?;]", part):
            display_tokens.append({"type": "text", "value": part})
            continue

        if part.lower() in SIMPLE_WORDS:
            display_tokens.append({"type": "text", "value": part})
            continue

        blank_key = str(blank_id)
        display_tokens.append({"type": "blank", "blank_id": blank_id})
        blank_answers[blank_key] = part
        blank_id += 1

    return display_tokens, blank_answers


def reconstruct_sentence(display_tokens: list[dict], user_answers: dict) -> str:
    parts: list[str] = []

    for token in display_tokens:
        token_type = token.get("type")
        if token_type == "text":
            value = token.get("value")
        elif token_type == "blank":
            value = user_answers.get(str(token.get("blank_id"))) or user_answers.get(token.get("blank_id"))
        else:
            value = None

        if value is not None and str(value).strip():
            parts.append(str(value).strip())

    sentence = " ".join(parts)
    return re.sub(r"\s+([.,!?;])", r"\1", sentence).strip()
