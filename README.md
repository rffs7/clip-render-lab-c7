# clip-render-lab

Experimentos de processamento de vídeo vertical: render, loudness,
detecção de cenas, corte de silêncio e legendas. Código genérico de
pipeline, sem mídia de terceiros — os testes geram vídeo sintético
localmente no runner.

## Estrutura

- `.github/workflows/ci.yml` — prova de render via `workflow_dispatch`
  (parâmetros: duração e preset), gera vídeo 1080×1920 com loudnorm
  ~-14 LUFS, confere com ffprobe e publica artifact temporário.
- `scripts/` — etapas do pipeline (placeholders documentados):
  `silence_cut.py`, `scene_detect.py`, `face_score.py`, `caption.py`.
- `experiments/` — notas e amostras sintéticas dos experimentos.

## Uso

Dispare o workflow manualmente na aba Actions escolhendo duração e
preset. O artifact com o vídeo de teste fica disponível por tempo
limitado na página da execução.
