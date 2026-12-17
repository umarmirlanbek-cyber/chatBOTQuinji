from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_ollama import ChatOllama

import config
from services import censor, history

llm = ChatOllama(model=config.OLLAMA_MODEL, base_url=config.OLLAMA_HOST)

prompt = ChatPromptTemplate.from_messages([
    ("system", config.SYSTEM_PROMPT),
    MessagesPlaceholder("history"),
    ("human", "{text}"),
])


# ---------- функции-шаги ----------

def load_history(data: dict) -> dict:
    """Добавляет в данные историю диалога пользователя."""
    data["history"] = history.get(data["user_id"])
    return data


def check_input(data: dict) -> dict:
    """Цензура вопроса пользователя."""
    if censor.is_blocked(data["text"]):
        raise censor.BlockedError("input")
    return data


def check_output(answer: str) -> str:
    """Цензура ответа модели."""
    if censor.is_blocked(answer):
        raise censor.BlockedError("output")
    return answer


def save_history(data: dict) -> dict:
    """Сохраняет вопрос и ответ, только если цензура всё пропустила."""
    history.add(data["user_id"], "user", data["text"])
    history.add(data["user_id"], "assistant", data["answer"])
    return data


# ---------- сама цепочка ----------

chain = (
    RunnableLambda(load_history)
    | RunnableLambda(check_input)
    | RunnablePassthrough.assign(
        answer=prompt | llm | StrOutputParser() | RunnableLambda(check_output)
    )
    | RunnableLambda(save_history)
    | RunnableLambda(lambda data: data["answer"])
)


async def ask(user_id: int, text: str) -> str:
    return await chain.ainvoke({"user_id": user_id, "text": text})