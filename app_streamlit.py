import os
import streamlit as st
import sqlite3
import datetime

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace


from config import HUGGINGFACEHUB_API_TOKEN

# RAG and LLM Configuration
CHROMA_PATH = "vector_store"

# Customized Prompt Template for Hugging Face model
PROMPT_TEMPLATE = """
You are an AI teaching assistant, specialized in guiding a student through their AI engineering training focused on agents, multi-agent systems, and automation.
Your knowledge base consists of a study trail, and you should help the student navigate through it.
Answer the user's question using only the context provided below.
If the answer is not in the context, say you cannot answer with the available information.
Keep the answer didactic and concise.

Context:
{context}

Question:
{question}

Answer:
"""

def _get_hf_token():
    token = (os.getenv("HUGGINGFACEHUB_API_TOKEN") or "").strip()
    try:
        from config import HUGGINGFACEHUB_API_TOKEN as TOKEN_FROM_CONFIG
        token = (TOKEN_FROM_CONFIG or token).strip()
    except Exception:
        pass
    if not token or not token.startswith("hf_"):
        raise ValueError("Hugging Face API token is not set or invalid. Please set the HUGGINGFACEHUB_API_TOKEN environment variable.")     
    return token

def _normalize_repo_id(repo_id: str) -> str:
    rid = (repo_id or "").strip()
    if "/" not in rid:
        mapping = {
            "Mistral-7B-Instruct-v0.2": "mistralai/Mistral-7B-Instruct-v0.2",
            "Llama-3.1-8B-Instruct": "meta-llama/Llama-3.1-8B-Instruct",
            "gemma-2-9b-it": "google/gemma-2-9b-it",
        }
        rid = mapping.get(rid, f"mistralai/{rid}")
    return rid

def build_llm():
    token = _get_hf_token()
    repo_id = _normalize_repo_id(os.getenv("HF_REPO_ID", "mistralai/Mistral-7B-Instruct-v0.2"))

    task_env = os.getenv("HF_TASK")
    if task_env:
        task = task_env.strip()
    else:
        task = "conversational" if "Mistral-7B-Instruct-v0.2" in repo_id else "text-generation"

    common = dict(
        repo_id=repo_id,
        huggingfacehub_api_token=token,
        max_new_tokens=int(os.getenv("HF_MAX_NEW_TOKENS", 256)),
        temperature=float(os.getenv("HF_TEMPERATURE", 0.2)),
        repetition_penalty=float(os.getenv("HF_REPETITION_PENALTY", 1.05)),
    )

    if task == "conversational":
        ep = HuggingFaceEndpoint(task="conversational", **common)
        return ChatHuggingFace(llm=ep)
    else:
        return HuggingFaceEndpoint(task="text-generation", **common)


def get_qa_chain():
    embedding_function = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    # LLM via Hugging Face Endpoint
    llm = build_llm()

    # Load the vector store
    vector_store = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embedding_function
    )

    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    prompt = PromptTemplate(
        template=PROMPT_TEMPLATE,
        input_variables=["context", "question"]
    )

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": prompt}
    )
    return chain


def log_interaction(user_query, agent_response, sources, db_path='logs/conversations.db'):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interaction_timestamp TEXT,
                interaction_user_query TEXT,
                interaction_agent_response TEXT,
                interaction_source TEXT
            )
        """)
        cursor.execute(
            """
            INSERT INTO interactions (
                interaction_timestamp, interaction_user_query, interaction_agent_response, interaction_source
            ) VALUES (?, ?, ?, ?)
            """,
            (datetime.datetime.now().isoformat(), user_query, agent_response, sources)
        )
        conn.commit()
    except Exception as e:
        print(f"Error logging interaction: {e}")
    finally:
        if 'conn' in locals():
            conn.close()


st.title("PathFinder AI")
st.markdown("An AI teaching assistant to guide students in their training as AI engineers focused on agents, multi-agent systems, and automation.")

# Initialize the history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show the history of messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Catch the user input
if prompt := st.chat_input("Type your question here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.spinner("Thinking..."):
        try:
            qa_chain = get_qa_chain()
            result = qa_chain.invoke({"query": prompt})

            agent_response = result.get("result", "")
            source_docs = result.get("source_documents", []) or []

            # Safely extract unique sources
            sources = []
            for doc in source_docs:
                meta = getattr(doc, "metadata", {}) or {}
                src = meta.get("source") or meta.get("file_path") or meta.get("path")
                if src and src not in sources:
                    sources.append(src)

            # Log (as string; can change to JSON if preferred)
            log_interaction(prompt, agent_response, "; ".join(sources))

        except Exception as e:
            agent_response = f"Sorry, an error occurred while processing your question:\n\n```\n{e}\n```"
            sources = []

    with st.chat_message("assistant"):
        st.markdown(agent_response)

        if sources:
            st.markdown("**Sources:**")
            for s in sources:
                st.markdown(f"- {s}")

    st.session_state.messages.append({"role": "assistant", "content": agent_response})
