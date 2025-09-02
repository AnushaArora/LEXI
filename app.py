
'''
Features of this version:

Groq as LLM (fast inference + open weights like Mixtral/LLaMA).

LlamaIndex for flexible document loading.

FAISS for super-fast retrieval.

Sentence Transformers embeddings (best tradeoff speed + quality).

dotenv integration (secure API keys).

Interactive CLI chat (easy testing).

Extendable to Streamlit UI later with only a few lines change.
'''

# import os
# from dotenv import load_dotenv
# from groq import Groq

# from langchain.prompts import PromptTemplate
# from langchain_community.vectorstores import FAISS
# from langchain_huggingface import HuggingFaceEmbeddings
# from llama_index.core import SimpleDirectoryReader, Document

# from langchain_core.runnables import Runnable, RunnablePassthrough
# from langchain_core.output_parsers import StrOutputParser


# # Load environment variables
# load_dotenv()
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# if not GROQ_API_KEY:
#     raise ValueError("⚠️ Missing GROQ_API_KEY in your .env file!")


# # Step 1: Initialize Groq client
# client = Groq(api_key=GROQ_API_KEY)


# # ✅ LangChain Runnable-compatible wrapper
# class GroqLLM(Runnable):
#     def __init__(self, client, model="llama-3.3-70b-versatile"):
#         self.client = client
#         self.model = model

#     def invoke(self, input_data, config=None) -> str:
#         """LCEL-compatible invoke method"""
#         # Handle both dict and string inputs from LCEL
#         if isinstance(input_data, dict):
#             # PromptTemplate usually outputs under "text" or "__root__"
#             prompt = input_data.get("input") or input_data.get("text") or str(input_data)
#         else:
#             prompt = str(input_data)

#         # 🔍 Debug (can remove later)
#         # print(f"\n[DEBUG] Prompt sent to Groq:\n{prompt}\n")

#         response = self.client.chat.completions.create(
#             model=self.model,
#             messages=[{"role": "user", "content": prompt}]
#         )
#         return response.choices[0].message.content


# # Our LLM
# llm = GroqLLM(client)


# # Step 2: Embeddings
# embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


# # Step 3: Load documents
# docs = SimpleDirectoryReader("data").load_data()   # place your files inside /data
# documents = [Document(text=d.text) for d in docs]


# # Step 4: Build FAISS vector store
# texts = [d.text for d in documents]
# faiss_store = FAISS.from_texts(texts, embedding_model)


# # Step 5: Build RAG chain (new LCEL style)
# prompt_template = """You are Lexi, a highly intelligent AI assistant. 
# Use the context below to answer questions clearly. If the answer cannot be found in the context, say you do not know.

# Context:
# {context}

# Question: {question}
# Answer:"""

# prompt = PromptTemplate.from_template(prompt_template)

# retriever = faiss_store.as_retriever(search_kwargs={"k": 3})

# rag_chain = (
#     {"context": retriever, "question": RunnablePassthrough()}
#     | prompt
#     | llm      # ✅ Now fully Runnable
#     | StrOutputParser()
# )


# # Step 6: Interactive Q&A
# def chat():
#     print("🤖 Lexi is ready! Ask anything (type 'exit' to quit).")
#     while True:
#         query = input("\nYou: ")
#         if query.lower() in ["exit", "quit"]:
#             print("👋 Goodbye!")
#             break
#         response = rag_chain.invoke(query)
#         print(f"Lexi: {response}")

# def ask_lexi(query: str) -> str:
#     return rag_chain.invoke(query)

# if __name__ == "__main__":
#     chat()







import os
from dotenv import load_dotenv
from groq import Groq

from langchain.prompts import PromptTemplate
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from llama_index.core import SimpleDirectoryReader, Document

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.runnables import Runnable, RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser


# --------------------
# Load environment variables
# --------------------
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("⚠️ Missing GROQ_API_KEY in your .env file!")

# Step 1: Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)


# --------------------
# ✅ LangChain Runnable-compatible wrapper
# --------------------
class GroqLLM(Runnable):
    def __init__(self, client, model="llama-3.3-70b-versatile"):
        self.client = client
        self.model = model

    def invoke(self, input_data, config=None) -> str:
        """LCEL-compatible invoke method"""
        if isinstance(input_data, dict):
            prompt = input_data.get("input") or input_data.get("text") or str(input_data)
        else:
            prompt = str(input_data)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content


# Our LLM
llm = GroqLLM(client)


# --------------------
# Step 2: Embeddings
# --------------------
embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")


# --------------------
# Step 3: Load & Chunk documents
# --------------------
docs = SimpleDirectoryReader("data").load_data()   # place your files inside /data
documents = [Document(text=d.text) for d in docs]

# Split into chunks for better retrieval
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150
)

texts = []
for d in documents:
    chunks = text_splitter.split_text(d.text)
    texts.extend(chunks)


# --------------------
# Step 4: Build FAISS vector store
# --------------------
faiss_store = FAISS.from_texts(texts, embedding_model)


# --------------------
# Step 5: Build RAG chain
# --------------------
prompt_template = """You are Lexi, a highly intelligent AI assistant. 
Use the context below to answer questions clearly. 
If the answer cannot be found in the context, say "I do not know."

Context:
{context}

Question: {question}
Answer:"""

prompt = PromptTemplate.from_template(prompt_template)

retriever = faiss_store.as_retriever(search_type="mmr", search_kwargs={"k": 6})


rag_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)


# --------------------
# Step 6: Interactive Q&A
# --------------------
def chat():
    print("🤖 Lexi is ready! Ask anything (type 'exit' to quit).")
    while True:
        query = input("\nYou: ")
        if query.lower() in ["exit", "quit"]:
            print("👋 Goodbye!")
            break
        response = rag_chain.invoke(query)
        print(f"Lexi: {response}")


def ask_lexi(query: str) -> str:
    return rag_chain.invoke(query)


if __name__ == "__main__":
    chat()













#code new
# import os
# from dotenv import load_dotenv
# from groq import Groq

# from langchain.prompts import PromptTemplate
# from langchain_community.vectorstores import FAISS
# from langchain_huggingface import HuggingFaceEmbeddings
# from llama_index.core import SimpleDirectoryReader, Document

# from langchain_core.runnables import Runnable, RunnablePassthrough
# from langchain_core.output_parsers import StrOutputParser

# from fastapi import FastAPI, UploadFile, File
# from fastapi.middleware.cors import CORSMiddleware
# import shutil

# # ---------------------------------------------------
# # Load environment variables
# # ---------------------------------------------------
# load_dotenv()
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# if not GROQ_API_KEY:
#     raise ValueError("⚠️ Missing GROQ_API_KEY in your .env file!")

# # Step 1: Initialize Groq client
# client = Groq(api_key=GROQ_API_KEY)


# # ✅ LangChain Runnable-compatible wrapper
# class GroqLLM(Runnable):
#     def __init__(self, client, model="llama3-70b-8192"):
#         self.client = client
#         self.model = model

#     def invoke(self, input_data, config=None) -> str:
#         """LCEL-compatible invoke method"""
#         if isinstance(input_data, dict):
#             prompt = input_data.get("input") or input_data.get("text") or str(input_data)
#         else:
#             prompt = str(input_data)

#         response = self.client.chat.completions.create(
#             model=self.model,
#             messages=[{"role": "user", "content": prompt}]
#         )
#         return response.choices[0].message.content


# # Our LLM
# llm = GroqLLM(client)

# # Step 2: Embeddings
# embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# # Step 3: Load initial documents
# docs = SimpleDirectoryReader("data").load_data() if os.path.exists("data") else []
# documents = [Document(text=d.text) for d in docs]

# # Step 4: Build FAISS vector store
# texts = [d.text for d in documents] if documents else ["Lexi is your AI assistant."]
# faiss_store = FAISS.from_texts(texts, embedding_model)

# # Step 5: Build RAG chain
# prompt_template = """You are Lexi, a highly intelligent AI assistant. 
# Use the context below to answer questions clearly. If the answer cannot be found in the context, say you do not know.

# Context:
# {context}

# Question: {question}
# Answer:"""

# prompt = PromptTemplate.from_template(prompt_template)
# retriever = faiss_store.as_retriever(search_kwargs={"k": 3})

# rag_chain = (
#     {"context": retriever, "question": RunnablePassthrough()}
#     | prompt
#     | llm
#     | StrOutputParser()
# )

# # ---------------------------------------------------
# # ✅ FastAPI backend
# # ---------------------------------------------------
# app = FastAPI()

# # Allow Streamlit (frontend) to connect
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # you can restrict later
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# @app.post("/chat")
# async def chat_endpoint(query: dict):
#     question = query.get("message", "")
#     answer = rag_chain.invoke(question)
#     return {"response": answer}

# @app.post("/upload")
# async def upload_file(file: UploadFile = File(...)):
#     file_path = os.path.join("data", file.filename)
#     os.makedirs("data", exist_ok=True)
#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     # Reload docs into FAISS
#     docs = SimpleDirectoryReader("data").load_data()
#     documents = [Document(text=d.text) for d in docs]
#     texts = [d.text for d in documents]
#     global faiss_store, retriever, rag_chain
#     faiss_store = FAISS.from_texts(texts, embedding_model)
#     retriever = faiss_store.as_retriever(search_kwargs={"k": 3})
#     rag_chain = (
#         {"context": retriever, "question": RunnablePassthrough()}
#         | prompt
#         | llm
#         | StrOutputParser()
#     )

#     return {"status": "success", "filename": file.filename}

# # ---------------------------------------------------
# # Local CLI mode (optional)
# # ---------------------------------------------------
# if __name__ == "__main__":
#     print("🤖 Lexi backend running! Use with Streamlit UI.")
