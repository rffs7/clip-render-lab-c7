"""Caption stage.

Transcribes an input clip with word timestamps (faster-whisper),
writes an SRT sidecar and burns centered captions into the output
video. Generic interface: --input, --output, --language, --model,
--srt (optional; defaults to <output>.srt).
"""
import argparse, json, subprocess
from pathlib import Path

def ts(sec):
    ms = int(round(sec*1000)); h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--language", default="en")
    p.add_argument("--model", default="tiny")
    p.add_argument("--srt", default=None)
    a = p.parse_args()
    from faster_whisper import WhisperModel
    # Decode audio ourselves (ffmpeg -> 16 kHz mono wav -> float32 array)
    # so the stage does not depend on faster-whisper's bundled decoder.
    import tempfile, wave
    import numpy as np
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_path = tf.name
    subprocess.run(["ffmpeg","-y","-hide_banner","-i",a.input,
                    "-vn","-ac","1","-ar","16000",wav_path],
                   check=True, capture_output=True, text=True)
    with wave.open(wav_path) as wf:
        frames = wf.readframes(wf.getnframes())
    audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio, language=a.language, word_timestamps=True, vad_filter=False)
    segs, words = [], []
    for seg in segments:
        segs.append({"start_s": round(seg.start,3), "end_s": round(seg.end,3),
                     "text": seg.text.strip()})
        for w in (seg.words or []):
            words.append({"start_s": round(w.start,3), "end_s": round(w.end,3),
                          "word": w.word.strip()})
    srt_path = a.srt or (a.output + ".srt")
    Path(srt_path).parent.mkdir(parents=True, exist_ok=True)
    with open(srt_path, "w") as f:
        for i, s in enumerate(segs, 1):
            f.write(f"{i}\n{ts(s['start_s'])} --> {ts(s['end_s'])}\n{s['text']}\n\n")
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    if segs:
        style = ("FontName=DejaVu Sans,FontSize=28,Bold=1,"
                 "PrimaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=1,"
                 "Outline=3,Alignment=2,MarginV=220")
        vf = f"subtitles='{srt_path}':force_style='{style}'"
        cmd = ["ffmpeg","-y","-hide_banner","-i",a.input,"-vf",vf,
               "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",
               "-c:a","copy",a.output]
    else:  # no speech found: pass through re-encoded, empty SRT is the proof
        cmd = ["ffmpeg","-y","-hide_banner","-i",a.input,
               "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",
               "-c:a","aac","-b:a","160k",a.output]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    report = {"input": a.input, "model": a.model, "language": info.language,
              "language_probability": round(float(info.language_probability),3),
              "segments": segs, "words": words, "srt": srt_path}
    Path(a.output + ".caption.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in
          ("model","language","language_probability","segments")}, indent=2))
    print(f"words={len(words)}")

if __name__ == "__main__":
    main()
