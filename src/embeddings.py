"""
Embedding utilities for the Judicial Court Process Explainer Bot.
Handles document vectorization and FAISS index management.
"""

import os
import json
import numpy as np
from pathlib import Path
from typing import Optional

# Lazy imports to avoid loading heavy models at startup
_model = None
_index = None


def get_embedding_model():
    """Lazy load the sentence transformer model."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        from config import EMBEDDING_MODEL
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def create_embeddings(texts: list[str]) -> np.ndarray:
    """
    Create embeddings for a list of texts.
    
    Args:
        texts: List of text strings to embed
        
    Returns:
        Numpy array of embeddings
    """
    model = get_embedding_model()
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    return embeddings


def build_faiss_index(documents: list[dict], index_path: str) -> None:
    """
    Build and save a FAISS index from documents.
    
    Args:
        documents: List of document dictionaries with 'content' field
        index_path: Path to save the index
    """
    import faiss
    
    # Create embeddings for all documents
    texts = [
        f"{doc['title']} {doc['content']} {' '.join(doc.get('keywords', []))}"
        for doc in documents
    ]
    embeddings = create_embeddings(texts)
    
    # Create FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
    
    # Normalize embeddings for cosine similarity
    faiss.normalize_L2(embeddings)
    index.add(embeddings)
    
    # Save index
    os.makedirs(index_path, exist_ok=True)
    faiss.write_index(index, os.path.join(index_path, "index.faiss"))
    
    # Save document IDs mapping
    doc_ids = [doc['id'] for doc in documents]
    with open(os.path.join(index_path, "doc_ids.json"), 'w') as f:
        json.dump(doc_ids, f)
    
    print(f"✅ Built FAISS index with {len(documents)} documents")


def load_faiss_index(index_path: str) -> tuple:
    """
    Load a pre-built FAISS index.
    
    Args:
        index_path: Path to the saved index
        
    Returns:
        Tuple of (faiss_index, document_ids)
    """
    import faiss
    
    index = faiss.read_index(os.path.join(index_path, "index.faiss"))
    
    with open(os.path.join(index_path, "doc_ids.json"), 'r') as f:
        doc_ids = json.load(f)
    
    return index, doc_ids


def search_similar(
    query: str, 
    index, 
    doc_ids: list[str], 
    documents: dict,
    top_k: int = 3,
    threshold: float = 0.3
) -> list[dict]:
    """
    Search for similar documents using FAISS.
    
    Args:
        query: Search query
        index: FAISS index
        doc_ids: List of document IDs
        documents: Dictionary mapping doc_id to document
        top_k: Number of results to return
        threshold: Minimum similarity threshold
        
    Returns:
        List of matching documents with scores
    """
    import faiss
    
    # Create query embedding
    query_embedding = create_embeddings([query])
    faiss.normalize_L2(query_embedding)
    
    # Search
    scores, indices = index.search(query_embedding, top_k)
    
    # Filter by threshold and get documents
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if score >= threshold and idx < len(doc_ids):
            doc_id = doc_ids[idx]
            doc = documents.get(doc_id)
            if doc:
                results.append({
                    **doc,
                    'similarity_score': float(score)
                })
    
    return results


class SimpleSearchEngine:
    """
    A simple keyword-based search engine as fallback.
    Used when FAISS is not available or for quick searches.
    """
    
    def __init__(self, documents: list[dict]):
        self.documents = {doc['id']: doc for doc in documents}
        self.doc_list = documents
        # Build keyword index for faster matching
        self._build_index()
    
    def _build_index(self):
        """Build an inverted index for faster keyword lookups."""
        self.keyword_to_docs = {}
        for doc in self.doc_list:
            # Index keywords
            for keyword in doc.get('keywords', []):
                kw_lower = keyword.lower()
                if kw_lower not in self.keyword_to_docs:
                    self.keyword_to_docs[kw_lower] = []
                self.keyword_to_docs[kw_lower].append(doc['id'])
    
    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """
        Improved keyword-based search with phrase matching.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of matching documents with scores
        """
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        # Remove common stop words for better matching
        stop_words = {'how', 'do', 'i', 'the', 'a', 'an', 'to', 'is', 'what', 'are', 'can', 'my', 'for', 'in', 'of'}
        query_words = query_words - stop_words
        
        scored_docs = []
        for doc in self.doc_list:
            score = 0
            content_lower = doc['content'].lower()
            title_lower = doc['title'].lower()
            keywords = [k.lower() for k in doc.get('keywords', [])]
            category_lower = doc.get('category', '').lower()
            
            # Exact phrase match in title (highest weight)
            if query_lower in title_lower:
                score += 20
            
            # Check for key phrase matches
            key_phrases = [
                ('court timing', 'court_timings'),
                ('working hour', 'court_timings'),
                ('opening time', 'court_timings'),
                ('closing time', 'court_timings'),
                ('when does court', 'court_timings'),
                ('court holiday', 'court_holidays'),
                ('vacation', 'court_holidays'),
                ('court closed', 'court_holidays'),
                ('dress code', 'court_dress_code'),
                ('what to wear', 'court_dress_code'),
                ('cause list', 'cause_list'),
                ('certified cop', 'certified_copies'),
                ('fir', 'fir_process'),
                ('file a civil', 'civil_suit_filing'),
                ('track case', 'case_status_tracking'),
                ('case status', 'case_status_tracking'),
                ('bail', 'bail_application'),
                ('appeal', 'appeal_process'),
                ('legal aid', 'legal_aid'),
                ('consumer complaint', 'consumer_complaint'),
                ('court fee', 'court_fees'),
            ]
            
            for phrase, doc_id in key_phrases:
                if phrase in query_lower and doc['id'] == doc_id:
                    score += 25  # High boost for phrase match
            
            # Keyword matches (high weight)
            for keyword in keywords:
                if keyword in query_lower:
                    score += 10
                for word in query_words:
                    if word in keyword or keyword in word:
                        score += 5
            
            # Title word matches
            for word in query_words:
                if len(word) > 2:  # Skip very short words
                    if word in title_lower:
                        score += 8
                    if word in category_lower:
                        score += 4
                    if word in content_lower:
                        score += 2
            
            if score > 0:
                # Normalize score to 0-1 range approximately
                normalized_score = min(score / 30, 1.0)
                scored_docs.append({
                    **doc,
                    'similarity_score': normalized_score
                })
        
        # Sort by score and return top_k
        scored_docs.sort(key=lambda x: x['similarity_score'], reverse=True)
        return scored_docs[:top_k]

