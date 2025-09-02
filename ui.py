# # ui.py
# import streamlit as st
# from app import ask_lexi

# # Set page config (title, icon, wide mode)
# st.set_page_config(page_title="Lexi AI Assistant", page_icon="🤖", layout="wide")

# # Inject custom CSS for a "techy" look
# st.markdown("""
#     <style>
#     body {
#         background-color: #0e1117;
#         color: #fafafa;
#     }
#     .user-msg {
#         background-color: #1f2937;
#         padding: 10px 15px;
#         border-radius: 12px;
#         margin: 5px;
#         text-align: right;
#         color: #fafafa;
#     }
#     .bot-msg {
#         background-color: #2563eb;
#         padding: 10px 15px;
#         border-radius: 12px;
#         margin: 5px;
#         text-align: left;
#         color: white;
#     }
#     </style>
# """, unsafe_allow_html=True)

# # Initialize session state for chat
# if "messages" not in st.session_state:
#     st.session_state.messages = [{"role": "assistant", "content": "👋 Hi, I’m Lexi. How can I help you today?"}]

# # Sidebar for extra controls
# st.sidebar.title("⚙️ Controls")
# uploaded_file = st.sidebar.file_uploader("Upload a document (PDF/TXT/MD)", type=["pdf", "txt", "md"])
# clear_btn = st.sidebar.button("🗑️ Clear Chat")

# if clear_btn:
#     st.session_state.messages = [{"role": "assistant", "content": "👋 Hi, I’m Lexi. How can I help you today?"}]

# # Display chat history
# for msg in st.session_state.messages:
#     if msg["role"] == "user":
#         st.markdown(f"<div class='user-msg'>💬 {msg['content']}</div>", unsafe_allow_html=True)
#     else:
#         st.markdown(f"<div class='bot-msg'>🤖 {msg['content']}</div>", unsafe_allow_html=True)

# # Chat input
# query = st.chat_input("Type your message...")

# if query:
#     # Add user message
#     st.session_state.messages.append({"role": "user", "content": query})
#     st.markdown(f"<div class='user-msg'>💬 {query}</div>", unsafe_allow_html=True)

#     # Call backend
#     response = ask_lexi(query)
#     st.session_state.messages.append({"role": "assistant", "content": response})
#     st.markdown(f"<div class='bot-msg'>🤖 {response}</div>", unsafe_allow_html=True)

# # If file uploaded, process it (basic version: preview + context)
# if uploaded_file is not None:
#     file_text = uploaded_file.read().decode("utf-8", errors="ignore")
#     st.sidebar.success("✅ File uploaded!")
#     st.sidebar.text_area("📄 File Preview", file_text[:500] + "...", height=200)

#     # Store file in session
#     st.session_state["file_context"] = file_text

#     # Extend ask_lexi to answer from doc (basic simulation)
#     if query and "file_context" in st.session_state:
#         context_query = f"Based on this document:\n{st.session_state['file_context'][:2000]}\n\nUser asked: {query}"
#         response = ask_lexi(context_query)

#         # Replace last response with doc-aware response
#         st.session_state.messages[-1] = {"role": "assistant", "content": response}
#         st.markdown(f"<div class='bot-msg'>🤖 {response}</div>", unsafe_allow_html=True)

# '''
# Parsing & Chat Flow

# When you upload a document in Streamlit (like a PDF or TXT), the code will use LangChain’s document loaders + text splitters to break it into chunks.

# Then it builds an embedding index (like FAISS or Chroma) in memory.

# When you ask a question, your query is matched against those chunks → relevant pieces of the doc are pulled → Llama model (via Groq API) answers using both your prompt and the doc’s context.
# '''
# import streamlit as st
# import requests
# import fitz  # PyMuPDF for PDFs
# import docx

# # =========================
# # Helper functions
# # =========================
# def extract_text_from_file(uploaded_file):
#     """Extract text from PDF, DOCX, or TXT file."""
#     if uploaded_file.type == "application/pdf":
#         doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
#         text = "\n".join([page.get_text() for page in doc])
#         return text
    
#     elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
#         doc = docx.Document(uploaded_file)
#         return "\n".join([para.text for para in doc.paragraphs])
    
#     elif uploaded_file.type == "text/plain":
#         return uploaded_file.read().decode("utf-8")
    
#     return None

# def query_backend(message, context=""):
#     """Send user message (and optional context from uploaded doc) to backend."""
#     url = "http://localhost:5000/chat"
#     payload = {"message": message, "context": context}
#     try:
#         response = requests.post(url, json=payload)
#         return response.json().get("response", "⚠️ Backend error")
#     except Exception as e:
#         return f"⚠️ Could not connect to backend: {e}"

# # =========================
# # Streamlit UI
# # =========================
# st.set_page_config(page_title="Lexi AI", page_icon="🤖", layout="wide")

# # Techy styling
# st.markdown("""
#     <style>
#         body {background-color: #0e1117; color: #fafafa;}
#         .stChatMessage {border-radius: 12px; padding: 12px; margin: 5px 0;}
#         .user {background-color: #1e293b;}
#         .bot {background-color: #4b5563;}
#     </style>
# """, unsafe_allow_html=True)

# # Chat history stored in session
# if "chat_history" not in st.session_state:
#     st.session_state.chat_history = [
#         {"role": "bot", "content": "👋 Hi, I’m Lexi! Your AI knowledge partner. How can I help you today?"}
#     ]
# if "doc_context" not in st.session_state:
#     st.session_state.doc_context = ""

# st.title("⚡ Lexi AI – NotebookLM-style Chatbot")

# # File uploader
# uploaded_file = st.file_uploader("📂 Upload PDF/DOCX/TXT", type=["pdf", "docx", "txt"])
# if uploaded_file:
#     extracted_text = extract_text_from_file(uploaded_file)
#     if extracted_text:
#         st.session_state.doc_context = extracted_text[:4000]  # limit context size
#         st.success("✅ Document uploaded and processed!")
#     else:
#         st.error("❌ Could not read file.")

# # Display chat history
# for chat in st.session_state.chat_history:
#     if chat["role"] == "user":
#         st.markdown(f"<div class='stChatMessage user'>🧑 {chat['content']}</div>", unsafe_allow_html=True)
#     else:
#         st.markdown(f"<div class='stChatMessage bot'>🤖 {chat['content']}</div>", unsafe_allow_html=True)

# # Chat input box
# user_input = st.chat_input("Type your message...")
# if user_input:
#     # Add user message
#     st.session_state.chat_history.append({"role": "user", "content": user_input})

#     # Query backend with doc context
#     bot_response = query_backend(user_input, context=st.session_state.doc_context)

#     # Add bot response
#     st.session_state.chat_history.append({"role": "bot", "content": bot_response})

#     # Refresh
#     st.rerun()


# ui.py
# import io
# import streamlit as st
# from app import ask_lexi, llm  # reuse your Groq LLM from app.py

# # LangChain bits for on-the-fly RAG
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_community.vectorstores import FAISS
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain.prompts import PromptTemplate
# from langchain_core.runnables import RunnablePassthrough
# from langchain_core.output_parsers import StrOutputParser

# # File parsing
# from pypdf import PdfReader

# # -------------------- UI CHROME --------------------
# st.set_page_config(page_title="Lexi AI Assistant", page_icon="🤖", layout="wide")
# st.markdown("""
# <style>
# body { background-color: #0e1117; color: #fafafa; }
# .user-msg { background-color: #1f2937; padding: 10px 15px; border-radius: 12px; margin: 5px; text-align: right; color: #fafafa; }
# .bot-msg  { background-color: #2563eb; padding: 10px 15px; border-radius: 12px; margin: 5px; text-align: left; color: white; }
# .sidebar .sidebar-content { background: #0b0f17; }
# </style>
# """, unsafe_allow_html=True)

# # -------------------- STATE --------------------
# if "messages" not in st.session_state:
#     st.session_state.messages = [{"role": "assistant", "content": "👋 Hi, I’m Lexi. How can I help you today?"}]
# if "retriever" not in st.session_state:
#     st.session_state.retriever = None
# if "doc_name" not in st.session_state:
#     st.session_state.doc_name = None

# # -------------------- SIDEBAR --------------------
# st.sidebar.title("⚙️ Controls")
# uploaded_file = st.sidebar.file_uploader("Upload a document (PDF/TXT/MD)", type=["pdf", "txt", "md"])
# clear_btn = st.sidebar.button("🗑️ Clear Chat")

# if clear_btn:
#     st.session_state.messages = [{"role": "assistant", "content": "👋 Hi, I’m Lexi. How can I help you today?"}]

# # -------------------- HELPERS --------------------
# def parse_file_to_text(upload) -> str:
#     """Return plain text from pdf/txt/md file-like object."""
#     if upload is None:
#         return ""
#     name = upload.name.lower()
#     data = upload.read()

#     if name.endswith(".pdf"):
#         # pypdf needs a file-like object
#         reader = PdfReader(io.BytesIO(data))
#         text = []
#         for page in reader.pages:
#             try:
#                 text.append(page.extract_text() or "")
#             except Exception:
#                 text.append("")
#         return "\n".join(text).strip()

#     # txt / md
#     return data.decode("utf-8", errors="ignore")

# def build_retriever_from_text(text: str, k: int = 3):
#     """Create an in-memory FAISS retriever from raw text."""
#     if not text or text.strip() == "":
#         return None

#     splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
#     chunks = splitter.split_text(text)

#     embed = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
#     vs = FAISS.from_texts(chunks, embed)
#     return vs.as_retriever(search_kwargs={"k": k})

# def make_rag_chain(retriever):
#     """Build an LCEL chain that uses the uploaded doc retriever + your Groq LLM."""
#     prompt_template = """You are Lexi, a highly intelligent AI assistant.
# Use ONLY the provided context to answer. If the answer cannot be found in the context, say you do not know.

# Context:
# {context}

# Question: {question}
# Answer:"""
#     prompt = PromptTemplate.from_template(prompt_template)
#     return (
#         {"context": retriever, "question": RunnablePassthrough()}
#         | prompt
#         | llm               # imported from app.py
#         | StrOutputParser()
#     )

# def history_to_text(n_last: int = 6) -> str:
#     """Lightweight memory: feed last N turns into the question."""
#     msgs = st.session_state.messages[-n_last:]
#     lines = []
#     for m in msgs:
#         role = "User" if m["role"] == "user" else "Assistant"
#         lines.append(f"{role}: {m['content']}")
#     return "\n".join(lines)

# # -------------------- BUILD/UPDATE RETRIEVER ON UPLOAD --------------------
# if uploaded_file is not None:
#     # Rewind the stream each rerun
#     uploaded_file.seek(0)
#     file_text = parse_file_to_text(uploaded_file)
#     if file_text:
#         st.sidebar.success("✅ File uploaded & parsed")
#         st.sidebar.markdown("**File Preview**")
#         st.sidebar.text_area("Preview", file_text[:1000] + ("..." if len(file_text) > 1000 else ""), height=200)
#         st.session_state.retriever = build_retriever_from_text(file_text, k=3)
#         st.session_state.doc_name = uploaded_file.name

# # -------------------- SHOW CHAT HISTORY --------------------
# for msg in st.session_state.messages:
#     if msg["role"] == "user":
#         st.markdown(f"<div class='user-msg'>💬 {msg['content']}</div>", unsafe_allow_html=True)
#     else:
#         st.markdown(f"<div class='bot-msg'>🤖 {msg['content']}</div>", unsafe_allow_html=True)

# # -------------------- CHAT INPUT --------------------
# query = st.chat_input("Type your message...")

# if query:
#     # Render user bubble + store
#     st.session_state.messages.append({"role": "user", "content": query})
#     st.markdown(f"<div class='user-msg'>💬 {query}</div>", unsafe_allow_html=True)

#     # Memory: include short history into the question
#     history = history_to_text(n_last=6)
#     enriched_question = f"{history}\n\nCurrent user question: {query}"

#     # If a doc retriever exists, use true RAG; else fall back to your ask_lexi()
#     if st.session_state.retriever:
#         chain = make_rag_chain(st.session_state.retriever)
#         answer = chain.invoke(enriched_question)
#         source_note = f"\n\n_(answered using **{st.session_state.doc_name}**)_" if st.session_state.doc_name else ""
#         answer += source_note
#     else:
#         answer = ask_lexi(enriched_question)

#     st.session_state.messages.append({"role": "assistant", "content": answer})
#     st.markdown(f"<div class='bot-msg'>🤖 {answer}</div>", unsafe_allow_html=True)





# ui.py
import io
import os
import streamlit as st
from app import ask_lexi, llm   # reuse your Groq LLM from app.py

# LangChain bits for RAG
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.prompts import PromptTemplate
from langchain_core.runnables import Runnable, RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# File parsing
from pypdf import PdfReader

DATA_DIR = "data"

# -------------------- UI CHROME --------------------
st.set_page_config(page_title="Lexi AI Assistant", page_icon="🤖", layout="wide")
st.markdown("""
<style>
body { background-color: #0e1117; color: #fafafa; }
.user-msg { background-color: #1f2937; padding: 10px 15px; border-radius: 12px; margin: 5px; text-align: right; color: #fafafa; }
.bot-msg  { background-color: #2563eb; padding: 10px 15px; border-radius: 12px; margin: 5px; text-align: left; color: white; }
.sidebar .sidebar-content { background: #0b0f17; }
</style>
""", unsafe_allow_html=True)

# -------------------- STATE --------------------
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "👋 Hi, I’m Lexi. How can I help you today?"}]
if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = {}   # {filename: retriever}
if "base_files" not in st.session_state:
    st.session_state.base_files = []
if "retrievers" not in st.session_state:
    st.session_state.retrievers = {}       # filename -> retriever Runnable or retriever object

# -------------------- HELPERS --------------------
def parse_file_to_text(upload) -> str:
    """Return plain text from pdf/txt/md file-like object."""
    if upload is None:
        return ""
    name = upload.name.lower()
    data = upload.read()
    if name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join([page.extract_text() or "" for page in reader.pages])
    return data.decode("utf-8", errors="ignore")

def build_retriever_from_text(text: str, k: int = 3):
    """Create an in-memory FAISS retriever from raw text."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = splitter.split_text(text)
    if not chunks:
        return None
    embed = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vs = FAISS.from_texts(chunks, embed)
    return vs.as_retriever(search_kwargs={"k": k})

def make_rag_chain(retriever_runnable):
    """Build an LCEL chain that uses the retriever Runnable + Groq LLM."""
    prompt_template = """You are Lexi, a highly intelligent AI assistant.
Use ONLY the provided context to answer. If the answer cannot be found in the context, say you do not know.

Context:
{context}

Question: {question}
Answer:"""
    prompt = PromptTemplate.from_template(prompt_template)
    return (
        {"context": retriever_runnable, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

def history_to_text(n_last: int = 6) -> str:
    msgs = st.session_state.messages[-n_last:]
    return "\n".join([("User" if m["role"] == "user" else "Assistant") + ": " + m["content"] for m in msgs])

# -------------------- Combined Retriever Runnable --------------------
class CombinedRetrieverRunnable(Runnable):
    """
    Runnable wrapper that queries multiple retrievers and returns a concatenated context string.
    The LCEL pipeline accepts Runnable instances as the 'context' step.
    """
    def __init__(self, retriever_list):
        super().__init__()
        self.retriever_list = retriever_list

    def invoke(self, input_data, config=None):
        # extract query string
        if isinstance(input_data, dict):
            # common keys
            q = input_data.get("input") or input_data.get("question") or input_data.get("text") or str(input_data)
        else:
            q = str(input_data)

        docs = []
        for r in self.retriever_list:
            try:
                # prefer get_relevant_documents
                if hasattr(r, "get_relevant_documents"):
                    docs.extend(r.get_relevant_documents(q))
                # fallback method names used by some implementations
                elif hasattr(r, "retrieve"):
                    docs.extend(r.retrieve(q))
                elif callable(r):
                    # if the retriever itself is a Runnable-like callable
                    res = r(q)
                    if isinstance(res, list):
                        docs.extend(res)
                    else:
                        docs.append(res)
            except Exception:
                # be tolerant: skip failing retrievers
                continue

        # Convert docs to plain text
        texts = []
        for d in docs:
            if isinstance(d, str):
                texts.append(d)
            else:
                # common attributes
                if hasattr(d, "page_content"):
                    texts.append(getattr(d, "page_content"))
                elif hasattr(d, "content"):
                    texts.append(getattr(d, "content"))
                elif hasattr(d, "text"):
                    texts.append(getattr(d, "text"))
                else:
                    # fallback to string conversion
                    texts.append(str(d))

        # Join - limit total length to avoid huge prompts (trim to first ~3000 chars)
        combined = "\n\n".join(t for t in texts if t).strip()
        if len(combined) > 3000:
            combined = combined[:3000] + "\n\n... (truncated)"
        return combined

def get_combined_retriever_runnable():
    """Return a CombinedRetrieverRunnable constructed from all active retrievers (base + uploaded)."""
    retriever_objs = list(st.session_state.retrievers.values())
    if not retriever_objs:
        return None
    return CombinedRetrieverRunnable(retriever_objs)

# -------------------- INIT BASE RETRIEVER (data/ files always included) --------------------
if not st.session_state.base_files:
    if os.path.isdir(DATA_DIR):
        for fname in os.listdir(DATA_DIR):
            fpath = os.path.join(DATA_DIR, fname)
            if os.path.isfile(fpath):
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        text = f.read()
                        retriever = build_retriever_from_text(text)
                        if retriever:
                            st.session_state.retrievers[fname] = retriever
                            st.session_state.base_files.append(fname)
                except Exception:
                    # ignore unreadable files
                    pass

# -------------------- SIDEBAR --------------------
st.sidebar.title("⚙️ Controls")
uploads = st.sidebar.file_uploader("Upload documents (PDF/TXT/MD)", type=["pdf", "txt", "md"], accept_multiple_files=True)
clear_btn = st.sidebar.button("🗑️ Clear Chat")

if clear_btn:
    st.session_state.messages = [{"role": "assistant", "content": "👋 Hi, I’m Lexi. How can I help you today?"}]

# Handle uploaded files
if uploads:
    for uf in uploads:
        uf.seek(0)
        text = parse_file_to_text(uf)
        if text:
            retriever = build_retriever_from_text(text)
            if retriever:
                st.session_state.retrievers[uf.name] = retriever
                st.session_state.uploaded_files[uf.name] = retriever
                st.sidebar.success(f"✅ {uf.name} uploaded & parsed")

# Show uploaded docs with remove option
for fname in list(st.session_state.uploaded_files.keys()):
    if st.sidebar.button(f"❌ Remove {fname}"):
        st.session_state.retrievers.pop(fname, None)
        del st.session_state.uploaded_files[fname]

# Sidebar: Active sources list (base + uploaded)
st.sidebar.markdown("### 📂 Active Sources")
if st.session_state.retrievers:
    for fname in st.session_state.retrievers.keys():
        st.sidebar.markdown(f"- {fname}")
else:
    st.sidebar.markdown("_No active sources_")

# -------------------- SHOW CHAT HISTORY --------------------
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"<div class='user-msg'>💬 {msg['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='bot-msg'>🤖 {msg['content']}</div>", unsafe_allow_html=True)

# -------------------- CHAT INPUT --------------------
query = st.chat_input("Type your message...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    st.markdown(f"<div class='user-msg'>💬 {query}</div>", unsafe_allow_html=True)

    history = history_to_text(6)
    enriched_question = f"{history}\n\nCurrent user question: {query}"

    retriever_runnable = get_combined_retriever_runnable()
    if retriever_runnable:
        chain = make_rag_chain(retriever_runnable)
        answer = chain.invoke(enriched_question)
        # tag with sources (quick)
        sources = ", ".join(list(st.session_state.retrievers.keys())[:5])
        if sources:
            answer += f"\n\n_(sourced from: {sources})_"
    else:
        answer = ask_lexi(enriched_question)

    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.markdown(f"<div class='bot-msg'>🤖 {answer}</div>", unsafe_allow_html=True)
