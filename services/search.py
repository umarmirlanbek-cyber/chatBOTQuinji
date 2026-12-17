from ddgs import DDGS


def web_search(queries: list[str], per_query: int = 6) -> str:
    """Ищет в интернете (DuckDuckGo) и возвращает текст со сниппетами."""
    ddgs = DDGS()
    seen: set[str] = set()
    lines: list[str] = []

    for query in queries:
        try:
            results = ddgs.text(query, max_results=per_query)
        except Exception:
            continue  # поиск не сработал, пробуем следующий запрос

        for r in results:
            url = r.get("href", "")
            if url in seen:
                continue
            seen.add(url)
            title = r.get("title", "")
            body = r.get("body", "")[:300]
            lines.append(f"- {title}: {body}")

    return "\n".join(lines) if lines else "Поиск ничего не вернул."