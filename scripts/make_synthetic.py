"""Generate a synthetic vertical test clip (no third-party media).

Three visually distinct segments (scene cuts), synthetic TTS speech
(espeak-ng when available, else tone bursts) separated by a silent gap
so silence-cut, scene-detect, face-score and caption stages all have
something real to measure. Usage: make_synthetic.py --output out.mp4
"""
import argparse, shutil, subprocess
from pathlib import Path

def run(cmd): subprocess.run(cmd, check=True, capture_output=True, text=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    out = Path(a.output); out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.parent / "synthetic_parts"; tmp.mkdir(exist_ok=True)
    # audio parts: speech, silence, speech (16s total timeline below)
    if shutil.which("espeak-ng"):
        run(["espeak-ng","-v","en","-s","150","-w",str(tmp/"s1.wav"),
             "Welcome back everyone, this is a synthetic test clip."])
        run(["espeak-ng","-v","en","-s","150","-w",str(tmp/"s2.wav"),
             "And here comes the big moment, watch this play."])
    else:
        for name, freq in (("s1.wav",440),("s2.wav",660)):
            run(["ffmpeg","-y","-f","lavfi","-i",
                 f"sine=frequency={freq}:sample_rate=22050:duration=3",
                 str(tmp/name)])
    # pad/trim speech to 5s each, 2s silence between -> 12s audio
    run(["ffmpeg","-y","-hide_banner",
         "-i",str(tmp/"s1.wav"),"-f","lavfi","-t","2",
         "-i","anullsrc=r=22050:cl=mono","-i",str(tmp/"s2.wav"),
         "-filter_complex",
         "[0:a]apad=whole_dur=5[a0];[2:a]apad=whole_dur=5[a2];"
         "[a0][1:a][a2]concat=n=3:v=0:a=1[a]",
         "-map","[a]","-ar","48000","-ac","2",str(tmp/"audio.wav")])
    # video: 5s testsrc2, 2s solid blue, 5s testsrc2 inverted-ish (hue shift)
    run(["ffmpeg","-y","-hide_banner",
         "-f","lavfi","-i","testsrc2=size=720x1280:rate=30:duration=5",
         "-f","lavfi","-i","color=c=blue:size=720x1280:rate=30:duration=2",
         "-f","lavfi","-i","testsrc2=size=720x1280:rate=30:duration=5",
         "-i",str(tmp/"audio.wav"),
         "-filter_complex",
         "[2:v]hue=h=120[v2];[0:v][1:v][v2]concat=n=3:v=1:a=0[v]",
         "-map","[v]","-map","3:a","-shortest",
         "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",
         "-c:a","aac","-b:a","160k","-ar","48000","-ac","2",str(out)])
    print(f"synthetic clip written: {out}")

if __name__ == "__main__":
    main()
