import os
import json, numpy as np
d = json.load(open(os.environ.get('WORK','.')+'/blobs.json'))
B = np.array([(66, 393), (118, 396), (162, 398), (201, 400), (246, 404)], float)
C = ['b', 'o', 'o', 'b', 'b']
res = []
for f in d:
    bl = [b for b in f['b'] if b[5] >= 10]
    best = None
    for p in bl:
        for q in bl:
            if q[1] <= p[1] + 3: continue
            for i in range(5):
                for j in range(i + 1, 5):
                    if C[i] != p[0] or C[j] != q[0]: continue
                    s = (q[1] - p[1]) / (B[j, 0] - B[i, 0])
                    if not (0.7 < s < 2.6): continue
                    tx = p[1] - s * B[i, 0]
                    ty = (p[2] + q[2]) / 2 - s * (B[i, 1] + B[j, 1]) / 2
                    inl = 0; err = 0
                    for k in range(5):
                        px, py = s * B[k, 0] + tx, s * B[k, 1] + ty
                        tol = 4 * s
                        m = [abs(b[1] - px) + abs(b[2] - py) for b in bl if b[0] == C[k]]
                        if m and min(m) < tol:
                            inl += 1; err += min(m)
                    sc = inl - err / 100
                    if best is None or sc > best[0]:
                        best = (sc, inl, s, tx, ty)
    if best and best[1] >= 3:
        res.append([f['t'], best[2], best[3], best[4], best[1]])
    else:
        res.append([f['t'], None, None, None, best[1] if best else 0])
# fill gaps by nearest valid
arr = res
valid = [k for k, r in enumerate(arr) if r[1] is not None]
for k, r in enumerate(arr):
    if r[1] is None:
        nk = min(valid, key=lambda v: abs(v - k))
        r[1:4] = arr[nk][1:4]
S = np.array([[r[1], r[2], r[3]] for r in arr])
# 5-tap median per channel
from scipy.signal import medfilt
Sm = np.stack([medfilt(S[:, c], 5) for c in range(3)], 1)
json.dump({'t': [r[0] for r in arr], 'T': Sm.tolist(), 'inl': [r[4] for r in arr]}, open(os.environ.get('WORK','.')+'/track.json', 'w'))
print('frames', len(arr), 'invalid', len(arr) - len(valid))
prev = None
for k, r in enumerate(arr):
    s = Sm[k, 0]
    if prev is not None and abs(s - prev) > 0.03:
        print(f"{r[0]:.2f} s {prev:.2f}->{s:.2f} inl {r[4]}")
    prev = s
