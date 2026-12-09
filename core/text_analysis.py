import re
from collections import Counter
from functools import lru_cache
GENERIC_PHRASES=[
 "olá pessoal","não se esqueça de se inscrever","deixe seu like","neste vídeo",
 "vamos descobrir","você não vai acreditar","fica até o final","compartilhe com seus amigos",
 "hoje vamos falar sobre","antes de começar","se você ainda não"
]
def normalize(text):
    text=(text or "").lower()
    text=re.sub(r"https?://\S+"," ",text)
    text=re.sub(r"[^0-9a-záàâãéèêíïóôõöúüçñ\s]"," ",text)
    return re.sub(r"\s+"," ",text).strip()

def lexical_similarity(a,b):
    a,b=normalize(a),normalize(b)
    if not a or not b: return 0.0
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    mat=TfidfVectorizer(ngram_range=(1,2),min_df=1).fit_transform([a,b])
    return float(cosine_similarity(mat[0:1],mat[1:2])[0,0])

@lru_cache(maxsize=1)
def _semantic_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

def semantic_similarity(a,b):
    if not a or not b: return None
    try:
        model=_semantic_model()
        emb=model.encode([a,b],normalize_embeddings=True)
        import numpy as np
        return float(np.dot(emb[0],emb[1]))
    except Exception:
        return None

def analyze_text(text, semantic_enabled=True):
    cleaned=normalize(text)
    words=cleaned.split()
    sentences=[s.strip() for s in re.split(r"[.!?;\n]+",text or "") if len(s.strip())>12]
    unique_sentence_ratio=len(set(normalize(s) for s in sentences))/max(1,len(sentences))
    counts=Counter(words)
    repeated=max(0,sum(v-1 for v in counts.values()))/max(1,len(words))
    generic=[p for p in GENERIC_PHRASES if p in cleaned]
    # Repeated tokens are weak evidence; generic phrase frequency is deliberately capped.
    score=min(100, repeated*120 + max(0,1-unique_sentence_ratio)*55 + len(generic)*4)
    return {"word_count":len(words),"sentence_count":len(sentences),
            "unique_sentence_ratio":round(unique_sentence_ratio,3),
            "repeated_token_ratio":round(repeated,3),"generic_phrase_matches":generic,
            "generic_content_signal":round(min(100,len(generic)*12 + max(0,1-unique_sentence_ratio)*35),1),
            "script_repetition":round(score,1),
            "semantic_model_enabled":bool(semantic_enabled),
            "semantic_comparison_note":"Embeddings só são carregados quando comparações entre vídeos são executadas."}
