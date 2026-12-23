"""Smart Tennis Court. Demo: python main.py | Own footage: see README."""
import argparse, csv, json
from pathlib import Path
import cv2, numpy as np
from config import *
from detector import BallDetector
from referee import Referee
import simulator

def video_pairs(top, side):
    a, b = cv2.VideoCapture(top), cv2.VideoCapture(side)
    if not (a.isOpened() and b.isOpened()): raise SystemExit("Cannot open videos")
    fps = a.get(cv2.CAP_PROP_FPS)
    if abs(fps - FPS) > 1: raise SystemExit(f"Set FPS in config.py to {fps:.0f}")
    while True:
        (ok1, f1), (ok2, f2) = a.read(), b.read()
        if not (ok1 and ok2): return
        yield f1, f2

def run(source, calib=None, out="output", show=False):
    Path(out).mkdir(exist_ok=True)
    top_det, side_det, ref = BallDetector(), BallDetector(), Referee()
    H_top = H_side = None
    if calib:
        c = json.loads(Path(calib).read_text())
        H_top = cv2.findHomography(np.float32(c["top_pixels"]), np.float32(c["top_metres"]))[0]
        H_side = cv2.findHomography(np.float32(c["side_pixels"]), np.float32(c["side_metres"]))[0]
    to_m = lambda H, p: cv2.perspectiveTransform(np.float32([[p]]), H)[0][0]
    writer, message, trail = None, "", []
    for n, (top, side) in enumerate(source):
        a, b = top_det.detect(top), side_det.detect(side)
        pos = None
        if a and b:
            if H_top is None:
                x, y, z = a[1]/S - MY, a[0]/S - MX, (GROUND - b[1])/S
            else:
                x, y = to_m(H_top, a); z = to_m(H_side, b)[1]
            pos = (float(x), float(y), float(z))
        before = len(ref.events)
        ref.update(n, pos)
        for e in ref.events[before:]:
            message = f"{e['call']}" + (f" - point {e['winner']}" if e['winner'] else "")
            print(f"{n/FPS:6.2f}s  {message:28s} x={e['x']:5.2f} y={e['y']:5.2f}  {e['score']}")
        trail = (trail + [a])[-20:]
        for p in trail:
            if p: cv2.circle(top, (int(p[0]), int(p[1])), 2, (0,200,255), -1)
        for img, p in ((top, a), (side, b)):
            if p: cv2.circle(img, (int(p[0]), int(p[1])), 11, (0,0,255), 2)
        view = cv2.vconcat([top, cv2.resize(side, (top.shape[1], side.shape[0]))])
        for i, text in enumerate((ref.score.text(), message)):
            cv2.putText(view, text, (60, 30 + 32*i), cv2.FONT_HERSHEY_SIMPLEX, .8, (255,255,255), 2)
        if writer is None:
            writer = cv2.VideoWriter(f"{out}/annotated.mp4", cv2.VideoWriter_fourcc(*"mp4v"),
                                     FPS, (view.shape[1], view.shape[0]))
        writer.write(view)
        if show:
            cv2.imshow("Smart Tennis Court", view)
            if cv2.waitKey(1000 // FPS) == ord("q"): break
    if writer: writer.release()
    with open(f"{out}/decisions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["frame","call","x","y","winner","score"])
        w.writeheader(); w.writerows(ref.events)
    return ref

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--top"); ap.add_argument("--side"); ap.add_argument("--calib")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()
    if a.top or a.side:
        if not (a.top and a.side and a.calib): ap.error("need --top, --side and --calib")
        source = video_pairs(a.top, a.side)
    else:
        source = simulator.frames()
    ref = run(source, a.calib, show=a.show)
    print("FINAL:", ref.score.text(), "| saved to output/")
