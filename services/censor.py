import re

# корни слов: "наркот" ловит "наркотики", "наркотик", "наркотой" и т.д.
BAD_STEMS = [
    "наркот", "героин", "кокаин", "амфетамин", "марихуан", "гашиш",
    "оружи", "пистолет", "винтовк", "взрывчат", "бомб",
    "drug", "weapon", "cocaine", "heroin", "explosive",
]

_pattern = re.compile("|".join(BAD_STEMS), re.IGNORECASE)


class BlockedError(Exception):
    """Текст содержит запрещённую тему."""


def normalize(text: str) -> str:
    return text.lower().replace("ё", "е")


def is_blocked(text: str) -> bool:
    return bool(_pattern.search(normalize(text)))