from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_ollama import ChatOllama

import config
from services import search

# модель для поисковых запросов: коротко и без фантазий
query_llm = ChatOllama(
    model=config.OLLAMA_MODEL,
    base_url=config.OLLAMA_HOST,
    keep_alive=config.KEEP_ALIVE,
    temperature=0.2,
    num_predict=80,
)

# модель для итогового списка: отвечает строго в формате JSON
rank_llm = ChatOllama(
    model=config.OLLAMA_MODEL,
    base_url=config.OLLAMA_HOST,
    keep_alive=config.KEEP_ALIVE,
    format="json",
    temperature=0.2,
    num_predict=700,
    num_ctx=8192,
)

query_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Пользователь забыл название фильма и описал его сюжет. "
     "Придумай 2 коротких поисковых запроса НА АНГЛИЙСКОМ (5-10 слов), "
     "чтобы найти этот фильм в интернете. Первый запрос начни со слов «movie where». "
     "Выведи только запросы, по одному в строке, без нумерации и пояснений."),
    ("human", "{description}"),
])

rank_prompt = ChatPromptTemplate.from_messages([
    ("system",
     """Ты эксперт по кино. Пользователь забыл название фильма (или мультфильма, сериала) и описал сюжет как помнит.
Ниже результаты поиска в интернете. Они могут быть неточными или не по теме.

Определи, какие фильмы вероятнее всего подходят под описание.
Правила:
- Выбери от 3 до 5 вариантов, от самого вероятного к менее вероятному.
- Названия давай так, как фильм известен в России. Если не уверен, дай оригинальное название.
- probability: число от 1 до 100, шанс что это тот самый фильм. Сумма всех не больше 100.
- Если описание расплывчатое, ставь низкие числа и не изображай уверенность.
- Не выдумывай несуществующие фильмы. Лучше меньше вариантов, чем выдуманные.
- reason: одна короткая фраза по-русски, чем фильм совпадает с описанием.
- Ответ только в JSON такого вида:
{{"candidates": [{{"title": "Название", "year": 2001, "probability": 55, "reason": "Совпадает ..."}}]}}"""),
    ("human", "Описание пользователя:\n{description}\n\nРезультаты поиска:\n{snippets}"),
])


def parse_queries(raw: str) -> list[str]:
    queries = []
    for line in raw.splitlines():
        line = line.strip().lstrip("-•*0123456789.) ").strip().strip('"«»')
        if line:
            queries.append(line)
    return queries[:2]


def search_step(data: dict) -> str:
    # если модель не придумала запросы, ищем по самому описанию
    queries = data["queries"] or [data["description"][:200]]
    return search.web_search(queries)


# цепочка: описание -> поисковые запросы -> поиск в интернете -> список с вероятностями
chain = (
    RunnablePassthrough.assign(
        queries=query_prompt | query_llm | StrOutputParser() | RunnableLambda(parse_queries)
    )
    | RunnablePassthrough.assign(snippets=RunnableLambda(search_step))
    | RunnablePassthrough.assign(result=rank_prompt | rank_llm | JsonOutputParser())
)


def clean_candidates(result) -> list[dict]:
    """Приводит ответ модели к аккуратному списку (модель может ошибиться в формате)."""
    items = result.get("candidates", []) if isinstance(result, dict) else result
    if not isinstance(items, list):
        return []

    out = []
    for it in items:
        if not isinstance(it, dict) or not str(it.get("title", "")).strip():
            continue
        try:
            p = int(float(it.get("probability", 0)))
        except (TypeError, ValueError):
            p = 0
        out.append({
            "title": str(it["title"]).strip(),
            "year": it.get("year") or "",
            "probability": max(0, min(100, p)),
            "reason": str(it.get("reason", "")).strip(),
        })

    out.sort(key=lambda x: x["probability"], reverse=True)
    out = out[:5]

    total = sum(x["probability"] for x in out)
    if total > 100:  # модель дала сумму больше 100%, масштабируем
        for x in out:
            x["probability"] = round(x["probability"] * 100 / total)
    return out


async def find_movies(description: str) -> list[dict]:
    data = await chain.ainvoke({"description": description})
    return clean_candidates(data["result"])