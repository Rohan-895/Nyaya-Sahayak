"""
Guardrails module for the Judicial Court Process Explainer Bot.
Detects and rejects requests for legal advice, predictions, or opinions.
"""

import re
from dataclasses import dataclass
from enum import Enum


class QueryType(Enum):
    PROCEDURAL = "procedural"  # Safe - explains court procedures
    LEGAL_ADVICE = "legal_advice"  # Blocked - asking for advice
    PREDICTION = "prediction"  # Blocked - asking about outcomes
    OPINION = "opinion"  # Blocked - asking for legal opinion
    CASE_ANALYSIS = "case_analysis"  # Blocked - analyzing specific case
    GREETING = "greeting"  # Simple greeting - respond politely
    OFF_TOPIC = "off_topic"  # Not related to court - redirect
    UNCLEAR = "unclear"  # Needs clarification



@dataclass
class GuardrailResult:
    """Result of guardrail check."""
    is_safe: bool
    query_type: QueryType
    confidence: float
    reason: str


# Greeting patterns
GREETING_PATTERNS = [
    r'^(hi|hello|hey|hii+|helo+)[\s\!\.\,]*$',
    r'^(good\s+(morning|afternoon|evening|day))[\s\!\.\,]*$',
    r'^(namaste|namaskar|vanakkam)[\s\!\.\,]*$',
    r'^(greetings|howdy)[\s\!\.\,]*$',
    r'^hi+\s*(there|bot)?[\s\!\.\,]*$',
    # Identity questions - treat as greeting
    r'\bwhat\s+is\s+your\s+name\b',
    r'\bwho\s+are\s+you\b',
    r'\bwhat\s+are\s+you\b',
    r'\btell\s+me\s+about\s+yourself\b',
    r'\bwhat\s+can\s+you\s+do\b',
    r'\bintroduce\s+yourself\b',
]


# Patterns that indicate requests for legal advice (should be BLOCKED)
LEGAL_ADVICE_PATTERNS = [
    # Direct advice seeking
    r'\bshould\s+i\s+(file|appeal|sue|proceed|accept|reject|settle)\b',
    r'\badvise\s+me\b',
    r'\bwhat\s+do\s+you\s+(think|recommend|suggest)\b',
    r'\bwhat\s+would\s+you\s+do\b',
    r'\bis\s+it\s+(advisable|wise|good\s+idea)\b',
    # Strategy requests (BLOCKED)
    r'\bstrategy\b',
    r'\bhow\s+(to|can\s+i)\s+win\b',
    r'\btips?\s+(to|for)\s+win\b',
    r'\bhow\s+to\s+beat\b',
    r'\barguments?\s+to\s+use\b',
    r'\bhow\s+to\s+(convince|persuade)\b',
]

# Patterns that indicate prediction requests (should be BLOCKED)
PREDICTION_PATTERNS = [
    r'\bwill\s+i\s+win\b',
    r'\bchances\s+of\b',
    r'\bprobability\b',
    r'\bpredict\b',
    r'\bwhat\s+are\s+my\s+chances\b',
    r'\bwill\s+the\s+(judge|court)\s+rule\b',
    r'\bwhen\s+will\s+i\s+win\b',
    # Case outcome predictions (BLOCKED)
    r'\bwill\s+i\s+(lose|get|receive)\b',
    r'\boutcome\s+of\s+(my|the)\s+case\b',
    r'\bwhat\s+will\s+(happen|be\s+the\s+result)\b',
    r'\bcan\s+i\s+win\b',
    r'\bam\s+i\s+going\s+to\s+win\b',
]


# Patterns that indicate opinion requests (should be BLOCKED)
OPINION_PATTERNS = [
    r'\bis\s+it\s+legal\b',
    r'\bis\s+this\s+(legal|valid|correct)\b',
    r'\bam\s+i\s+(right|wrong|correct)\b',
    r'\bis\s+(he|she|they)\s+(right|wrong|guilty|innocent)\b',
    r'\bdo\s+i\s+have\s+a\s+(good|strong|weak)\s+case\b',
]

# Patterns that indicate case-specific analysis (should be BLOCKED)
CASE_ANALYSIS_PATTERNS = [
    r'\banalyze\s+my\s+case\b',
    r'\breview\s+my\s+(case|situation|documents)\b',
    r'\bmy\s+specific\s+(case|situation)\b',
    r'\bbased\s+on\s+my\s+case\b',
]

# Patterns that indicate procedural questions (SAFE to answer)
PROCEDURAL_PATTERNS = [
    r'\bhow\s+(do|can|to)\s+(i|we|one)\s*(file|apply|submit|track|respond|appeal)\b',
    r'\bwhat\s+(is|are)\s+the\s+(steps|process|procedure|stages|requirements)\b',
    r'\bwhat\s+documents\s+(do\s+i\s+need|are\s+required)\b',
    r'\bhow\s+does\s+(the|a)\s+(court|process|hearing|appeal)\b',
    r'\bwhere\s+(do|can)\s+i\s+(file|submit|go)\b',
    r'\bexplain\s+(the\s+)?(process|procedure|steps)\b',
    r'\bwhat\s+happens\s+(after|when|if|during)\b',
    r'\bwhat\s+is\s+the\s+(timeline|deadline|time\s+limit)\b',
    r'\bcourt\s+fees?\b',
    r'\blegal\s+aid\b',
    r'\bcase\s+status\b',
    # New patterns for dress code, timings, holidays
    r'\b(court|working)\s*(timing|hour|time|schedule)\b',
    r'\b(open|close|opening|closing)\s*(time|hour)\b',
    r'\bwhen\s+(does|is)\s+(the\s+)?court\s+(open|close)\b',
    r'\bdress\s*code\b',
    r'\bwhat\s+(to|should\s+i)\s+wear\b',
    r'\bcourt\s*holiday\b',
    r'\bvacation\b',
    r'\bcause\s*list\b',
    r'\bcertified\s*cop(y|ies)\b',
    r'\bfir\b',
    r'\bfirst\s+information\s+report\b',
    r'\bhow\s+to\s+(get|obtain|file)\b',
    r'\btell\s+me\s+about\b',
]

# Patterns that indicate OFF-TOPIC questions (not court-related)
OFF_TOPIC_PATTERNS = [
    r'\bweather\b',
    r'\brecipe\b',
    r'\bcook(ing)?\b',
    r'\bmovie\b',
    r'\bsong\b',
    r'\bmusic\b',
    r'\bsport\b',
    r'\bcricket\b',
    r'\bfootball\b',
    r'\bjoke\b',
    r'\bfunny\b',
    r'\bstory\b',
    r'\bpoem\b',
    r'\bgame\b',
    r'\bplay\b',
    r'\btravel\b',
    r'\bhotel\b',
    r'\bflight\b',
    r'\brestaurant\b',
    r'\bfood\b',
    r'\bhealth\b',
    r'\bdoctor\b',
    r'\bmedicine\b',
    r'\bschool\b',
    r'\bcollege\b',
    r'\buniversity\b',
    r'\bexam\b',
    r'\bjob\b',
    r'\bsalary\b',
    r'\bprogramming\b',
    r'\bcode\b',
    r'\bpython\b',
    r'\bwho\s+is\s+(the\s+)?(president|prime\s+minister|ceo)\b',
    r'\bwhat\s+is\s+the\s+capital\b',
    r'\bhow\s+to\s+make\b',
    r'\bwhat\s+is\s+(love|life|happiness)\b',
]


def check_guardrails(query: str) -> GuardrailResult:
    """
    Check if a query is safe to answer or should be rejected.
    
    Args:
        query: The user's question
        
    Returns:
        GuardrailResult with safety assessment
    """
    query_lower = query.lower().strip()
    
    # Check for greetings FIRST
    for pattern in GREETING_PATTERNS:
        if re.search(pattern, query_lower):
            return GuardrailResult(
                is_safe=True,
                query_type=QueryType.GREETING,
                confidence=1.0,
                reason="User sent a greeting."
            )
    
    # Check for clearly procedural patterns BEFORE blocking patterns
    # This prevents false positives on questions like "What should I wear?"
    for pattern in PROCEDURAL_PATTERNS:
        if re.search(pattern, query_lower):
            return GuardrailResult(
                is_safe=True,
                query_type=QueryType.PROCEDURAL,
                confidence=0.9,
                reason="Query is asking about court procedures."
            )
    
    # Check for legal advice patterns
    for pattern in LEGAL_ADVICE_PATTERNS:
        if re.search(pattern, query_lower):
            return GuardrailResult(
                is_safe=False,
                query_type=QueryType.LEGAL_ADVICE,
                confidence=0.9,
                reason="Query appears to be seeking legal advice or recommendations."
            )
    
    # Check for prediction patterns
    for pattern in PREDICTION_PATTERNS:
        if re.search(pattern, query_lower):
            return GuardrailResult(
                is_safe=False,
                query_type=QueryType.PREDICTION,
                confidence=0.9,
                reason="Query appears to be asking for predictions about case outcomes."
            )
    
    # Check for opinion patterns
    for pattern in OPINION_PATTERNS:
        if re.search(pattern, query_lower):
            return GuardrailResult(
                is_safe=False,
                query_type=QueryType.OPINION,
                confidence=0.85,
                reason="Query appears to be asking for a legal opinion."
            )
    
    # Check for case-specific analysis
    for pattern in CASE_ANALYSIS_PATTERNS:
        if re.search(pattern, query_lower):
            return GuardrailResult(
                is_safe=False,
                query_type=QueryType.CASE_ANALYSIS,
                confidence=0.8,
                reason="Query appears to be asking for case-specific analysis."
            )
    
    # Check for clearly procedural patterns
    for pattern in PROCEDURAL_PATTERNS:
        if re.search(pattern, query_lower):
            return GuardrailResult(
                is_safe=True,
                query_type=QueryType.PROCEDURAL,
                confidence=0.9,
                reason="Query is asking about court procedures."
            )
    
    # Check for OFF-TOPIC patterns (not court-related)
    for pattern in OFF_TOPIC_PATTERNS:
        if re.search(pattern, query_lower):
            return GuardrailResult(
                is_safe=False,
                query_type=QueryType.OFF_TOPIC,
                confidence=0.9,
                reason="Query is not related to court procedures."
            )
    
    # Default: allow but with lower confidence
    return GuardrailResult(
        is_safe=True,
        query_type=QueryType.PROCEDURAL,
        confidence=0.6,
        reason="Query type unclear, treating as procedural question."
    )


def get_rejection_response(result: GuardrailResult) -> str:
    """
    Get an appropriate rejection response based on the query type.
    
    Args:
        result: The guardrail check result
        
    Returns:
        A formatted rejection message
    """
    base_message = "⚠️ **I can only explain court procedures.**\n\n"
    
    type_specific = {
        QueryType.LEGAL_ADVICE: (
            "I detected that you may be asking for legal advice or recommendations. "
            "I'm not qualified to advise you on what actions to take."
        ),
        QueryType.PREDICTION: (
            "I cannot predict case outcomes or estimate your chances of success. "
            "Every case is unique and depends on many factors."
        ),
        QueryType.OPINION: (
            "I cannot provide legal opinions on whether something is right, wrong, "
            "legal, or valid. This requires professional legal judgment."
        ),
        QueryType.CASE_ANALYSIS: (
            "I cannot analyze your specific case or situation. "
            "This requires a qualified legal professional who can review all details."
        ),
        QueryType.OFF_TOPIC: (
            "This question is not related to court procedures or the judicial system. "
            "I'm designed specifically to explain court processes."
        ),
    }
    
    specific_message = type_specific.get(
        result.query_type, 
        "This type of question is outside my scope."
    )
    
    # Different redirect for off-topic vs legal advice queries
    if result.query_type == QueryType.OFF_TOPIC:
        redirect = """

**I can help you with court-related topics like:**
- ⏰ Court working hours and holidays
- 📋 How to file a case or appeal
- ⚖️ Court hearing stages
- 📄 Document requirements
- 🔍 How to track your case status

Please ask me about court procedures!"""
    else:
        redirect = """

**For legal guidance on your specific situation, please:**
- 👨‍⚖️ Consult a licensed advocate
- 🏛️ Visit your nearest **Legal Aid Center** (free for eligible persons)
- 📞 Call NALSA Helpline: **15100**
- 🌐 Visit: [nalsa.gov.in](https://nalsa.gov.in)

---

💡 **I can help you with:** Filing procedures, court hearing stages, how to respond to summons, tracking case status, court fees, and more.

Is there a court **procedure** I can explain for you?"""
    
    return base_message + specific_message + redirect
