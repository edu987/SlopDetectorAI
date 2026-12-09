from pathlib import Path
import tempfile
from core.media import read_video
from core.visual import analyze_visual
from core.transcription import transcribe
from core.text_analysis import analyze_text, lexical_similarity, semantic_similarity
from core.synthetic_detector import analyze_synthetic_images
from core.scoring import calculate_scores
from core.database import get_comparison_corpus

def analyze_video(video_path, original_name=None, sample_seconds=2, max_frames=180,
                  whisper_size="base", device_mode="Auto (GPU se compatível, senão CPU)",
                  semantic_enabled=True, ai_image_enabled=False):
    warnings=[]
    media=read_video(video_path,sample_seconds,max_frames)
    visual=analyze_visual(media["frames"])
    transcript,audio=transcribe(video_path,whisper_size,device_mode)
    if not audio.get("available"):
        warnings.append(audio.get("reason","Transcrição indisponível."))
    text=analyze_text(transcript,semantic_enabled)
    synthetic=analyze_synthetic_images(media["frames"],enabled=ai_image_enabled)
    if ai_image_enabled and not synthetic.get("available"):
        warnings.append(synthetic.get("note","Classificador visual indisponível."))
    corpus=get_comparison_corpus()
    best_text=0.0
    best_semantic=0.0
    best_file=None
    best_visual=0.0
    visual_match=None
    for old in corpus:
        if transcript and old["transcript"]:
            sim=lexical_similarity(transcript,old["transcript"])*100
            if sim>best_text: best_text=sim; best_file=old["filename"]
            if semantic_enabled:
                sem=semantic_similarity(transcript,old["transcript"])
                if sem is not None: best_semantic=max(best_semantic,sem*100)
        if old["visual_hashes"]:
            from core.batch_analysis import _hash_similarity
            sim=_hash_similarity(visual["frame_hashes"],old["visual_hashes"])
            if sim>best_visual: best_visual=sim; visual_match=old["filename"]
    # Avoid semantic model downloads automatically in the first-run path. The switch
    # controls whether the advanced semantic model is offered during collection comparisons.
    transcript_comparison=max(best_text,best_semantic) if semantic_enabled and best_semantic else best_text
    scores=calculate_scores(visual,text,transcript_comparison,synthetic)
    coverage={
      "video_frames":True,"visual_analysis":True,
      "audio_extraction_and_transcription":bool(audio.get("available")),
      "script_analysis":bool(transcript),
      "cross_video_comparison":bool(corpus),
      "synthetic_image_classifier":bool(synthetic.get("available")),
      "semantic_model":bool(semantic_enabled and best_semantic>0),
    }
    findings=[]
    if visual["visual_repetition"]>=30: findings.append("Quadros consecutivos semelhantes foram encontrados na amostra.")
    if visual["low_diversity"]>=55: findings.append("A amostra apresenta baixa diversidade visual; formatos com cenas estáticas podem ser legítimos.")
    if best_text>=70: findings.append(f"A transcrição tem alta similaridade lexical com vídeo anterior: {best_file}.")
    if best_visual>=80: findings.append(f"As imagens amostradas são muito semelhantes às de vídeo anterior: {visual_match}.")
    if text["generic_phrase_matches"]: findings.append("Expressões genéricas detectadas: "+", ".join(text["generic_phrase_matches"]))
    if synthetic.get("available") and synthetic.get("signal",0)>=70:
        findings.append("O classificador opcional indicou sinais de imagem sintética; resultado inconclusivo e sujeito a erros.")
    if not transcript: findings.append("Transcrição indisponível; indicadores de áudio e roteiro têm cobertura reduzida.")
    return {
      "video":{"filename":original_name or Path(video_path).name,"duration_seconds":media["duration_seconds"],
               "width":media["width"],"height":media["height"],"fps":media["fps"],
               "source_frame_count":media["frame_count"]},
      "visual":visual,"audio":audio,"transcript":transcript,"text":text,
      "synthetic":synthetic,"comparison":{"transcript_similarity":round(best_text,1), "semantic_similarity":round(best_semantic,1),
       "transcript_match_file":best_file,"visual_similarity":round(best_visual,1),
       "visual_match_file":visual_match},
      "scores":scores,"coverage":coverage,"findings":findings,"warnings":warnings
    }
