import os
from dotenv import load_dotenv

load_dotenv()

# Groq API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Model Configuration
DEFAULT_MODEL = "llama-3.3-70b-versatile"

AVAILABLE_MODELS = {
    "llama-3.3-70b-versatile": "Llama 3.3 70B (Best)",
    "llama-3.1-8b-instant": "Llama 3.1 8B (Fast)",
    "mixtral-8x7b-32768": "Mixtral 8x7B",
}

# Cache Configuration
# Set to "false" to disable semantic caching (will call LLM every time)
ENABLE_CACHE = os.getenv("ENABLE_CACHE", "true").lower() == "true"

# ChromaDB Configuration (only used if ENABLE_CACHE=true)
CHROMA_DB_PATH = "./chroma_db"
COLLECTION_NAME = "email_cache"
SIMILARITY_THRESHOLD = 0.90

# LLM Configuration
LLM_TEMPERATURE = 0
