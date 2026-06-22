"""
RAG Engine — Document Ingestion, Embedding & Retrieval
Industrial Knowledge Intelligence Platform
"""
import os
import hashlib
from typing import List, Optional
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    TextLoader,
    DirectoryLoader,
    PyPDFLoader,
)
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

import config


def get_embeddings():
    """Get embedding model based on configured provider."""
    if config.LLM_PROVIDER == "gemini":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        return GoogleGenerativeAIEmbeddings(
            model=config.EMBEDDING_MODEL,
            google_api_key=config.GOOGLE_API_KEY,
        )
    else:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(
            api_key=config.OPENAI_API_KEY,
            model="text-embedding-3-small",
        )


def get_llm(temperature: float = 0.1):
    """Get LLM based on configured provider."""
    if config.LLM_PROVIDER == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=config.GEMINI_MODEL,
            google_api_key=config.GOOGLE_API_KEY,
            temperature=temperature,
        )
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=config.OPENAI_MODEL,
            api_key=config.OPENAI_API_KEY,
            temperature=temperature,
        )


def load_documents(directory: str = None) -> List[Document]:
    """Load all documents from the specified directory."""
    if directory is None:
        directory = config.DOCUMENTS_DIR

    documents = []
    dir_path = Path(directory)

    if not dir_path.exists():
        return documents

    # Load .txt files
    for txt_file in dir_path.glob("*.txt"):
        try:
            loader = TextLoader(str(txt_file), encoding="utf-8")
            docs = loader.load()
            for doc in docs:
                doc.metadata["source_file"] = txt_file.name
                doc.metadata["file_type"] = "text"
            documents.extend(docs)
        except Exception as e:
            print(f"Error loading {txt_file}: {e}")

    # Load .pdf files
    for pdf_file in dir_path.glob("*.pdf"):
        try:
            loader = PyPDFLoader(str(pdf_file))
            docs = loader.load()
            for doc in docs:
                doc.metadata["source_file"] = pdf_file.name
                doc.metadata["file_type"] = "pdf"
            documents.extend(docs)
        except Exception as e:
            print(f"Error loading {pdf_file}: {e}")

    return documents


def chunk_documents(documents: List[Document]) -> List[Document]:
    """Split documents into chunks for embedding."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=[
            "\n================================================================\n",
            "\n---\n",
            "\n\n",
            "\n",
            ". ",
            " ",
        ],
    )
    chunks = splitter.split_documents(documents)

    # Add chunk IDs
    for i, chunk in enumerate(chunks):
        content_hash = hashlib.md5(chunk.page_content[:100].encode()).hexdigest()[:8]
        chunk.metadata["chunk_id"] = f"chunk_{i}_{content_hash}"

    return chunks


def create_vector_store(chunks: List[Document], persist_dir: str = None) -> Chroma:
    """Create or load a ChromaDB vector store."""
    if persist_dir is None:
        persist_dir = config.CHROMA_PERSIST_DIR

    embeddings = get_embeddings()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_dir,
        collection_name="industrial_knowledge",
    )

    return vector_store


def load_vector_store(persist_dir: str = None) -> Optional[Chroma]:
    """Load existing vector store from disk."""
    if persist_dir is None:
        persist_dir = config.CHROMA_PERSIST_DIR

    if not os.path.exists(persist_dir):
        return None

    embeddings = get_embeddings()

    try:
        vector_store = Chroma(
            persist_directory=persist_dir,
            embedding_function=embeddings,
            collection_name="industrial_knowledge",
        )
        # Check if it has documents
        if vector_store._collection.count() == 0:
            return None
        return vector_store
    except Exception:
        return None


def get_retriever(vector_store: Chroma, top_k: int = None):
    """Create a retriever from the vector store."""
    if top_k is None:
        top_k = config.RETRIEVAL_TOP_K

    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": top_k},
    )


def ingest_pipeline(directory: str = None) -> Chroma:
    """Full ingestion pipeline: load → chunk → embed → store."""
    print("📄 Loading documents...")
    documents = load_documents(directory)
    print(f"   Loaded {len(documents)} documents")

    print("✂️  Chunking documents...")
    chunks = chunk_documents(documents)
    print(f"   Created {len(chunks)} chunks")

    print("🧠 Creating embeddings & vector store...")
    vector_store = create_vector_store(chunks)
    print(f"   Vector store ready with {len(chunks)} vectors")

    return vector_store


def query_documents(vector_store: Chroma, query: str, top_k: int = 5) -> List[dict]:
    """Query documents and return results with metadata."""
    results = vector_store.similarity_search_with_score(query, k=top_k)

    formatted = []
    for doc, score in results:
        formatted.append({
            "content": doc.page_content,
            "source": doc.metadata.get("source_file", "Unknown"),
            "chunk_id": doc.metadata.get("chunk_id", "Unknown"),
            "relevance_score": round(1 - score, 3) if score < 1 else round(score, 3),
            "metadata": doc.metadata,
        })

    return formatted
