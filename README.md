
## 🖥️ Captura de tela

![SlopDetector AI Professional](screenshots/inicio.png)
![SlopDetector AI Professional](screenshots/you.png)

# SlopDetector AI — Professional Edition

Aplicativo local de análise exploratória de vídeos. Inclui análise individual e em lote, comparação com histórico, transcrição local, análise visual, comparação lexical, classificador visual opcional e relatórios HTML/PDF/JSON.

## Requisitos
- Windows 10/11 64-bit
- Python 3.12 x64
- Recomendado: 16 GB RAM e espaço livre para modelos
- Internet na primeira instalação e para baixar modelos

## Instalação
1. Extraia o ZIP para uma pasta simples, por exemplo `C:\SlopDetectorAI_Professional`.
2. Dê dois cliques em `iniciar.bat`.
3. Aguarde a instalação.
4. O navegador abrirá no endereço local indicado pelo Streamlit.
5. Para executar os testes automatizados, use `testar.bat`.

## Corrige o erro do Whisper
A dependência PyAV está fixada em `av==12.3.0`, versão compatível com a chamada `av.open(..., metadata_errors="ignore")` usada pelo Faster-Whisper 1.1.1. Se você já tinha um ambiente virtual antigo, exclua a pasta `venv` e execute novamente `iniciar.bat`.

## O que está implementado
- Extração de quadros por amostragem.
- Hash perceptual DCT próprio e sinal de repetição visual (sem dependência ImageHash).
- Extração de áudio via FFmpeg e transcrição Faster-Whisper local.
- Análise textual básica e detecção de expressões genéricas.
- Comparação lexical e opcionalmente semântica de transcrições com o histórico local.
- Comparação aproximada de hashes visuais e perfil acústico agregado entre vídeos; não identifica locutores.
- Análise individual e análise em lote.
- Classificador opcional de imagens sintéticas via Hugging Face, configurável no código.
- Pontuação heurística e dimensões separadas.
- Histórico SQLite.
- Relatórios HTML, PDF e JSON.
- Testes automatizados unitários.

## Limitações honestas
- A detecção de imagem sintética é experimental, opcional e pode não funcionar se o modelo padrão mudar, não estiver disponível ou tiver rótulos inesperados. Não prova geração por IA.
- O perfil acústico agregado compara textura espectral aproximada; não identifica locutores, pessoas ou clonagem.
- Comparação semântica opcional usa Sentence Transformers e baixa o modelo multilíngue na primeira execução em que for acionada.
- Detecção de conteúdo genérico é baseada em expressões e repetição textual, não em julgamento humano.
- “Produção em massa” é um sinal exploratório de semelhança entre arquivos selecionados, não prova de automação.
- Não consulta YouTube, não estima monetização e não substitui análise editorial.
- A pontuação não é probabilidade de IA nem avaliação oficial de políticas da plataforma.

## Privacidade
Os vídeos, transcrições, relatórios e banco ficam no computador. A instalação e o download dos modelos exigem internet. A execução da análise é local.


## Novo menu: YouTube Creator

A aba **YouTube Creator** revisa um vídeo antes da publicação. Ela reutiliza a análise multimodal local e permite informar título, descrição, roteiro, thumbnail e se há conteúdo realista sintético/alterado. Gera relatórios PDF e JSON com checklist, pontos de atenção e recomendações editoriais.

A pontuação é um checklist interno de preparação editorial; não prevê recomendações do algoritmo, não garante aprovação no Programa de Parcerias e não substitui a revisão das políticas oficiais do YouTube. O programa não verifica automaticamente direitos autorais, fatos, adequação para anunciantes ou a qualidade visual da thumbnail nesta versão.

O `requirements.txt` também fixa `pyarrow==17.0.0` para manter compatibilidade com `numpy==1.26.4` e evitar o conflito de importação relatado no Streamlit.
