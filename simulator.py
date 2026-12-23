"""Creates synthetic two-camera footage (overhead + side) with known outcomes."""
import cv2, numpy as np
from config import *

def arc(p0, p1, t):
    n = int(round(t * FPS))
    vz = (p1[2] - p0[2] + G * t * t / 2) / t
    for i in range(n):
        s = i / FPS
        yield (p0[0] + (p1[0]-p0[0])*s/t, p0[1] + (p1[1]-p0[1])*s/t, p0[2] + vz*s - G*s*s/2)

def shot(start, bounce, end, t1=0.8, t2=0.5):
    yield from arc(start, (*bounce, 0), t1)
    yield from arc((*bounce, 0), end, t2)

def script():
    """Four points. Expected winners: B, B, A, A."""
    A, B, A2, B2 = (3, 0.2, 2.6), (5, 23, 1), (3, 1, 1), (4, 22.5, 1)
    yield [shot(A, (5.5, 16), B), shot(B, (3, 4), A2), shot(A2, (9.0, 19), (9.8, 22, .6))]
    yield [shot(A, (6, 17), B), shot(B, (2, 5), (1.2, 2, 1.1)),
           arc((1.2, 2, 1.1), (.8, .5, 0), .5), arc((.8, .5, 0), (.6, -.5, .5), .3)]
    yield [shot(A, (5.5, 19.6), (6, 23, 1))]                       # serve fault
    yield [shot(A, (5, 15.5), B), arc(B, (4, NET, .6), .6),        # second serve, net
           arc((4, NET, .6), (4, 12.2, 0), .35), arc((4, 12.2, 0), (4, 12.3, .25), .25)]
    yield [shot(A, (6, 16.5), B2), shot(B2, (4, -0.9), (4, -2, .8))]

def background(h):
    return np.full((h, W, 3), (110, 80, 40), np.uint8)

def frames(seed=0):
    rng = np.random.default_rng(seed)
    top, side = background(TOP_H), background(SIDE_H)
    def line(a, b): cv2.line(top, tuple(map(int, top_px(*a))), tuple(map(int, top_px(*b))), (255,255,255), 2)
    for x in (0, WIDTH): line((x, 0), (x, LENGTH))
    for y in (0, LENGTH, NET): line((0, y), (WIDTH, y))
    for y in (NET-SERVICE, NET+SERVICE): line((0, y), (WIDTH, y))
    line((WIDTH/2, NET-SERVICE), (WIDTH/2, NET+SERVICE))
    cv2.line(side, (0, GROUND), (W, GROUND), (255,255,255), 2)
    cv2.line(side, tuple(map(int, side_px(NET, 0))), tuple(map(int, side_px(NET, .914))), (200,200,200), 2)
    for img in (top, side):                                        # ball-coloured distractors
        cv2.rectangle(img, (15, 10), (29, 24), (0,255,230), -1)
        cv2.rectangle(img, (W-60, 12), (W-20, 17), (0,255,230), -1)

    def render(p):
        t, s = top.copy(), side.copy()
        if p:
            for img, (u, v) in ((t, top_px(p[0], p[1])), (s, side_px(p[1], p[2]))):
                cv2.circle(img, (int(u*16), int(v*16)), 6*16, (0,255,230), -1, cv2.LINE_AA, 4)
        noise = lambda im: cv2.add(im, rng.integers(0, 8, im.shape, np.uint8))
        return noise(t), noise(s)

    for point in script():
        for segment in point:
            for p in segment:
                yield render(p)
        for _ in range(FPS):          # ball out of play between points
            yield render(None)
