"""
Configuration for Industrial Knowledge Intelligence Platform
"""
import os
from dotenv import load_dotenv

load_dotenv()

# --- LLM Configuration ---
# Supports both OpenAI and Google Gemini
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")  # "openai" or "gemini"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Model names
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/text-embedding-004")

# --- RAG Configuration ---
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
RETRIEVAL_TOP_K = 5
CHROMA_PERSIST_DIR = "./chroma_db"
DOCUMENTS_DIR = "./data/sample_documents"

# --- Knowledge Graph ---
KG_MAX_ENTITIES = 200
KG_MAX_RELATIONSHIPS = 500

# --- App Branding ---
APP_NAME = "IntelliPlant AI"
APP_TAGLINE = "Unified Asset & Operations Brain"
APP_VERSION = "1.0.0"
COMPANY_NAME = "Industrial Knowledge Intelligence"

# --- Colors (Premium Industrial Theme) ---
COLORS = {
    "primary": "#6366f1",      # Indigo
    "secondary": "#8b5cf6",    # Violet
    "accent": "#06b6d4",       # Cyan
    "success": "#10b981",      # Emerald
    "warning": "#f59e0b",      # Amber
    "danger": "#ef4444",       # Red
    "bg_dark": "#0f172a",      # Slate 900
    "bg_card": "#1e293b",      # Slate 800
    "bg_hover": "#334155",     # Slate 700
    "text_primary": "#e2e8f0", # Slate 200
    "text_secondary": "#94a3b8", # Slate 400
}
