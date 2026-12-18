"""Face-score stage.

Samples frames from an input clip, detects faces (OpenCV Haar cascade
bundled with opencv-python-headless) and scores each sample so editors
can find reaction peaks: face presence/size plus inter-frame motion as
an expression-change proxy. Emits JSON. Generic interface: --input,
--fps, --output-json.
"""
import argparse, json
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--fps", type=float, default=2.0)
    p.add_argument("--output-json", required=True)
    a = p.parse_args()
    import cv2
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    cap = cv2.VideoCapture(a.input)
    if not cap.isOpened():
        raise SystemExit(f"cannot open {a.input}")
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / a.fps)))
    samples, prev_gray, idx = [], None, 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % step == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            small = cv2.resize(gray, (gray.shape[1]//2, gray.shape[0]//2))
            faces = cascade.detectMultiScale(small, 1.1, 5, minSize=(30,30))
            h, w = small.shape
            areas = [int(fw*fh) for (_,_,fw,fh) in faces] if len(faces) else []
            face_ratio = (max(areas)/(w*h)) if areas else 0.0
            motion = 0.0
            if prev_gray is not None and prev_gray.shape == small.shape:
                motion = float(cv2.absdiff(small, prev_gray).mean()) / 255.0
            prev_gray = small
            score = round(min(1.0, face_ratio*4 + motion*2), 4)
            samples.append({"t_s": round(idx/src_fps,3),
                            "face_count": int(len(faces)),
                            "largest_face_ratio": round(float(face_ratio),4),
                            "motion": round(motion,4), "score": score})
        idx += 1
    cap.release()
    peak = max(samples, key=lambda s: s["score"]) if samples else None
    report = {"input": a.input, "engine": "opencv-haar+motion",
              "sample_fps": a.fps, "samples": samples, "peak": peak,
              "frames_with_face": sum(1 for s in samples if s["face_count"]>0)}
    Path(a.output_json).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output_json).write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in
          ("engine","sample_fps","peak","frames_with_face")}, indent=2))
    print(f"samples={len(samples)}")

if __name__ == "__main__":
    main()
