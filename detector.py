"""Colour proposals + a small neural network that decides which blob is the ball."""
import cv2, numpy as np
from config import HSV_LO, HSV_HI

def patch(mask, x, y, w, h):
    side = max(w, h) + 4
    canvas = np.zeros((side, side), np.uint8)
    ox, oy = (side-w)//2, (side-h)//2
    canvas[oy:oy+h, ox:ox+w] = mask[y:y+h, x:x+w]
    return cv2.resize(canvas, (16, 16)).astype(np.float32).ravel() / 255

def train(n=3000, seed=1):
    rng = np.random.default_rng(seed)
    X, Y = [], []
    for i in range(n):
        m = np.zeros((64, 64), np.uint8)
        ball = i % 2 == 0
        a, b = int(rng.integers(4, 12)), int(rng.integers(1, 4))
        if ball:
            cv2.circle(m, (32, 32), a, 255, -1, cv2.LINE_AA)
        elif i % 4 == 1:
            cv2.rectangle(m, (32-a, 32-a), (32+a, 32+a), 255, -1)
        else:
            cv2.rectangle(m, (32-3*a//2-4, 32-b), (32+3*a//2+4, 32+b), 255, -1)
        X.append(patch(m, *cv2.boundingRect(m)))
        Y.append([1, 0] if ball else [0, 1])
    net = cv2.ml.ANN_MLP_create()
    net.setLayerSizes(np.array([256, 32, 2]))
    net.setActivationFunction(cv2.ml.ANN_MLP_SIGMOID_SYM, 1, 1)
    net.setTrainMethod(cv2.ml.ANN_MLP_BACKPROP, 0.001, 0.1)
    net.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER, 200, 1e-6))
    cv2.setRNGSeed(seed)
    net.train(np.array(X), cv2.ml.ROW_SAMPLE, np.array(Y, np.float32))
    return net

class BallDetector:
    def __init__(self):
        self.net, self.last = train(), None
        self.lo, self.hi, self.max_size = HSV_LO, HSV_HI, 40

    def detect(self, frame):
        mask = cv2.inRange(cv2.cvtColor(frame, cv2.COLOR_BGR2HSV), self.lo, self.hi)
        found = []
        for c in cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
            x, y, w, h = cv2.boundingRect(c)
            if w < 4 or h < 4 or w > self.max_size or h > self.max_size:
                continue
            out = self.net.predict(patch(mask, x, y, w, h)[None])[1][0]
            if out[0] > out[1]:
                m = cv2.moments(mask[y:y+h, x:x+w], binaryImage=True)
                found.append((x + m["m10"]/m["m00"], y + m["m01"]/m["m00"], out[0]-out[1]))
        if not found:
            self.last = None
            return None
        key = (lambda f: np.hypot(f[0]-self.last[0], f[1]-self.last[1])) if self.last else (lambda f: -f[2])
        self.last = min(found, key=key)[:2]
        return self.las
