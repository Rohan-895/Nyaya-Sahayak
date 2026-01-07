"""
Utility functions for the Judicial Court Process Explainer Bot.
"""

import json
from pathlib import Path


def load_documents(filepath: str) -> dict:
    """Load judicial documents from JSON file."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Document file not found: {filepath}")
    
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def preprocess_text(text: str) -> str:
    """Clean and preprocess text for embedding."""
    # Remove extra whitespace
    text = ' '.join(text.split())
    # Convert to lowercase for matching
    text = text.lower()
    return text


def format_source_citation(doc: dict) -> str:
    """Format a document's source information for display."""
    citation = f"📄 **{doc['title']}**\n"
    citation += f"📖 Source: {doc['source']}\n"
    citation += f"📅 Last Updated: {doc['last_updated']}"
    return citation


def format_response_with_sources(response: str, sources: list[dict]) -> tuple[str, str]:
    """
    Format a response with source citations.
    Returns: (main_response, sources_section)
    """
    sources_section = "\n\n---\n**📚 Sources:**\n"
    for i, source in enumerate(sources, 1):
        sources_section += f"\n{i}. **{source['title']}**\n"
        sources_section += f"   - {source['source']}\n"
    
    return response, sources_section


def get_sample_questions() -> list[str]:
    """Return a list of sample questions users can ask."""
    return [
        "What are court working hours?",
        "When is the court closed for holidays?",
        "What should I wear to court?",
        "How do I file a civil suit?",
        "How do I track my case status?",
        "How do I file an FIR?",
        "What is the appeal process?",
        "How do I apply for bail?",
        "How to get certified copies?",
        "What is the cause list?",
        "Who is eligible for legal aid?",
        "How do I file a consumer complaint?",
    ]


def get_rejection_message() -> str:
    """Return the standard rejection message for legal advice requests."""
    return """⚠️ **I can only explain court procedures.**

I cannot provide:
- Legal advice or opinions
- Predictions about case outcomes
- Recommendations on what actions to take
- Analysis of your specific case

**For legal guidance, please:**
- 👨‍⚖️ Consult a licensed advocate
- 🏛️ Visit your nearest Legal Aid Center
- 📞 Call NALSA Helpline: **15100**
- 🌐 Visit: nalsa.gov.in

Is there a court **procedure** I can explain instead?"""


def get_no_match_message() -> str:
    """Return message when no relevant documents are found."""
    return """🔍 I couldn't find specific information about that topic in my knowledge base.

**I can help you with:**
- Filing procedures (civil suits, appeals, consumer complaints)
- Court hearing stages
- How to respond to summons
- Bail application process
- Case status tracking
- Court fees
- Legal aid eligibility

Please try rephrasing your question, or select a topic from the examples in the sidebar."""
