"""
RAG Engine for the Judicial Court Process Explainer Bot.
Handles document retrieval and response generation using Gemini Flash.
"""

import json
from pathlib import Path
from typing import Optional

from .embeddings import SimpleSearchEngine
from .guardrails import check_guardrails, get_rejection_response
from .utils import load_documents, get_no_match_message
from .gemini_client import get_gemini_client, GeminiClient


class RAGEngine:
    """
    Retrieval-Augmented Generation engine for court procedure explanations.
    Uses Gemini Flash for natural language response generation.
    """
    
    def __init__(
        self, 
        data_path: str, 
        index_path: str, 
        use_faiss: bool = False,
        gemini_api_key: Optional[str] = None
    ):
        """
        Initialize the RAG engine.
        
        Args:
            data_path: Path to judicial_docs.json
            index_path: Path to FAISS index directory
            use_faiss: Whether to use FAISS for semantic search
            gemini_api_key: Optional Google AI Studio API key for Gemini
        """
        self.data_path = data_path
        self.index_path = index_path
        self.use_faiss = use_faiss
        
        # Initialize Gemini client
        self.gemini = get_gemini_client(gemini_api_key)
        
        # Load documents
        self._load_documents()
        
        # Initialize search engine
        self._init_search_engine()
    
    def _load_documents(self) -> None:
        """Load documents from JSON file."""
        data = load_documents(self.data_path)
        self.documents_list = data.get('documents', [])
        self.documents = {doc['id']: doc for doc in self.documents_list}
        self.metadata = data.get('metadata', {})
        print(f"[INFO] Loaded {len(self.documents)} documents")
    
    def _init_search_engine(self) -> None:
        """Initialize the search engine (FAISS or simple keyword-based)."""
        if self.use_faiss:
            try:
                # Try to load existing FAISS index
                index_file = Path(self.index_path) / "index.faiss"
                if index_file.exists():
                    self.faiss_index, self.doc_ids = load_faiss_index(self.index_path)
                    print("[OK] Loaded existing FAISS index")
                else:
                    # Build new index
                    print("[INFO] Building FAISS index...")
                    build_faiss_index(self.documents_list, self.index_path)
                    self.faiss_index, self.doc_ids = load_faiss_index(self.index_path)
            except ImportError:
                print("[WARN] FAISS not available, using simple search")
                self.use_faiss = False
                self.simple_engine = SimpleSearchEngine(self.documents_list)
            except Exception as e:
                print(f"[WARN] FAISS error: {e}, using simple search")
                self.use_faiss = False
                self.simple_engine = SimpleSearchEngine(self.documents_list)
        else:
            self.simple_engine = SimpleSearchEngine(self.documents_list)
    
    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """
        Search for relevant documents.
        
        Args:
            query: User's question
            top_k: Number of documents to retrieve
            
        Returns:
            List of relevant documents with similarity scores
        """
        if self.use_faiss:
            return search_similar(
                query, 
                self.faiss_index, 
                self.doc_ids, 
                self.documents,
                top_k=top_k
            )
        else:
            return self.simple_engine.search(query, top_k=top_k)
    
    def generate_response(self, query: str) -> dict:
        """
        Generate a response to a user query.
        
        This is the main entry point for the chatbot.
        
        Args:
            query: User's question
            
        Returns:
            Dictionary with response, sources, and metadata
        """
        from .guardrails import QueryType
        
        # Step 1: Check guardrails
        guardrail_result = check_guardrails(query)
        
        # Handle greetings with a simple, friendly response
        if guardrail_result.query_type == QueryType.GREETING:
            return {
                'response': self._get_greeting_response(),
                'sources': [],
                'is_rejected': False,
                'is_greeting': True,
                'confidence': 1.0
            }
        
        if not guardrail_result.is_safe:
            return {
                'response': get_rejection_response(guardrail_result),
                'sources': [],
                'is_rejected': True,
                'rejection_type': guardrail_result.query_type.value,
                'confidence': guardrail_result.confidence
            }
        
        # Step 2: Search for relevant documents
        relevant_docs = self.search(query, top_k=3)
        
        if not relevant_docs:
            return {
                'response': get_no_match_message(),
                'sources': [],
                'is_rejected': False,
                'confidence': 0.0
            }
        
        # Step 3: Generate response from retrieved documents
        response = self._generate_from_context(query, relevant_docs)
        
        # Step 4: Format sources
        sources = [
            {
                'title': doc['title'],
                'source': doc['source'],
                'last_updated': doc['last_updated'],
                'score': doc.get('similarity_score', 0)
            }
            for doc in relevant_docs
        ]
        
        return {
            'response': response,
            'sources': sources,
            'is_rejected': False,
            'confidence': guardrail_result.confidence
        }
    
    def _generate_from_context(self, query: str, documents: list[dict]) -> str:
        """
        Generate a response using retrieved documents as context.
        
        Uses Gemini Flash for natural language generation when available,
        falls back to template-based generation otherwise.
        
        Args:
            query: User's question
            documents: Retrieved relevant documents
            
        Returns:
            Generated response string
        """
        if not documents:
            return get_no_match_message()
        
        # Try using Gemini for natural language response
        return self.gemini.generate_response(
            query=query,
            context_documents=documents,
            is_greeting=False
        )
    
    def _get_greeting_response(self) -> str:
        """Return a polite greeting response using Gemini or fallback."""
        return self.gemini.generate_response(
            query="Hello",
            context_documents=[],
            is_greeting=True
        )
    
    def get_all_topics(self) -> list[dict]:
        """Get a list of all available topics."""
        return [
            {
                'id': doc['id'],
                'title': doc['title'],
                'category': doc['category']
            }
            for doc in self.documents_list
        ]
    
    def get_document_by_id(self, doc_id: str) -> Optional[dict]:
        """Get a specific document by its ID."""
        return self.documents.get(doc_id)

