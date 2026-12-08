"""Minimal PLY reader and plate-frame alignment for the 3D surfaces (numpy only)."""
import numpy as np

_T = {"float": "f4", "float32": "f4", "double": "f8", "float64": "f8", "uchar": "u1", "uint8": "u1", "char": "i1",
      "int8": "i1", "short": "i2", "int16": "i2", "ushort": "u2", "uint16": "u2", "int": "i4", "int32": "i4",
      "uint": "u4", "uint32": "u4"}


def read_ply(path):
    """Return vertices (N x 3) and triangle faces (M x 3, may be empty) of a binary little-endian or ASCII PLY."""
    b = open(path, "rb").read()
    end = b.index(b"end_header") + len(b"end_header")
    while b[end:end + 1] in (b"\r", b"\n"):
        end += 1
    head = b[:end].decode("latin1").splitlines()
    fmt = next(l.split()[1] for l in head if l.startswith("format"))
    elems, cur = [], None
    for l in head:
        p = l.split()
        if p[:1] == ["element"]:
            cur = [p[1], int(p[2]), []]; elems.append(cur)
        elif p[:1] == ["property"]:
            cur[2].append(p[1:])
    off, V, F = end, None, np.zeros((0, 3), int)
    if fmt == "ascii":
        rows = b[end:].decode("latin1").split("\n")
        for name, n, props in elems:
            blk = rows[:n]; rows = rows[n:]
            if name == "vertex":
                names = [q[-1] for q in props]
                a = np.array([[float(x) for x in r.split()[:len(names)]] for r in blk])
                V = a[:, [names.index("x"), names.index("y"), names.index("z")]]
            elif name == "face":
                F = np.array([[int(x) for x in r.split()[1:4]] for r in blk if r.strip()])
        return V, F
    for name, n, props in elems:
        if name == "vertex":
            dt = np.dtype([(q[-1], "<" + _T[q[0]]) for q in props])
            v = np.frombuffer(b, dt, count=n, offset=off); off += dt.itemsize * n
            V = np.c_[v["x"], v["y"], v["z"]].astype(float)
        elif name == "face":
            (_, cnt_t, idx_t, _), = props
            cs, isz = np.dtype("<" + _T[cnt_t]).itemsize, np.dtype("<" + _T[idx_t]).itemsize
            rec = np.dtype([("c", "<" + _T[cnt_t]), ("i", "<" + _T[idx_t], (3,))])
            assert cs + 3 * isz == rec.itemsize
            f = np.frombuffer(b, rec, count=n, offset=off); off += rec.itemsize * n
            F = f["i"].astype(int)
    return V, F


def plate_frame(V, iters=300, tol=0.25, seed=0):
    """Fit the plate plane (RANSAC), rotate it to z = 0 with the bead side up, centre x/y on the plate
    and align the seams with the y axis. Returns the transformed vertices."""
    rng = np.random.default_rng(seed)
    best, bi = None, 0
    for _ in range(iters):
        p = V[rng.choice(len(V), 3, replace=False)]
        n = np.cross(p[1] - p[0], p[2] - p[0]); nn = np.linalg.norm(n)
        if nn < 1e-9:
            continue
        n /= nn; d = np.abs((V - p[0]) @ n); k = (d < tol).sum()
        if k > bi:
            bi, best = k, (n, p[0])
    n, p0 = best
    inl = np.abs((V - p0) @ n) < tol
    c = V[inl].mean(0); _, _, vt = np.linalg.svd(V[inl] - c, full_matrices=False); n = vt[2]
    e1 = vt[0] - (vt[0] @ n) * n; e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
    L = np.c_[(V - c) @ e1, (V - c) @ e2, (V - c) @ n]
    pl = np.abs(L[:, 2]) < tol
    L[:, :2] -= (np.percentile(L[pl, :2], 1, axis=0) + np.percentile(L[pl, :2], 99, axis=0)) / 2
    mid = (np.abs(L[:, 0]) < 22) & (np.abs(L[:, 1]) < 22)  # inside the plate: the side walls do not count
    if np.percentile(L[mid, 2], 99.5) < -np.percentile(L[mid, 2], 0.5):   # beads stand above the plate
        L[:, 1:] = -L[:, 1:]                                              # flip, keeping a right-handed frame
    pl = np.abs(L[:, 2]) < tol                       # square the plate edges with the axes (smallest bounding box)
    xy = L[pl, :2]; best = (np.inf, 0.0)
    for a in np.radians(np.arange(0, 90, 0.25)):
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); q = xy @ R.T
        area = np.ptp(np.percentile(q, [1, 99], axis=0), axis=0).prod()
        best = min(best, (area, a))
    a = best[1]; R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); L[:, :2] = L[:, :2] @ R.T
    mid = (np.abs(L[:, 0]) < 22) & (np.abs(L[:, 1]) < 22)
    top = mid & (L[:, 2] > 0.8)                      # seams vertical (along y)
    if top.sum() > 50:                               # seams run along the axis where bead heights are not split into three bands
        hx = np.histogram(L[top, 0], bins=60)[0]; hy = np.histogram(L[top, 1], bins=60)[0]
        if (hx == 0).sum() < (hy == 0).sum():        # gaps between the three beads show up across x
            L[:, :2] = L[:, [1, 0]] * [1, -1]
    pl = np.abs(L[:, 2]) < tol
    L[:, :2] -= (np.percentile(L[pl, :2], 1, axis=0) + np.percentile(L[pl, :2], 99, axis=0)) / 2
    return L


def load_base(path):
    """Vertices in the plate frame, faces, and the x/y extent of the plate."""
    V, F = read_ply(path)
    L = plate_frame(V)
    pl = np.abs(L[:, 2]) < 0.25
    ext = (np.percentile(L[pl, 0], [1, 99]), np.percentile(L[pl, 1], [1, 99]))
    return L, F, None, ext
