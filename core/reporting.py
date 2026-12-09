import html, json
from pathlib import Path

def make_html_report(result, path):
    r=result
    rows="".join(f"<tr><th>{html.escape(k)}</th><td>{v:.1f}/100</td></tr>" for k,v in r["scores"]["dimensions"].items())
    findings="".join(f"<li>{html.escape(x)}</li>" for x in r["findings"])
    doc=f"""<!doctype html><html lang="pt-br"><meta charset="utf-8"><title>SlopDetector Report</title>
    <style>body{{font:16px Arial;max-width:900px;margin:40px auto;padding:0 20px;color:#222}}table{{border-collapse:collapse;width:100%}}td,th{{padding:10px;border-bottom:1px solid #ddd;text-align:left}}.score{{font-size:42px;font-weight:bold}}</style>
    <h1>SlopDetector AI — Relatório</h1><h2>{html.escape(r['video']['filename'])}</h2>
    <div class="score">{r['scores']['repetitive_content_index']}/100</div><p>Faixa: {r['scores']['band']}</p>
    <p>Índice heurístico; não é probabilidade de IA nem julgamento de qualidade.</p>
    <h3>Indicadores</h3><table>{rows}</table><h3>Evidências</h3><ul>{findings}</ul>
    <h3>Cobertura</h3><pre>{html.escape(json.dumps(r['coverage'],ensure_ascii=False,indent=2))}</pre>
    <h3>Transcrição</h3><p>{html.escape(r.get('transcript','') or 'Indisponível')}</p></html>"""
    Path(path).write_text(doc,encoding="utf-8")

def make_pdf_report(result,path):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    styles=getSampleStyleSheet()
    story=[Paragraph("SlopDetector AI — Relatório",styles["Title"]),
           Paragraph(result["video"]["filename"],styles["Heading2"]),
           Paragraph(f"Índice de sinais: {result['scores']['repetitive_content_index']}/100 — {result['scores']['band']}",styles["Heading2"]),
           Paragraph("Índice heurístico; não é probabilidade de IA nem julgamento de qualidade.",styles["BodyText"]),
           Spacer(1,12),Paragraph("Indicadores",styles["Heading2"])]
    data=[["Dimensão","Pontuação"]]+[[k,f"{v:.1f}/100"] for k,v in result["scores"]["dimensions"].items()]
    table=Table(data,colWidths=[330,120])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#263445")),
      ("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),
      ("PADDING",(0,0),(-1,-1),7)]))
    story += [table,Spacer(1,12),Paragraph("Evidências",styles["Heading2"])]
    for finding in result["findings"]: story.append(Paragraph("• "+finding,styles["BodyText"]))
    story += [Spacer(1,12),Paragraph("Cobertura",styles["Heading2"])]
    for k,v in result["coverage"].items(): story.append(Paragraph(f"{k}: {v}",styles["BodyText"]))
    SimpleDocTemplate(str(path),pagesize=A4).build(story)


def make_youtube_creator_pdf(review, path):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name="SmallNote", parent=styles["BodyText"], fontSize=8, leading=11, textColor=colors.HexColor("#555555")))
    story=[Paragraph("SlopDetector AI — YouTube Creator",styles["Title"]),
           Paragraph("Relatório de pré-publicação",styles["Heading2"]),
           Paragraph(str(review.get("video",{}).get("filename","Vídeo")),styles["Heading3"]),
           Paragraph(f"Preparação editorial: {review.get('editorial_readiness_score',0)}/100 — {review.get('status','')}",styles["Heading2"]),
           Paragraph(review.get("score_note", ""),styles["SmallNote"]), Spacer(1,12)]
    data=[["Verificação","Status","Detalhe"]]
    for c in review.get("checks",[]):
        data.append([Paragraph(str(c.get("item","")),styles["BodyText"]), Paragraph(str(c.get("status","")),styles["BodyText"]), Paragraph(str(c.get("detail","")),styles["BodyText"])])
    table=Table(data,colWidths=[125,75,280],repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#263445")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP"),("PADDING",(0,0),(-1,-1),6)]))
    story += [table,Spacer(1,14),Paragraph("Problemas e pontos de atenção",styles["Heading2"])]
    for item in review.get("findings",[]) or ["Nenhum ponto de atenção adicional foi identificado pelas verificações executadas."]: story.append(Paragraph("• "+str(item),styles["BodyText"]))
    story += [Spacer(1,10),Paragraph("Recomendações",styles["Heading2"])]
    for item in review.get("recommendations",[]): story.append(Paragraph("• "+str(item),styles["BodyText"]))
    story += [Spacer(1,10),Paragraph("Lembretes sobre as regras do YouTube",styles["Heading2"])]
    for item in review.get("youtube_policy_reminders",[]): story.append(Paragraph("• "+str(item),styles["SmallNote"]))
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=36,leftMargin=36,topMargin=36,bottomMargin=36).build(story)
