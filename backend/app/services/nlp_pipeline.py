import logging
import re
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer

logger = logging.getLogger(__name__)

_VECTOR_DIM = 384
_LEXICAL_VECTORIZER = HashingVectorizer(
    n_features=_VECTOR_DIM,
    alternate_sign=False,
    norm=None,
    stop_words="english",
    ngram_range=(1, 2),
    token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z+#.]{1,}\b",
)

_SKILL_PATTERN = re.compile(
    r"\b("
    r"python|java|javascript|typescript|c\+\+|c#|sql|nosql|html|css|bash|"
    r"react|next\.js|node\.js|express|fastapi|django|flask|streamlit|gradio|"
    r"postgresql|mysql|mongodb|sqlite|supabase|redis|firebase|"
    r"pytorch|tensorflow|keras|scikit-learn|pandas|numpy|spacy|nltk|opencv|"
    r"langchain|langgraph|crewai|faiss|rag|llm|gemini|openai|hugging\s?face|transformers|"
    r"docker|kubernetes|aws|gcp|azure|git|github|linux|ci/cd|rest\s?api|graphql|"
    r"tableau|power\s?bi|excel|seo|sem|crm|salesforce|hubspot|google\s?analytics|"
    r"marketing|branding|finance|accounting|audit|sap|agile|scrum"
    r")\b",
    re.IGNORECASE,
)


def get_embedding(text: str) -> list[float]:
    try:
        if not text or not text.strip():
            return [0.0] * _VECTOR_DIM

        vec = _LEXICAL_VECTORIZER.transform([text]).toarray()[0].astype(np.float64)
        norm = float(np.linalg.norm(vec))
        if norm == 0.0:
            return [0.0] * _VECTOR_DIM

        return (vec / norm).tolist()
    except Exception as e:
        logger.exception("Failed to generate lexical embedding: %s", e)
        return [0.0] * _VECTOR_DIM


def extract_entities(text: str) -> list[str]:
    if not text:
        return []
    matches = _SKILL_PATTERN.findall(text)
    seen = {}
    for m in matches:
        key = m.strip().lower()
        if key not in seen:
            seen[key] = m.strip()
    return list(seen.values())