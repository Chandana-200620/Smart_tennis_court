"""Live cameras or video files.
  python live.py 0                      one webcam: ball tracking preview (click ball to tune colour)
  python live.py video.mp4              one video: ball tracking preview
  python live.py 0 1                    top + side cameras: line calls and score
  python live.py top.mp4 side.mp4       same from two synchronised videos
"""
import argparse, json, time
from pathlib import Path
import cv2, numpy as np
from config import *
from detector import BallDetector
from referee import Referee

def open_source(s):
    cap = cv2.VideoCapture(int(s) if s.isdigit() else s)
    if not cap.isOpened():
        raise SystemExit(f"Cannot open '{s}'. Check the file path, camera number and camera permission.")
    return cap

def click_points(frame, labels):
    points = []
    def on_mouse(event, x, y, *_):
        if event == cv2.EVENT_LBUTTONDOWN and len(points) < len(labels): points.append([x, y])
    cv2.namedWindow("Calibrate"); cv2.setMouseCallback("Calibrate", on_mouse)
    while len(points) < len(labels):
        view = frame.copy()
        for p in points: cv2.circle(view, p, 5, (0,0,255), -1)
        cv2.putText(view, "Click: " + labels[len(points)], (10, 30), 0, .7, (0,0,255), 2)
        cv2.imshow("Calibrate", view)
        if cv2.waitKey(20) == ord("q"): raise SystemExit("Calibration cancelled")
    cv2.destroyWindow("Calibrate")
    return points

def calibrate(top, side, path):
    c = {"top_pixels": click_points(top, ["near-left corner", "far-left corner", "far-right corner", "near-right corner"]),
         "top_metres": [[0,0], [0,LENGTH], [WIDTH,LENGTH], [WIDTH,0]],
         "side_pixels": click_points(side, ["near baseline, ground", "far baseline, ground",
                                            "1 m above far baseline", "1 m above near baseline"]),
         "side_metres": [[0,0], [LENGTH,0], [LENGTH,1], [0,1]]}
    Path(path).write_text(json.dumps(c))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("sources", nargs="+", help="camera number or video file (one or two)")
    ap.add_argument("--calib", default="calibration.json")
  
