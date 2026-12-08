import numpy as np
from app.services.nlp_pipeline import get_embedding

def cos(a, b):
    a = np.array(a, dtype="float32")
    b = np.array(b, dtype="float32")
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

similar = cos(get_embedding("python fastapi langchain rag"),
              get_embedding("python fastapi langchain"))
unrelated = cos(get_embedding("python fastapi langchain rag"),
                get_embedding("accounting audit taxation finance"))
print("similar:", round(similar, 3), "unrelated:", round(unrelated, 3))
assert similar > unrelated + 0.2, "embedding does not separate related and unrelated text"
print("OK")