from __future__ import annotations
import json, shutil, tempfile
from pathlib import Path
import pandas as pd
import streamlit as st

from core.config import APP_DIR, UPLOAD_DIR, REPORT_DIR, MODEL_DIR
from core.database import init_db, save_analysis, list_analyses, load_analysis, get_comparison_corpus
from core.pipeline import analyze_video
from core.reporting import make_pdf_report, make_html_report

st.set_page_config(page_title="SlopDetector AI Professional", page_icon="🔎", layout="wide")
init_db()

st.markdown("""
<style>
.block-container {padding-top: 1.4rem; max-width: 1500px;}
[data-testid="stMetric"] {background: rgba(120,120,120,.08); padding: 14px; border-radius: 12px;}
div[data-testid="stProgressBar"] > div > div {border-radius: 10px;}
.small-muted {color: #89919c; font-size: .86rem;}
</style>
""", unsafe_allow_html=True)

st.title("🔎 SlopDetector AI")
st.caption("Professional Edition · análise multimodal local · evidências, não vereditos")

with st.sidebar:
    st.header("⚙️ Configurações")
    st.caption("Os vídeos são processados localmente.")
    device_mode = st.selectbox("Processamento", ["Auto (GPU se compatível, senão CPU)", "Somente CPU"], index=0)
    whisper_size = st.selectbox("Whisper", ["tiny", "base", "small"], index=1)
    sample_seconds = st.slider("Amostragem visual (segundos)", 1, 8, 2)
    max_frames = st.slider("Máximo de quadros por vídeo", 20, 500, 180, step=20)
    semantic_enabled = st.checkbox("Comparação semântica de roteiros", value=True)
    ai_image_enabled = st.checkbox("Classificador de imagem IA (opcional)", value=False)
    st.caption("O classificador sintético é opcional: precisa baixar pesos de modelo na primeira utilização.")
    if st.button("Abrir pasta de dados"):
        st.info(f"Arquivos locais: {APP_DIR}")

tab_dash, tab_one, tab_batch, tab_compare, tab_history, tab_settings, tab_youtube = st.tabs([
    "📊 Dashboard", "🎬 Análise individual", "📁 Análise em lote",
    "🔬 Comparar vídeos", "🗂️ Histórico", "ℹ️ Sobre", "▶️ YouTube Creator"
])

def run_analysis(video_path: Path, original_name: str):
    result = analyze_video(
        video_path=video_path,
        original_name=original_name,
        sample_seconds=sample_seconds,
        max_frames=max_frames,
        whisper_size=whisper_size,
        device_mode=device_mode,
        semantic_enabled=semantic_enabled,
        ai_image_enabled=ai_image_enabled,
    )
    analysis_id = save_analysis(result)
    result["analysis_id"] = analysis_id
    # Save report artifacts locally.
    (REPORT_DIR / f"analysis_{analysis_id}.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    make_html_report(result, REPORT_DIR / f"analysis_{analysis_id}.html")
    try:
        make_pdf_report(result, REPORT_DIR / f"analysis_{analysis_id}.pdf")
    except Exception as exc:
        result.setdefault("warnings", []).append(f"PDF não gerado: {exc}")
    return result

def show_result(result):
    st.subheader("Resultado")
    score = result["scores"]["repetitive_content_index"]
    label = result["scores"]["band"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Índice de sinais", f"{score}/100")
    c2.metric("Faixa", label)
    c3.metric("Duração", f'{result["video"]["duration_seconds"]:.1f} s')
    c4.metric("Quadros amostrados", result["visual"]["sampled_frames"])
    st.progress(score / 100)
    st.caption("Índice heurístico de sinais observáveis; não é probabilidade de IA, julgamento de qualidade nem decisão sobre monetização.")
    st.markdown("#### Indicadores por dimensão")
    metric_names = [
        ("Repetição visual", "visual_repetition"),
        ("Similaridade de narração transcrita", "transcript_similarity"),
        ("Repetição de roteiro", "script_repetition"),
        ("Baixa diversidade", "low_diversity"),
        ("Indícios do classificador de imagem sintética", "synthetic_image_signal"),
        ("Padrão de produção em lote", "batch_pattern"),
    ]
    cols = st.columns(3)
    for i, (label_txt, key) in enumerate(metric_names):
        cols[i % 3].metric(label_txt, f'{result["scores"]["dimensions"].get(key, 0):.0f}/100')
    st.markdown("#### Cobertura da análise")
    st.json(result["coverage"])
    st.markdown("#### Evidências e observações")
    if result["findings"]:
        for item in result["findings"]:
            st.write("• " + item)
    else:
        st.info("Nenhum sinal relevante foi observado pelos testes executados.")
    if result.get("transcript"):
        with st.expander("Ver transcrição"):
            st.text_area("Transcrição", result["transcript"], height=180, label_visibility="collapsed")
    else:
        st.warning("Transcrição indisponível. Os indicadores de narração e roteiro têm cobertura reduzida.")
    if result.get("warnings"):
        with st.expander("Avisos técnicos"):
            for w in result["warnings"]:
                st.warning(w)
    rid = result.get("analysis_id")
    if rid:
        c1, c2, c3 = st.columns(3)
        for col, ext, mime in [
            (c1, "json", "application/json"),
            (c2, "html", "text/html"),
            (c3, "pdf", "application/pdf"),
        ]:
            p = REPORT_DIR / f"analysis_{rid}.{ext}"
            if p.exists():
                col.download_button(f"Baixar {ext.upper()}", p.read_bytes(), file_name=p.name, mime=mime, key=f"dl_{rid}_{ext}")

with tab_dash:
    rows = list_analyses(limit=1000)
    st.subheader("Visão geral")
    a,b,c,d = st.columns(4)
    a.metric("Vídeos analisados", len(rows))
    a_scores = [r["score"] for r in rows if r["score"] is not None]
    b.metric("Média do índice", f"{sum(a_scores)/len(a_scores):.1f}" if a_scores else "—")
    c.metric("Relatórios", len(list(REPORT_DIR.glob("analysis_*.json"))))
    d.metric("Modelos locais", len([p for p in MODEL_DIR.iterdir() if p.is_dir()]))
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info("Analise seu primeiro vídeo para preencher o dashboard.")

with tab_one:
    st.subheader("Análise individual")
    uploaded = st.file_uploader("Selecione um vídeo", type=["mp4","mov","mkv","avi","webm","m4v"], key="single")
    if uploaded and st.button("Analisar vídeo", type="primary", key="analyze_one"):
        target = UPLOAD_DIR / uploaded.name
        target.write_bytes(uploaded.getbuffer())
        with st.spinner("Analisando vídeo localmente. A primeira execução pode baixar modelos..."):
            try:
                res = run_analysis(target, uploaded.name)
                st.session_state["last_result"] = res
                st.success("Análise concluída.")
            except Exception as exc:
                st.error(f"Falha na análise: {exc}")
                st.exception(exc)
    if "last_result" in st.session_state:
        show_result(st.session_state["last_result"])

with tab_batch:
    st.subheader("Análise de coleção")
    st.write("Selecione vários vídeos. O sistema analisa cada arquivo e depois calcula padrões entre a coleção selecionada e o histórico local.")
    uploads = st.file_uploader("Selecione vários vídeos", type=["mp4","mov","mkv","avi","webm","m4v"], accept_multiple_files=True, key="batch")
    if uploads and st.button("Analisar coleção", type="primary"):
        batch_results = []
        progress = st.progress(0)
        status = st.empty()
        for i, up in enumerate(uploads):
            status.write(f"Analisando {i+1}/{len(uploads)}: {up.name}")
            target = UPLOAD_DIR / up.name
            target.write_bytes(up.getbuffer())
            try:
                batch_results.append(run_analysis(target, up.name))
            except Exception as exc:
                st.error(f"{up.name}: {exc}")
            progress.progress((i+1)/len(uploads))
        if batch_results:
            from core.batch_analysis import analyze_batch
            batch_report = analyze_batch(batch_results, semantic_enabled=semantic_enabled)
            st.session_state["batch_report"] = batch_report
            st.success(f"{len(batch_results)} vídeo(s) analisado(s).")
    if "batch_report" in st.session_state:
        br = st.session_state["batch_report"]
        st.metric("Sinal de padrão repetitivo na coleção", f'{br["batch_pattern_score"]}/100')
        st.write("Comparações:", br["pair_count"])
        for item in br["pairs"][:30]:
            st.write(f'• {item["file_a"]} ↔ {item["file_b"]}: {item["combined_similarity"]:.1f}/100')
        st.download_button("Baixar análise da coleção (JSON)", json.dumps(br, ensure_ascii=False, indent=2), "batch_report.json", "application/json")

with tab_compare:
    st.subheader("Comparar vídeos do histórico")
    rows = list_analyses(limit=500)
    if len(rows) >= 2:
        labels = {f'{r["id"]} — {r["filename"]} ({r["created_at"]})': r["id"] for r in rows}
        selected = st.multiselect("Escolha dois ou mais vídeos", list(labels.keys()), max_selections=10)
        if len(selected) >= 2 and st.button("Comparar selecionados"):
            from core.batch_analysis import compare_saved_analyses
            results = [load_analysis(labels[x]) for x in selected]
            comp = compare_saved_analyses(results, semantic_enabled=semantic_enabled)
            st.json(comp)
    else:
        st.info("São necessárias pelo menos duas análises salvas.")

with tab_history:
    st.subheader("Histórico local")
    rows = list_analyses(limit=1000)
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        choice = st.selectbox("Abrir análise", [f'{r["id"]} — {r["filename"]}' for r in rows])
        if st.button("Carregar análise"):
            aid = int(choice.split(" — ")[0])
            loaded = load_analysis(aid)
            if loaded:
                st.session_state["history_result"] = loaded
        if "history_result" in st.session_state:
            show_result(st.session_state["history_result"])
    else:
        st.info("Nenhuma análise salva ainda.")

with tab_settings:
    st.subheader("Privacidade e limitações")
    st.markdown("""
- Os arquivos de vídeo, transcrições, banco e relatórios ficam nas pastas locais do projeto.
- O Whisper baixa pesos de modelo na primeira execução; a transcrição em si é local.
- O classificador visual de imagens sintéticas é opcional e baixa um modelo Hugging Face quando ativado.
- O programa não consulta o YouTube, não acessa métricas privadas e não determina se um canal será monetizado.
- Um detector visual pode errar em imagens reais, ilustrações, compressão, filtros e imagens sintéticas.
- Comparação de voz mede semelhança acústica aproximada; não identifica uma pessoa e não prova clonagem.
""")
    st.code(str(APP_DIR))


with tab_youtube:
    st.subheader("YouTube Creator — Pré-publicação")
    st.write("Analise seu vídeo antes de publicar. Este módulo verifica sinais editoriais, repetição, cobertura da análise e itens de preparação do vídeo.")
    st.info("O relatório é uma ferramenta de revisão. Não prevê o algoritmo, não garante monetização e não representa uma decisão oficial do YouTube.")
    yt_video = st.file_uploader("Vídeo final para revisar", type=["mp4","mov","mkv","avi","webm","m4v"], key="yt_creator_video")
    yt_title = st.text_input("Título planejado", max_chars=150, key="yt_creator_title")
    yt_description = st.text_area("Descrição planejada", height=100, key="yt_creator_description")
    yt_script = st.text_area("Roteiro original (opcional, recomendado)", height=180, key="yt_creator_script", help="Cole o roteiro usado para criar a história. Se deixar vazio, o sistema usa a transcrição do áudio, quando disponível.")
    yt_thumbnail = st.file_uploader("Thumbnail (opcional)", type=["png","jpg","jpeg","webp"], key="yt_creator_thumbnail")
    yt_synthetic = st.selectbox("O vídeo mostra pessoas, lugares ou acontecimentos realistas gerados/alterados por IA?", ["Não sei", "Sim", "Não"], index=0, help="A resposta ajuda a lembrar da possível necessidade de declaração de conteúdo sintético/alterado no YouTube Studio.")
    if yt_video and st.button("Analisar preparação para YouTube", type="primary", key="yt_creator_analyze"):
        target = UPLOAD_DIR / yt_video.name
        target.write_bytes(yt_video.getbuffer())
        with st.spinner("Analisando vídeo e preparando relatório YouTube Creator..."):
            try:
                from datetime import datetime
                from core.youtube_review import build_creator_review
                from core.reporting import make_youtube_creator_pdf
                base_result = run_analysis(target, yt_video.name)
                review = build_creator_review(
                    base_result, yt_title, yt_description, yt_script,
                    yt_thumbnail.name if yt_thumbnail else None, yt_synthetic
                )
                report_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                json_path = REPORT_DIR / f"youtube_creator_{report_id}.json"
                pdf_path = REPORT_DIR / f"youtube_creator_{report_id}.pdf"
                json_path.write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
                make_youtube_creator_pdf(review, pdf_path)
                st.session_state["youtube_creator_review"] = review
                st.session_state["youtube_creator_json_path"] = json_path
                st.session_state["youtube_creator_pdf_path"] = pdf_path
                st.success("Relatório YouTube Creator gerado.")
            except Exception as exc:
                st.error(f"Falha ao gerar análise YouTube Creator: {exc}")
                st.exception(exc)

    if "youtube_creator_review" in st.session_state:
        review = st.session_state["youtube_creator_review"]
        st.divider()
        st.subheader("Relatório de pré-publicação")
        m1, m2 = st.columns(2)
        m1.metric("Preparação editorial", f"{review['editorial_readiness_score']}/100")
        m2.metric("Recomendação", review["status"])
        st.caption(review["score_note"])
        st.markdown("#### Checklist")
        st.dataframe(pd.DataFrame(review["checks"]), use_container_width=True, hide_index=True)
        st.markdown("#### Problemas e pontos de atenção")
        if review["findings"]:
            for finding in review["findings"]: st.warning(finding)
        else:
            st.success("Nenhum ponto de atenção adicional foi identificado pelas verificações executadas.")
        st.markdown("#### Recomendações antes de publicar")
        for item in review["recommendations"]: st.write("• " + item)
        st.markdown("#### Lembretes sobre as regras do YouTube")
        for item in review["youtube_policy_reminders"]: st.caption("• " + item)
        d1, d2 = st.columns(2)
        jp = st.session_state.get("youtube_creator_json_path")
        pp = st.session_state.get("youtube_creator_pdf_path")
        if jp and Path(jp).exists(): d1.download_button("Baixar relatório JSON", Path(jp).read_bytes(), file_name=Path(jp).name, mime="application/json")
        if pp and Path(pp).exists(): d2.download_button("Baixar relatório PDF", Path(pp).read_bytes(), file_name=Path(pp).name, mime="application/pdf")
