"""Court and camera geometry (metres). y = along court, x = across (singles), z = height."""
LENGTH, WIDTH, NET, SERVICE = 23.77, 8.23, 11.885, 6.40
BALL_R = 0.033
S, MX, MY = 36, 3.0, 2.0          # simulator: pixels per metre and margins
W = int((LENGTH + 2 * MX) * S)
TOP_H, SIDE_H, GROUND = int((WIDTH + 2 * MY) * S), 280, 250
FPS, G = 60, 9.81
HSV_LO, HSV_HI = (25, 100, 100), (45, 255, 255)   # tennis-ball yellow

def top_px(x, y): return ((y + MX) * S, (x + MY) * S)
def side_px(y, z): return ((y + MX) * S, GROUND - z * S)
