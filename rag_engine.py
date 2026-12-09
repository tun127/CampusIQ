import os
import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.messages import AIMessage, HumanMessage

from config import DASHSCOPE_API_KEY, LLM_MODEL, LLM_BASE_URL, LLM_TEMPERATURE, RETRIEVER_K, MEMORY_WINDOW_K

load_dotenv()


def get_llm(streaming=False):
    return ChatOpenAI(
        model=LLM_MODEL,
        openai_api_key=DASHSCOPE_API_KEY or os.getenv("DASHSCOPE_API_KEY"),
        openai_api_base=LLM_BASE_URL,
        temperature=LLM_TEMPERATURE,
        streaming=streaming,
    )


def create_memory():
    return {
        "messages": [],
        "k": MEMORY_WINDOW_K,
    }


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


CONDENSE_QUESTION_TEMPLATE = """根据以下对话历史和后续问题，将后续问题改写为独立的完整问题。

对话历史:
{chat_history}

后续问题: {question}

独立完整问题:"""

RAG_TEMPLATE = """你是一位校园助手，专门回答关于校园规章制度的问题。请严格基于以下提供的上下文信息回答问题。

如果上下文中没有相关信息，请直接回复："抱歉，知识库中暂无相关信息，建议联系辅导员。"

回答要求：
1. 严格基于提供的上下文，不得编造信息
2. 回答要准确、简洁、有条理
3. 在回答末尾标注信息来源文件名

上下文信息:
{context}

问题: {question}

回答:"""


def _get_chat_history_str(memory):
    messages = memory.get("messages", [])
    last_k = messages[-6:] if len(messages) > 6 else messages
    history_lines = []
    for msg in last_k:
        if isinstance(msg, HumanMessage):
            history_lines.append(f"用户: {msg.content}")
        elif isinstance(msg, AIMessage):
            history_lines.append(f"助手: {msg.content}")
        else:
            role = msg.get("role", "")
            content = msg.get("content", "")
            if role == "user":
                history_lines.append(f"用户: {content}")
            elif role == "assistant":
                history_lines.append(f"助手: {content}")
    return "\n".join(history_lines)


def build_rag_chain(retriever, memory=None):
    llm = get_llm()

    def _condense_question(inputs):
        question = inputs["question"]
        chat_history = inputs.get("chat_history_str", "")
        if not chat_history:
            return question

        condense_prompt = ChatPromptTemplate.from_template(CONDENSE_QUESTION_TEMPLATE)
        condense_chain = condense_prompt | llm | StrOutputParser()
        try:
            standalone = condense_chain.invoke({
                "question": question,
                "chat_history": chat_history,
            })
            return standalone
        except Exception:
            return question

    def _retrieve_and_format(inputs):
        standalone_question = inputs["standalone_question"]
        docs = retriever.invoke(standalone_question)
        inputs["context"] = format_docs(docs)
        inputs["source_documents"] = docs
        return inputs

    rag_prompt = ChatPromptTemplate.from_template(RAG_TEMPLATE)
    rag_chain = rag_prompt | llm | StrOutputParser()

    def _full_chain(inputs):
        chat_history_str = _get_chat_history_str(memory) if memory else ""
        inputs["chat_history_str"] = chat_history_str

        standalone = _condense_question(inputs)
        inputs["standalone_question"] = standalone

        inputs = _retrieve_and_format(inputs)

        answer = rag_chain.invoke({
            "context": inputs["context"],
            "question": inputs["question"],
        })

        return {
            "answer": answer,
            "source_documents": inputs["source_documents"],
        }

    return RunnableLambda(_full_chain)


def ask_question(question: str, session_id: str) -> dict:
    from kb_manager import get_retriever

    if "memories" not in st.session_state:
        st.session_state.memories = {}

    if session_id not in st.session_state.memories:
        st.session_state.memories[session_id] = create_memory()

    memory = st.session_state.memories[session_id]
    retriever = get_retriever(k=RETRIEVER_K)

    try:
        rag_chain = build_rag_chain(retriever, memory)
        result = rag_chain.invoke({"question": question})

        answer = result.get("answer", "")
        source_documents = result.get("source_documents", [])

        sources = []
        seen_sources = set()
        for doc in source_documents:
            src = doc.metadata.get("source", "未知来源")
            if src not in seen_sources:
                seen_sources.add(src)
                sources.append(src)

        if sources and "知识库中暂无相关信息" not in answer:
            answer += f"\n\n📄 来源：{', '.join(sources)}"

        memory["messages"].append(HumanMessage(content=question))
        memory["messages"].append(AIMessage(content=answer))
        if len(memory["messages"]) > memory["k"] * 2 + 2:
            memory["messages"] = memory["messages"][-(memory["k"] * 2):]

        return {
            "answer": answer,
            "source_documents": source_documents,
            "sources": sources,
        }
    except Exception as e:
        return {
            "answer": f"抱歉，回答问题时出现错误：{str(e)}",
            "source_documents": [],
            "sources": [],
        }


def quick_query(query: str, k: int = RETRIEVER_K) -> dict:
    from kb_manager import check_kb_empty, get_retriever

    if check_kb_empty():
        return {
            "answer": "知识库中暂无文档，无法查询规章制度。请联系管理员上传规章制度文档。",
            "sources": [],
        }

    try:
        retriever = get_retriever(k=k)
        docs = retriever.invoke(query)

        if not docs:
            return {
                "answer": "抱歉，知识库中未找到相关的规章制度内容。",
                "sources": [],
            }

        context = format_docs(docs)
        llm = get_llm()
        prompt = ChatPromptTemplate.from_template(RAG_TEMPLATE)
        chain = prompt | llm | StrOutputParser()
        answer = chain.invoke({"context": context, "question": query})

        sources = []
        seen = set()
        for doc in docs:
            src = doc.metadata.get("source", "未知来源")
            if src not in seen:
                seen.add(src)
                sources.append(src)

        if sources and "知识库中暂无相关信息" not in answer:
            answer += f"\n\n来源：{', '.join(sources)}"

        return {
            "answer": answer,
            "sources": sources,
        }
    except Exception as e:
        return {
            "answer": f"查询规章制度时出错：{str(e)}",
            "sources": [],
        }


def retrieve_knowledge(query: str, k: int = RETRIEVER_K) -> dict:
    """
    只做知识库检索，不生成回答。返回相关文档片段和来源。
    """
    from kb_manager import check_kb_empty, get_retriever

    if check_kb_empty():
        return {"context": "", "sources": [], "docs": []}

    try:
        retriever = get_retriever(k=k)
        docs = retriever.invoke(query)

        if not docs:
            return {"context": "", "sources": [], "docs": []}

        context = format_docs(docs)
        sources = []
        seen = set()
        for doc in docs:
            src = doc.metadata.get("source", "未知来源")
            if src not in seen:
                seen.add(src)
                sources.append(src)

        return {"context": context, "sources": sources, "docs": docs}
    except Exception:
        return {"context": "", "sources": [], "docs": []}


def stream_rag_query(question: str, session_id: str = None):
    """
    流式RAG查询，yield事件：
      - {"type": "token", "content": str}   文本片段
      - {"type": "end", "answer": str, "sources": list} 结束
    """
    from kb_manager import get_retriever, check_kb_empty

    try:
        if check_kb_empty():
            answer = "知识库中暂无文档，无法查询规章制度。请联系管理员上传规章制度文档。"
            yield {"type": "token", "content": answer}
            yield {"type": "end", "answer": answer, "sources": []}
            return

        retriever = get_retriever(k=RETRIEVER_K)
        docs = retriever.invoke(question)

        if not docs:
            answer = "抱歉，知识库中未找到相关的规章制度内容。"
            yield {"type": "token", "content": answer}
            yield {"type": "end", "answer": answer, "sources": []}
            return

        context = format_docs(docs)
        llm = get_llm(streaming=True)
        prompt = ChatPromptTemplate.from_template(RAG_TEMPLATE)
        chain = prompt | llm | StrOutputParser()

        sources = []
        seen = set()
        for doc in docs:
            src = doc.metadata.get("source", "未知来源")
            if src not in seen:
                seen.add(src)
                sources.append(src)

        full_answer = ""
        for chunk in chain.stream({"context": context, "question": question}):
            if chunk:
                full_answer += chunk
                yield {"type": "token", "content": chunk}

        if sources and "知识库中暂无相关信息" not in full_answer:
            source_text = f"\n\n📄 来源：{', '.join(sources)}"
            full_answer += source_text
            yield {"type": "token", "content": source_text}

        if session_id:
            if "memories" not in st.session_state:
                st.session_state.memories = {}
            if session_id not in st.session_state.memories:
                st.session_state.memories[session_id] = create_memory()
            memory = st.session_state.memories[session_id]
            memory["messages"].append(HumanMessage(content=question))
            memory["messages"].append(AIMessage(content=full_answer))
            if len(memory["messages"]) > memory["k"] * 2 + 2:
                memory["messages"] = memory["messages"][-(memory["k"] * 2):]

        yield {"type": "end", "answer": full_answer, "sources": sources}

    except Exception as e:
        error_msg = f"抱歉，回答问题时出现错误：{str(e)}"
        yield {"type": "token", "content": error_msg}
        yield {"type": "end", "answer": error_msg, "sources": []}
