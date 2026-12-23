"""Writes sample_top.mp4 and sample_side.mp4 to try the video-input mode."""
import cv2, simulator
from config import *
four = cv2.VideoWriter_fourcc(*"mp4v")
a = cv2.VideoWriter("sample_top.mp4", four, FPS, (W, TOP_H))
b = cv2.VideoWriter("sample_side.mp4", four, FPS, (W, SIDE_H))
for top, side in simulator.frames():
    a.write(top); b.write(side)
a.release(); b.release()
