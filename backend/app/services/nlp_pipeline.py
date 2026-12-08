import logging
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