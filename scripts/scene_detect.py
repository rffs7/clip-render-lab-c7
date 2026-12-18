"""Scene-detect stage.

Lists scene cuts / shot boundaries as JSON timestamps. Uses
PySceneDetect (ContentDetector) when installed, otherwise falls back
to the ffmpeg scene-select filter. Generic interface: --input,
--threshold, --output-json.
"""
import argparse, json, re, subprocess
from pathlib import Path

def via_pyscenedetect(path, threshold):
    from scenedetect import detect, ContentDetector
    # ContentDetector threshold is ~0-255 scale; map 0..1 -> 10..60
    scenes = detect(str(path), ContentDetector(threshold=10 + threshold*50))
    return [{"start_s": round(s.get_seconds(),3), "end_s": round(e.get_seconds(),3)}
            for s,e in scenes]

def via_ffmpeg(path, threshold):
    cmd = ["ffmpeg","-hide_banner","-i",str(path),
           "-filter:v", f"select='gt(scene,{threshold})',showinfo",
           "-f","null","-"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    cuts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", proc.stderr)]
    dur = float(subprocess.check_output(
        ["ffprobe","-v","error","-show_entries","format=duration",
         "-of","csv=p=0",str(path)], text=True).strip())
    bounds = [0.0] + cuts + [round(dur,3)]
    return [{"start_s": bounds[i], "end_s": bounds[i+1]}
            for i in range(len(bounds)-1)]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--threshold", type=float, default=0.4)
    p.add_argument("--output-json", required=True)
    a = p.parse_args()
    try:
        scenes, engine = via_pyscenedetect(a.input, a.threshold), "pyscenedetect"
    except Exception as exc:  # ImportError or detector failure -> ffmpeg
        print(f"pyscenedetect unavailable ({exc}); falling back to ffmpeg")
        scenes, engine = via_ffmpeg(a.input, a.threshold), "ffmpeg-scene"
    report = {"input": a.input, "engine": engine, "threshold": a.threshold,
              "scene_count": len(scenes), "scenes": scenes,
              "cuts_s": [s["start_s"] for s in scenes[1:]]}
    Path(a.output_json).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output_json).write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
