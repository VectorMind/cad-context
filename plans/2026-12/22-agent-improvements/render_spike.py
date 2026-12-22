"""Spike: numpy z-buffer contact sheet. mesh file -> PNG."""

import sys
import time

import numpy as np
import trimesh
from PIL import Image, ImageDraw

VIEWS = {
    "front": ((0, -1, 0), (0, 0, 1)),
    "right": ((1, 0, 0), (0, 0, 1)),
    "top": ((0, 0, 1), (0, 1, 0)),
    "iso": ((1, -1, 0.8), (0, 0, 1)),
}


def cam(d, up):
    d = np.array(d, float)
    d /= np.linalg.norm(d)
    r = np.cross(up, d)
    r /= np.linalg.norm(r)
    return np.stack([r, np.cross(d, r), d])


def raster(tri, s, chunk=4_000_000):
    z = np.full(s * s, -np.inf)
    idx = np.full(s * s, -1)
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (
        c[:, 0] - a[:, 0]
    )
    y0 = np.clip(np.ceil(tri[:, :, 1].min(1) - 0.5), 0, s).astype(int)
    y1 = np.clip(np.floor(tri[:, :, 1].max(1) - 0.5), -1, s - 1).astype(int)
    t = np.flatnonzero((np.abs(area) > 1e-9) & (y1 >= y0))
    n = (y1 - y0 + 1)[t]
    r = np.repeat(t, n)
    y = y0[r] + np.arange(len(r)) - np.repeat(np.cumsum(n) - n, n)
    yc = y + 0.5
    xl = np.full(len(r), np.inf)
    xr = -xl
    for i, j in ((0, 1), (1, 2), (2, 0)):
        p, q = tri[r, i], tri[r, j]
        dy = q[:, 1] - p[:, 1]
        k = (
            (np.minimum(p[:, 1], q[:, 1]) <= yc)
            & (yc <= np.maximum(p[:, 1], q[:, 1]))
            & (dy != 0)
        )
        x = p[:, 0] + (yc - p[:, 1]) * (q[:, 0] - p[:, 0]) / np.where(dy == 0, 1, dy)
        xl = np.where(k, np.minimum(xl, x), xl)
        xr = np.where(k, np.maximum(xr, x), xr)
    k = xr >= xl
    r, y, xl, xr = r[k], y[k], xl[k], xr[k]
    x0 = np.clip(np.ceil(xl - 0.5), 0, s).astype(int)
    x1 = np.clip(np.floor(xr - 0.5), -1, s - 1).astype(int)
    k = x1 >= x0
    r, y, x0, n = r[k], y[k], x0[k], (x1 - x0 + 1)[k]
    A = (
        (b[:, 2] - a[:, 2]) * (c[:, 1] - a[:, 1])
        - (c[:, 2] - a[:, 2]) * (b[:, 1] - a[:, 1])
    ) / np.where(area == 0, 1, area)
    B = (
        (c[:, 2] - a[:, 2]) * (b[:, 0] - a[:, 0])
        - (b[:, 2] - a[:, 2]) * (c[:, 0] - a[:, 0])
    ) / np.where(area == 0, 1, area)
    cs = np.cumsum(n)
    st = 0
    while st < len(n):
        base = cs[st - 1] if st else 0
        en = max(st + 1, np.searchsorted(cs, base + chunk))
        m = n[st:en]
        R = np.repeat(r[st:en], m)
        X = np.repeat(x0[st:en], m) + np.arange(len(R)) - np.repeat(np.cumsum(m) - m, m)
        Y = np.repeat(y[st:en], m)
        st = en
        d = a[R, 2] + A[R] * (X + 0.5 - a[R, 0]) + B[R] * (Y + 0.5 - a[R, 1])
        p = Y * s + X
        o = np.lexsort((d, p))
        p, d, R = p[o], d[o], R[o]
        last = np.r_[p[1:] != p[:-1], True]
        p, d, R = p[last], d[last], R[last]
        w = d > z[p]
        z[p[w]] = d[w]
        idx[p[w]] = R[w]
    return z.reshape(s, s), idx.reshape(s, s)


def view(mesh, name, s, ss=2):
    S = s * ss
    R = cam(*VIEWS[name])
    c = mesh.bounds.mean(0)
    rad = np.linalg.norm(mesh.extents) / 2
    V = (mesh.vertices - c) @ R.T
    q = V.copy()
    q[:, 0] = S / 2 + V[:, 0] / rad * S * 0.47
    q[:, 1] = S / 2 - V[:, 1] / rad * S * 0.47
    z, i = raster(q[mesh.faces], S)
    N = mesh.face_normals @ R.T
    L = np.array([-0.35, 0.5, 0.8])
    L /= np.linalg.norm(L)
    img = np.full((S, S, 3), 255.0)
    m = i >= 0
    sh = 0.35 + 0.65 * np.clip(N @ L, 0, 1)
    img[m] = sh[i[m]][:, None] * np.array([150, 180, 215])
    # edges: silhouette, depth step, normal break
    e = np.zeros((S, S), bool)
    nn = np.zeros((S, S, 3))
    nn[m] = N[i[m]]
    zz = np.where(m, z, -1e9)
    for ax in (0, 1):
        a = [slice(None)] * 2
        b = [slice(None)] * 2
        a[ax] = slice(1, None)
        b[ax] = slice(None, -1)
        a, b = tuple(a), tuple(b)
        e[a] |= (np.abs(zz[a] - zz[b]) > rad * 0.04) | (
            ((nn[a] * nn[b]).sum(-1) < 0.85) & m[a] & m[b]
        )
    img[e] = 30
    return Image.fromarray(img.astype(np.uint8)).resize((s, s), Image.LANCZOS)


def sheet(path, out, s=480):
    mesh = trimesh.load_mesh(path)
    im = Image.new("RGB", (2 * s, 2 * s), "white")
    d = ImageDraw.Draw(im)
    for k, n in enumerate(VIEWS):
        im.paste(view(mesh, n, s), ((k % 2) * s, (k // 2) * s))
        d.text(((k % 2) * s + 8, (k // 2) * s + 8), n, fill=(0, 0, 0))
    d.text(
        (s + 8, 2 * s - 18),
        "bbox {} mm".format(" x ".join(f"{e:.1f}" for e in mesh.extents)),
        fill=(0, 0, 0),
    )
    im.save(out)
    return mesh


if __name__ == "__main__":
    t = time.time()
    m = sheet(sys.argv[1], sys.argv[2])
    print(
        sys.argv[1].split("/")[-1], len(m.faces), "tris", round(time.time() - t, 2), "s"
    )
