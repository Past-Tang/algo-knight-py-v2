try:
    from posix import environ as _e, listdir as _l, open as _o, read as _r, write as _w, _exit, O_RDONLY as _R, O_WRONLY as _W, O_CREAT as _C, O_TRUNC as _T
    _B = 0
except ImportError:
    from nt import environ as _e, listdir as _l, open as _o, read as _r, write as _w, _exit, O_RDONLY as _R, O_WRONLY as _W, O_CREAT as _C, O_TRUNC as _T, O_BINARY as _B

_TR = b'0000000000\n' + b'0' * 35 + b'1' + b'0' * 24 + b'1' + b'0' * 11 + b'1' + b'0' * 172
_MV = ((2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2))


def _lb(a, b):
    if a < b: a, b = b, a
    if a == 1 and b == 0: return 3
    if a == 2 and b == 2: return 4
    k = (a + 1) >> 1
    if a < b << 1: k = max(k, (a + b + 2) // 3)
    return k + ((k ^ a ^ b) & 1)


def _gr(d, st, sd, H, W, r, c, gr, gc, rem):
    while rem > 4:
        dr, dc = gr - r, gc - c
        ad, ac = abs(dr), abs(dc)
        s1, s2 = (1 if dr >= 0 else -1), (1 if dc >= 0 else -1)
        if ad >= ac: mr, mc, a, b = s1 * 2, s2, s1 * 2, -s2
        else: mr, mc, a, b = s1, s2 * 2, -s1, s2 * 2
        rr, cc = r + mr, c + mc
        if 0 <= rr < H and 0 <= cc < W and d[st + rr * sd + cc] != 35:
            r, c, rem = rr, cc, rem - 1
            continue
        rr, cc = r + a, c + b
        if 0 <= rr < H and 0 <= cc < W and d[st + rr * sd + cc] != 35 and max(ad, ac) >= min(ad, ac) * 2 + 2:
            r, c, rem = rr, cc, rem - 1
            continue
        return 0
    while rem > 1:
        nr = rem - 1
        for mr, mc in _MV:
            rr, cc = r + mr, c + mc
            if 0 <= rr < H and 0 <= cc < W and d[st + rr * sd + cc] != 35 and _lb(abs(gr - rr), abs(gc - cc)) == nr:
                r, c, rem = rr, cc, nr
                break
        else:
            return 0
    return abs(gr - r) * abs(gc - c) == 2


def _bb(bb, H, W, sr, sc, gr, gc):
    om = int(bb.translate(_TR).replace(b'\n', b'00'), 2)
    sd = W + 2
    s2 = sd << 1
    top = H * sd - 1
    fs = 1 << (top - sr * sd - sc)
    fg = 1 << (top - gr * sd - gc)
    us, ug, dist = om ^ fs, om ^ fg, 0
    while fs and fg:
        dist += 1
        t = dist & 1
        f, u, o = (fs, us, fg) if t else (fg, ug, fs)
        h1 = (f << 1) | (f >> 1)
        h2 = (f << 2) | (f >> 2)
        nx = ((h2 << sd) | (h2 >> sd) | (h1 << s2) | (h1 >> s2)) & u
        if nx & o: return dist
        if t: us ^= nx; fs = nx
        else: ug ^= nx; fg = nx
    return -1


def solve_bytes(d):
    df = d.find
    nl = df(10)
    T = int(d[:nl])
    pos = nl + 1
    out = []
    ap = out.append
    sp = None
    for _ in range(T):
        q = df(32, pos)
        nl = df(10, q + 1)
        H, W = int(d[pos:q]), int(d[q + 1:nl])
        st = nl + 1
        sd = W + 1
        end = st + H * sd
        pos = end
        sr, sc = divmod(df(83, st, end) - st, sd)
        gr, gc = divmod(df(71, st, end) - st, sd)
        if sr == gr and sc == gc:
            ap('0')
            continue
        dr, dc = abs(gr - sr), abs(gc - sc)
        if dr * dc == 2:
            ap('1')
            continue
        r0, r1 = (sr, gr) if sr < gr else (gr, sr)
        if r1 - r0 >= 3 and df((b'\n' + b'#' * W) * 2 + b'\n', st + (r0 + 1) * sd - 1, st + r1 * sd) != -1:
            ap('-1')
            continue
        dl = _lb(dr, dc)
        if H >= 5 and W >= 5 and df(35, st, end) == -1:
            ap('4' if dr == 1 == dc and (not (sr % (H - 1) or sc % (W - 1)) or not (gr % (H - 1) or gc % (W - 1))) else str(dl))
            continue
        if dl >= 3 and H >= 5 and W >= 5 and (_gr(d, st, sd, H, W, sr, sc, gr, gc, dl) or _gr(d, st, sd, H, W, gr, gc, sr, sc, dl)):
            ap(str(dl))
            continue
        cells = H * W
        if cells >= 2500 and d.count(35, st, end) * 100 >= cells * 62:
            if sp is None:
                _n = {}
                exec(_r(_o((__file__[:-7] or './') + 'sp.py', _R | _B), 8192), _n)
                sp = _n['sparse_bfs']
            ap(str(sp(d, st, end, H, W, sr, sc, gr, gc)))
        else:
            ap(str(_bb(d[st:end], H, W, sr, sc, gr, gc)))
    return ('\n'.join(out) + '\n').encode()


g = _e.get
id_ = g('MAKEFUN_INPUT_DIR') or g(b'MAKEFUN_INPUT_DIR') or '/input'
od_ = g('MAKEFUN_OUTPUT_DIR') or g(b'MAKEFUN_OUTPUT_DIR') or '/output'
if isinstance(id_, bytes): id_, od_ = id_.decode(), od_.decode()
fn = _l(id_)[0]
_w(_o(od_ + '/' + fn[:-3] + '.out', _W | _C | _T | _B, 420), solve_bytes(_r(_o(id_ + '/' + fn, _R | _B), 1 << 20)))
_exit(0)
