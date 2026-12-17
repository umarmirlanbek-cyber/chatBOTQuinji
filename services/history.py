from collections import defaultdict

import config

# {id_пользователя: [{"role": "user", "content": "..."}, ...]}
_history: dict[int, list[dict]] = defaultdict(list)


def get(user_id: int) -> list[dict]:
    return _history[user_id]


def add(user_id: int, role: str, content: str) -> None:
    _history[user_id].append({"role": role, "content": content})
    # оставляем только последние MAX_HISTORY сообщений
    _history[user_id] = _history[user_id][-config.MAX_HISTORY:]


def clear(user_id: int) -> None:
    _history[user_id].clear()