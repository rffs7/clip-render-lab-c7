"""Silence-cut stage.

Detects silent spans with ffmpeg silencedetect, writes a trimmed copy
(kept ranges concatenated) and a JSON report of kept/removed ranges.
Generic interface: --input, --output, --threshold-db, --min-silence,
--output-json (optional; defaults to <output>.silence.json).
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

def probe_duration(path):
    out = subprocess.check_output(
        ["ffprobe","-v","error","-show_entries","format=duration",
         "-of","csv=p=0",str(path)], text=True)
    return float(out.strip())

def detect_silences(path, threshold_db, min_silence):
    cmd = ["ffmpeg","-hide_banner","-i",str(path),
           "-af",f"silencedetect=noise={threshold_db}dB:d={min_silence}",
           "-f","null","-"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    starts = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", proc.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", proc.stderr)]
    silences, si = [], 0
    # pair starts/ends in order; trailing start without end closes at EOF
    for s in starts:
        e = ends[si] if si < len(ends) and ends[si] > s else None
        if e is not None:
            si += 1
        silences.append([s, e])
    return silences

def kept_ranges(duration, silences, pad=0.08):
    kept, cursor = [], 0.0
    for s, e in silences:
        e = duration if e is None else e
        ks, ke = cursor, max(cursor, s + pad)
        if ke - ks > 0.05:
            kept.append([round(ks,3), round(min(ke,duration),3)])
        cursor = duration if e >= duration - 0.01 else max(cursor, e - pad)
    if duration - cursor > 0.05:
        kept.append([round(cursor,3), round(duration,3)])
    return kept or [[0.0, round(duration,3)]]

def render_trimmed(inp, outp, kept):
    if len(kept) == 1 and kept[0][0] == 0.0:
        cmd = ["ffmpeg","-y","-hide_banner","-i",str(inp),
               "-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",
               "-c:a","aac","-b:a","160k",str(outp)]
    else:
        parts, labels = [], []
        for i,(s,e) in enumerate(kept):
            parts.append(f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS[v{i}]")
            parts.append(f"[0:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS[a{i}]")
            labels.append(f"[v{i}][a{i}]")
        fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(kept)}:v=1:a=1[v][a]"
        cmd = ["ffmpeg","-y","-hide_banner","-i",str(inp),"-filter_complex",fc,
               "-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast",
               "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",str(outp)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--threshold-db", type=float, default=-35.0)
    p.add_argument("--min-silence", type=float, default=0.35)
    p.add_argument("--output-json", default=None)
    a = p.parse_args()
    dur = probe_duration(a.input)
    sil = detect_silences(a.input, a.threshold_db, a.min_silence)
    kept = kept_ranges(dur, sil)
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    render_trimmed(a.input, a.output, kept)
    report = {"input": a.input, "duration_s": round(dur,3),
              "threshold_db": a.threshold_db, "min_silence_s": a.min_silence,
              "silences": [[s, e] for s,e in sil], "kept_ranges": kept,
              "kept_s": round(sum(e-s for s,e in kept),3),
              "removed_s": round(dur - sum(e-s for s,e in kept),3)}
    jp = a.output_json or (a.output + ".silence.json")
    Path(jp).write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
