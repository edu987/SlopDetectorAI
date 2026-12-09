"""Optional Hugging Face image classifier.

The model is opt-in and user-configurable. Do not interpret its output as proof.
The default model is a public image AI detector; model availability/labels can change.
"""
from functools import lru_cache

DEFAULT_MODEL="umm-maybe/AI-image-detector"

@lru_cache(maxsize=2)
def _load_pipeline(model_id):
    from transformers import pipeline
    return pipeline("image-classification", model=model_id, device=-1)

def analyze_synthetic_images(frames, enabled=False, model_id=DEFAULT_MODEL, max_images=12):
    if not enabled:
        return {"available":False,"enabled":False,"signal":0,"note":"Classificador opcional desativado."}
    try:
        from PIL import Image
        import cv2
        classifier=_load_pipeline(model_id)
        chosen=frames[:max_images]
        outputs=[]
        for item in chosen:
            rgb=cv2.cvtColor(item["frame"],cv2.COLOR_BGR2RGB)
            result=classifier(Image.fromarray(rgb))
            outputs.append(result)
        ai_scores=[]
        for result in outputs:
            for item in result:
                label=str(item["label"]).lower()
                if any(k in label for k in ["artificial","ai","generated","fake","synthetic"]):
                    ai_scores.append(float(item["score"]))
        signal=round(100*(sum(ai_scores)/len(ai_scores)),1) if ai_scores else 0
        return {"available":True,"enabled":True,"signal":signal,"sampled_images":len(outputs),
                "note":"Sinal de classificador experimental; sujeito a falsos positivos e falsos negativos.",
                "model":model_id}
    except Exception as exc:
        return {"available":False,"enabled":True,"signal":0,
                "note":f"Classificador não disponível: {type(exc).__name__}: {exc}","model":model_id}
