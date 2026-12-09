from __future__ import annotations

from datetime import datetime


def build_creator_review(result: dict, title: str, description: str, script: str, thumbnail_name: str | None, synthetic_realistic: str = "Não sei") -> dict:
    """Editorial pre-publication review. This is not a YouTube approval predictor."""
    scores = result.get("scores", {})
    dimensions = scores.get("dimensions", {})
    findings = []
    recommendations = []
    checks = []

    transcript = (result.get("transcript") or "").strip()
    script = (script or "").strip()
    effective_script = script or transcript
    repetition = int(scores.get("repetitive_content_index", 0) or 0)
    generic = (result.get("text") or {}).get("generic_phrase_matches", [])
    visual_diversity = float(dimensions.get("low_diversity", 0) or 0)
    transcript_available = bool(transcript)

    def check(name, status, detail):
        checks.append({"item": name, "status": status, "detail": detail})

    if title.strip():
        check("Título informado", "OK", f"Título preenchido ({len(title.strip())} caracteres).")
        if len(title.strip()) > 100:
            findings.append("O título ultrapassa 100 caracteres; considere deixá-lo mais direto.")
            recommendations.append("Encurte o título sem perder a promessa principal do vídeo.")
    else:
        check("Título informado", "PENDENTE", "Nenhum título foi fornecido para avaliação.")
        recommendations.append("Defina um título fiel ao conteúdo e que deixe clara a proposta da história.")

    if description.strip():
        check("Descrição informada", "OK", f"Descrição preenchida ({len(description.strip())} caracteres).")
    else:
        check("Descrição informada", "PENDENTE", "Nenhuma descrição foi fornecida.")
        recommendations.append("Escreva uma descrição original que contextualize a história e informe o espectador.")

    if synthetic_realistic == "Sim":
        check("Declaração de conteúdo sintético", "REVISAR", "Você indicou conteúdo realista gerado ou alterado por IA; verifique a opção de divulgação no YouTube Studio.")
        recommendations.append("Ao publicar, verifique se o vídeo exige a declaração de conteúdo alterado ou sintético no YouTube Studio.")
    elif synthetic_realistic == "Não":
        check("Declaração de conteúdo sintético", "INFORMADO", "Você informou que não há representação realista sintética/alterada que exija avaliação de divulgação.")
    else:
        check("Declaração de conteúdo sintético", "PENDENTE", "Não foi possível determinar; revise as regras de divulgação do YouTube.")
        recommendations.append("Revise se há cenas realistas de pessoas, lugares ou acontecimentos que possam exigir declaração de conteúdo sintético/alterado.")

    if thumbnail_name:
        check("Thumbnail fornecida", "OK", f"Arquivo recebido: {thumbnail_name}. A imagem não foi avaliada visualmente nesta versão.")
    else:
        check("Thumbnail", "PENDENTE", "Nenhuma thumbnail foi anexada.")
        recommendations.append("Prepare uma thumbnail legível, representativa e sem promessas enganosas.")

    if effective_script:
        check("Roteiro/transcrição", "OK", f"Texto disponível para análise ({len(effective_script.split())} palavras).")
        if len(effective_script.split()) < 120:
            findings.append("O texto fornecido é curto; confirme se representa o roteiro completo do vídeo.")
            recommendations.append("Confira se a história tem contexto, desenvolvimento e conclusão suficientes para a duração.")
    else:
        check("Roteiro/transcrição", "PENDENTE", "Não há roteiro informado nem transcrição disponível.")
        recommendations.append("Forneça o roteiro ou habilite uma transcrição válida para avaliar a narrativa.")

    if transcript_available:
        check("Áudio/transcrição", "OK", "Foi possível obter uma transcrição do áudio.")
    else:
        check("Áudio/transcrição", "ATENÇÃO", "A transcrição não ficou disponível; a avaliação de narração e conteúdo é limitada.")
        recommendations.append("Revise manualmente a narração, a pronúncia, o ritmo e a sincronização com as cenas.")

    if repetition >= 65:
        findings.append(f"O índice interno de sinais repetitivos está elevado ({repetition}/100). Isso não significa reprovação do YouTube.")
        recommendations.append("Compare este vídeo com os anteriores e torne a narrativa, os exemplos e a edição mais específicos e distintos.")
        check("Repetição detectada", "ATENÇÃO", f"Índice interno: {repetition}/100.")
    elif repetition >= 35:
        findings.append(f"Foram observados alguns sinais de repetição ({repetition}/100); vale revisar os trechos destacados na análise original.")
        recommendations.append("Revise trechos, cenas e estruturas que se repetem em outros vídeos do seu canal.")
        check("Repetição detectada", "REVISAR", f"Índice interno: {repetition}/100.")
    else:
        check("Repetição detectada", "OK", f"Índice interno: {repetition}/100; poucos sinais no escopo analisado.")

    if generic:
        findings.append("Foram encontradas expressões genéricas no texto: " + ", ".join(generic[:8]) + ".")
        recommendations.append("Substitua frases genéricas por detalhes concretos, acontecimentos, contexto e pontos de vista próprios.")

    if visual_diversity >= 65:
        findings.append("A amostra visual apresentou baixa diversidade. Cenas estáticas podem ser intencionais, mas precisam sustentar a narrativa.")
        recommendations.append("Verifique se cada imagem/cena acrescenta informação ou emoção e se acompanha o trecho narrado.")

    duration = float((result.get("video") or {}).get("duration_seconds", 0) or 0)
    if duration <= 0:
        check("Duração e mídia", "ATENÇÃO", "A duração não foi identificada corretamente.")
    else:
        check("Duração e mídia", "OK", f"Duração analisada: {duration:.1f} segundos.")

    if not recommendations:
        recommendations.append("Faça uma revisão humana final: confirme fatos, direitos de uso, coerência entre imagens e narração e valor entregue ao espectador.")

    # A readiness score is a transparent editorial checklist score, not a prediction of monetization.
    weights = {"title": 10, "description": 10, "thumbnail": 10, "script": 20, "transcript": 15, "repetition": 20, "media": 15}
    points = {
        "title": 10 if title.strip() and len(title.strip()) <= 100 else (5 if title.strip() else 0),
        "description": 10 if description.strip() else 0,
        "thumbnail": 10 if thumbnail_name else 0,
        "script": 20 if effective_script and len(effective_script.split()) >= 120 else (10 if effective_script else 0),
        "transcript": 15 if transcript_available else 5,
        "repetition": 20 if repetition < 35 else (12 if repetition < 65 else 4),
        "media": 15 if duration > 0 and visual_diversity < 65 else (8 if duration > 0 else 0),
    }
    readiness = round(sum(points.values()))
    status = "Boa preparação editorial" if readiness >= 80 else "Revisar antes de publicar" if readiness >= 55 else "Preparação incompleta"

    return {
        "report_type": "YouTube Creator — Pré-publicação",
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "video": result.get("video", {}),
        "metadata": {"title": title, "description": description, "script_provided": bool(script), "thumbnail": thumbnail_name, "realistic_synthetic_content": synthetic_realistic},
        "editorial_readiness_score": readiness,
        "status": status,
        "score_note": "Pontuação de checklist editorial do SlopDetector. Não prevê recomendação, aprovação ou monetização pelo YouTube.",
        "checks": checks,
        "findings": findings,
        "recommendations": list(dict.fromkeys(recommendations)),
        "original_analysis": {
            "repetitive_content_index": repetition,
            "repetitive_content_band": scores.get("band"),
            "dimensions": dimensions,
            "coverage": result.get("coverage", {}),
            "warnings": result.get("warnings", []),
        },
        "youtube_policy_reminders": [
            "Conteúdo feito com IA não é automaticamente inelegível para monetização.",
            "Conteúdo repetitivo, produzido em massa ou sem valor original pode apresentar risco na avaliação de monetização.",
            "Conteúdo sintético ou alterado realista pode exigir declaração no YouTube Studio.",
            "O relatório não verifica direitos autorais, fatos, adequação para anunciantes ou decisão final do YouTube."
        ]
    }
