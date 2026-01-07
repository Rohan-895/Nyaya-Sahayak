"""
Configuration settings for the Judicial Court Process Explainer Bot.
"""

# Embedding model configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Fast, lightweight model

# RAG settings
TOP_K_DOCUMENTS = 3  # Number of documents to retrieve
SIMILARITY_THRESHOLD = 0.3  # Minimum similarity score to consider relevant

# Paths
DATA_PATH = "data/judicial_docs.json"
INDEX_PATH = "data/faiss_index"

# UI Configuration
APP_TITLE = "⚖️ Judicial Process Explainer"
APP_SUBTITLE = "Understanding Court Procedures Made Simple"

# Color theme (Judiciary colors)
THEME = {
    "primary_color": "#1a365d",      # Navy blue
    "secondary_color": "#c9a227",     # Gold
    "background_color": "#f7fafc",    # Light gray
    "text_color": "#2d3748",          # Dark gray
    "success_color": "#38a169",       # Green
    "warning_color": "#d69e2e",       # Amber
    "error_color": "#e53e3e",         # Red
}
