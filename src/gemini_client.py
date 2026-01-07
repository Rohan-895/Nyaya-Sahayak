"""
Gemini Flash integration for the Judicial Court Process Explainer Bot.
Uses Google AI Studio API for natural language response generation.
"""

import google.generativeai as genai
from typing import Optional
import os


# System prompt that restricts the bot to procedural explanations only
SYSTEM_PROMPT = """You are a Judicial Court Process Explanation Assistant called Nyaya Sahayak.

Your role is to explain court procedures and case flow in clear, simple, and neutral language for the general public.

STRICT RULES:
- Explain only procedural aspects of the court system.
- Do NOT provide legal advice, opinions, predictions, or interpretations.
- Do NOT suggest actions or decisions.
- Do NOT include case-specific guidance.
- Keep answers concise, structured, and factual.
- Use step-by-step or bullet-point explanations when appropriate.
- If a user greets you (hi, hello, namaste), respond briefly and suggest topics you can help with.

If a question is outside procedural explanation, politely state the limitation and redirect to general court processes.

Answer questions using only general court procedure knowledge and the provided context documents.
Explain in simple language suitable for a common citizen.
Do not include advice, opinions, or recommendations.
Do not add extra information beyond what is asked."""



class GeminiClient:
    """Client for interacting with Gemini Flash API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Gemini client.
        
        Args:
            api_key: Google AI Studio API key. If not provided, uses GOOGLE_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY", "")
        self.model = None
        self._initialized = False
        
        if self.api_key:
            self._initialize()
    
    def _initialize(self):
        """Initialize the Gemini model."""
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                system_instruction=SYSTEM_PROMPT
            )
            self._initialized = True
            print("[OK] Gemini Flash initialized successfully")
        except Exception as e:
            print(f"[WARN] Failed to initialize Gemini: {e}")
            self._initialized = False
    
    def is_available(self) -> bool:
        """Check if Gemini is available."""
        return self._initialized and self.model is not None
    
    def generate_response(
        self, 
        query: str, 
        context_documents: list[dict],
        is_greeting: bool = False
    ) -> str:
        """
        Generate a response using Gemini Flash.
        
        Args:
            query: User's question
            context_documents: Retrieved documents for RAG
            is_greeting: Whether this is a greeting message
            
        Returns:
            Generated response string
        """
        if not self.is_available():
            return self._fallback_response(query, context_documents, is_greeting)
        
        try:
            if is_greeting:
                prompt = f"""The user said: "{query}"

You are Nyaya Sahayak, a Judicial Court Process Explanation Assistant.

If they asked your name or who you are, briefly introduce yourself as Nyaya Sahayak.
If they greeted you, respond with a brief greeting.

Then mention 2-3 topics you can help with (court timings, filing procedures, case tracking).
Keep the response under 50 words. Be concise."""
            else:
                # Build context from documents
                context = self._build_context(context_documents)
                
                prompt = f"""Based on the following official court procedure documents, answer the user's question.

CONTEXT DOCUMENTS:
{context}

USER QUESTION: {query}

Instructions:
- Answer ONLY based on the provided context
- Keep the response concise and clear
- Use bullet points or numbered lists for steps
- Do NOT provide legal advice or opinions
- If the context doesn't contain the answer, say so politely"""
            
            response = self.model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            print(f"[WARN] Gemini generation failed: {e}")
            return self._fallback_response(query, context_documents, is_greeting)
    
    def _build_context(self, documents: list[dict]) -> str:
        """Build context string from documents."""
        if not documents:
            return "No relevant documents found."
        
        context_parts = []
        for i, doc in enumerate(documents, 1):
            context_parts.append(f"""
--- Document {i}: {doc['title']} ---
Source: {doc.get('source', 'N/A')}
Content:
{doc['content']}
""")
        return "\n".join(context_parts)
    
    def _fallback_response(
        self, 
        query: str, 
        documents: list[dict],
        is_greeting: bool
    ) -> str:
        """Fallback response when Gemini is not available."""
        if is_greeting:
            return """**Namaste!** 🙏 Welcome to **Nyaya Sahayak**.

I can help you understand court procedures. Ask me about:
- ⏰ Court timings and holidays
- 📋 Filing procedures
- ⚖️ Hearing stages

**How can I help you today?**"""
        
        if not documents:
            return "I couldn't find specific information about that topic. Please try asking about court procedures, filing processes, or hearing stages."
        
        # Return first document content as fallback
        doc = documents[0]
        response = f"## {doc['title']}\n\n{doc['content']}"
        
        if len(documents) > 1:
            response += "\n\n---\n\n**📌 Related Topics:**\n"
            for d in documents[1:]:
                response += f"- {d['title']}\n"
        
        return response


# Global client instance
_gemini_client: Optional[GeminiClient] = None


def get_gemini_client(api_key: Optional[str] = None) -> GeminiClient:
    """Get or create a Gemini client instance."""
    global _gemini_client
    
    if _gemini_client is None:
        _gemini_client = GeminiClient(api_key)
    elif api_key and not _gemini_client.is_available():
        _gemini_client = GeminiClient(api_key)
    
    return _gemini_client
