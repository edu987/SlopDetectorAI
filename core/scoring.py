def calculate_scores(visual, text, transcript_comparison, synthetic, batch_score=0, audio_available=False):
    dims={
      "visual_repetition":float(visual.get("visual_repetition",0)),
      "transcript_similarity":float(transcript_comparison or 0),
      "script_repetition":float(text.get("script_repetition",0)),
      "low_diversity":float(visual.get("low_diversity",0)),
      "synthetic_image_signal":float(synthetic.get("signal",0) if synthetic.get("available") else 0),
      "batch_pattern":float(batch_score or 0),
    }
    # Core repetitive-content index excludes synthetic-image classifier: AI-generated content
    # is not inherently low quality or repetitive.
    weights={"visual_repetition":.25,"transcript_similarity":.20,"script_repetition":.20,
             "low_diversity":.15,"batch_pattern":.20}
    index=round(sum(dims[k]*w for k,w in weights.items()))
    band="Baixo" if index<25 else "Moderado" if index<50 else "Elevado" if index<75 else "Muito elevado"
    return {"repetitive_content_index":index,"band":band,"dimensions":dims,
            "synthetic_image_signal_separate":dims["synthetic_image_signal"],
            "weights":weights,
            "note":"Índice heurístico, não probabilidade de IA nem julgamento de qualidade."}
