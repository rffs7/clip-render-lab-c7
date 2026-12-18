# clip-render-lab

Experimentos de processamento de vídeo vertical: render, loudness,
detecção de cenas, corte de silêncio, score de reação e legendas.
Código genérico de pipeline, sem mídia de terceiros — os testes geram
vídeo sintético localmente no runner e os artifacts contêm só essa
prova sintética.

## Estrutura

- `.github/workflows/ci.yml` — prova de render via `workflow_dispatch`
  (duração e preset), vídeo 1080×1920 com loudnorm ~-14 LUFS.
- `.github/workflows/pipeline.yml` — pipeline completo sobre clipe
  sintético gerado no runner (TTS sintético + cortes de cena + gap de
  silêncio): silence-cut, scene-detect, face-score e caption.
- `.github/workflows/autoclip-llm.yml` — LLM local pequeno (Ollama)
  escolhendo o melhor momento de uma transcrição fictícia.
- `.github/workflows/metadata-probe.yml` — metadados de uma URL pública
  via yt-dlp `--skip-download` (sem baixar mídia).
- `scripts/` — etapas reais do pipeline:
  - `make_synthetic.py` — gera o clipe sintético de teste.
  - `silence_cut.py` — ffmpeg silencedetect + concat dos trechos mantidos.
  - `scene_detect.py` — PySceneDetect (fallback: ffmpeg scene filter).
  - `face_score.py` — OpenCV Haar + movimento entre frames, JSON por amostra.
  - `caption.py` — faster-whisper (word timestamps), SRT + legenda queimada.
- `experiments/` — notas dos experimentos.

## Uso

Dispare os workflows manualmente na aba Actions. Artifacts de prova
ficam disponíveis por tempo limitado na página da execução.
