import cv2, numpy as np, json, sys
cap = cv2.VideoCapture(sys.argv[1])
fps = cap.get(cv2.CAP_PROP_FPS)
out = []
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    if True:
        sm = cv2.resize(fr, (360, 640))
        hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
        h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        orange = ((h <= 14) | (h >= 172)) & (s > 140) & (v > 150)
        blue = (h >= 95) & (h <= 112) & (s > 120) & (v > 120)
        blobs = []
        for col, m in (("o", orange), ("b", blue)):
            m = m.astype(np.uint8)
            m[:250] = 0  # ignore sky/top
            n, lab, st, cen = cv2.connectedComponentsWithStats(m)
            for k in range(1, n):
                x, y, w, hh, a = st[k]
                if a < 6 or w < 4: continue
                if w < hh * 1.3: continue
                blobs.append([col, float(x + w / 2), float(y + hh), float(w), float(hh), int(a)])
        out.append({"t": i / fps, "b": blobs})
    i += 1
json.dump(out, open(sys.argv[2], "w"))
print(len(out), fps)
