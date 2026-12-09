
from core.text_analysis import lexical_similarity, semantic_similarity
from core.visual import hash_distance

def _hash_similarity(a,b):
    if not a or not b: return 0.0
    aa=[int(x,16) for x in a]
    bb=[int(x,16) for x in b]
    scores=[]
    for x in aa:
        scores.append(max(1-hash_distance(x,y)/64 for y in bb))
    return sum(scores)/len(scores)*100 if scores else 0.0

def _audio_similarity(a,b):
    aa=a.get("audio",{}).get("acoustic_fingerprint")
    bb=b.get("audio",{}).get("acoustic_fingerprint")
    if not aa or not bb or len(aa)!=len(bb): return None
    import numpy as np
    x=np.asarray(aa,dtype=float); y=np.asarray(bb,dtype=float)
    denom=float(np.linalg.norm(x)*np.linalg.norm(y))
    if denom==0: return None
    return round(float(np.dot(x,y)/denom)*100,1)

def compare_two(a,b,semantic_enabled=False):
    ta=a.get("transcript",""); tb=b.get("transcript","")
    lexical=lexical_similarity(ta,tb)*100 if ta and tb else 0
    semantic=None
    if semantic_enabled and ta and tb:
        s=semantic_similarity(ta,tb)
        semantic=round(s*100,1) if s is not None else None
    visual=_hash_similarity(a.get("visual",{}).get("frame_hashes",[]),
                            b.get("visual",{}).get("frame_hashes",[]))
    acoustic=_audio_similarity(a,b)
    text_score=semantic if semantic is not None else lexical
    available=[visual,text_score]
    if acoustic is not None: available.append(acoustic)
    combined=sum(available)/len(available)
    return {"file_a":a.get("video",{}).get("filename",""),
            "file_b":b.get("video",{}).get("filename",""),
            "visual_similarity":round(visual,1),"transcript_similarity":round(lexical,1),
            "semantic_similarity":semantic,"acoustic_similarity":acoustic,
            "combined_similarity":round(combined,1)}

def analyze_batch(results, semantic_enabled=False):
    pairs=[]
    for i in range(len(results)):
        for j in range(i+1,len(results)):
            pairs.append(compare_two(results[i],results[j],semantic_enabled=semantic_enabled))
    high=sum(1 for p in pairs if p["combined_similarity"]>=70)
    score=round(100*high/max(1,len(pairs))) if pairs else 0
    return {"pair_count":len(pairs),"batch_pattern_score":score,"pairs":pairs,
            "interpretation":"Sinal exploratório de semelhança dentro da coleção; não prova produção em massa."}

def compare_saved_analyses(results, semantic_enabled=False):
    return analyze_batch(results,semantic_enabled=semantic_enabled)
