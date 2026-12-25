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


def _gr(b, sd, H, W, r, c, gr, gc, rem):
    while rem > 4:
        dr, dc = gr - r, gc - c
        ad, ac = abs(dr), abs(dc)
        s1 = 1 if dr >= 0 else -1
        s2 = 1 if dc >= 0 else -1
        if ad >= ac:
            if ad < 5: break
            p1r, p1c, p2r, p2c, ar, ac_, ok2 = s1 * 2, s2, s1 * 2, -s2, s1, s2 * 2, ad >= ac * 2 + 2
        else:
            if ac < 5: break
            p1r, p1c, p2r, p2c, ar, ac_, ok2 = s1, s2 * 2, -s1, s2 * 2, s1 * 2, s2, ac >= ad * 2 + 2
        rr, cc = r + p1r, c + p1c
        if 0 <= rr < H and 0 <= cc < W and b[rr * sd + cc] != 35:
            r, c, rem = rr, cc, rem - 1
            continue
        if ok2:
            rr, cc = r + p2r, c + p2c
            if 0 <= rr < H and 0 <= cc < W and b[rr * sd + cc] != 35:
                r, c, rem = rr, cc, rem - 1
                continue
        nr = rem - 1
        for mr, mc in ((ar, ac_), (p2r, p2c), (ar if ad < ac else -ar, ac_ if ad >= ac else -ac_)):
            rr, cc = r + mr, c + mc
            if 0 <= rr < H and 0 <= cc < W and b[rr * sd + cc] != 35 and _lb(abs(gr - rr), abs(gc - cc)) == nr:
                r, c, rem = rr, cc, nr
                break
        else:
            return 0
    while rem > 1:
        nr = rem - 1
        for mr, mc in _MV:
            rr, cc = r + mr, c + mc
            if 0 <= rr < H and 0 <= cc < W and b[rr * sd + cc] != 35 and _lb(abs(gr - rr), abs(gc - cc)) == nr:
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
        if dist & 1:
            h1 = (fs << 1) | (fs >> 1)
            h2 = (fs << 2) | (fs >> 2)
            nx = ((h2 << sd) | (h2 >> sd) | (h1 << s2) | (h1 >> s2)) & us
            if nx & fg: return dist
            us ^= nx
            fs = nx
        else:
            h1 = (fg << 1) | (fg >> 1)
            h2 = (fg << 2) | (fg >> 2)
            nx = ((h2 << sd) | (h2 >> sd) | (h1 << s2) | (h1 >> s2)) & ug
            if nx & fs: return dist
            ug ^= nx
            fg = nx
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
        b = d[st:end]
        bf = b.find
        sr, sc = divmod(bf(83), sd)
        gr, gc = divmod(bf(71), sd)
        if sr == gr and sc == gc:
            ap('0')
            continue
        dr, dc = abs(gr - sr), abs(gc - sc)
        if dr * dc == 2:
            ap('1')
            continue
        r0, r1 = (sr, gr) if sr < gr else (gr, sr)
        if r1 - r0 >= 3 and bf((b'\n' + b'#' * W) * 2 + b'\n', (r0 + 1) * sd - 1, r1 * sd) != -1:
            ap('-1')
            continue
        c0, c1 = (sc, gc) if sc < gc else (gc, sc)
        if c1 - c0 >= 3 and H >= 5:
            mo = (H >> 1) * sd
            j = bf(b'##', c0 + 1, c1)
            cw = None
            while j != -1:
                if b[mo + j] == 35 == b[mo + j + 1]:
                    if cw is None: cw = b'#' * H
                    if b[j::sd] == cw and b[j + 1::sd] == cw:
                        cw = 1
                        break
                j = bf(b'##', j + 1, c1)
            if cw == 1:
                ap('-1')
                continue
        dl = _lb(dr, dc)
        if H >= 5 and W >= 5 and bf(35) == -1:
            ap('4' if dr == 1 == dc and (not (sr % (H - 1) or sc % (W - 1)) or not (gr % (H - 1) or gc % (W - 1))) else str(dl))
            continue
        if dl == 2 and any(abs(gr - sr - a) * abs(gc - sc - b_) == 2 and 0 <= sr + a < H and 0 <= sc + b_ < W and b[(sr + a) * sd + sc + b_] != 35 for a, b_ in _MV):
            ap('2')
            continue
        if any(not any(0 <= r + a < H and 0 <= c + b_ < W and b[(r + a) * sd + c + b_] != 35 for a, b_ in _MV) for r, c in ((sr, sc), (gr, gc))):
            ap('-1')
            continue
        if dl >= 3 and H >= 5 and W >= 5 and (_gr(b, sd, H, W, sr, sc, gr, gc, dl) or _gr(b, sd, H, W, gr, gc, sr, sc, dl)):
            ap(str(dl))
            continue
        cells = H * W
        if cells >= 2500 and b.count(35) * 100 >= cells * 62:
            if sp is None:
                _n = {}
                exec(_r(_o((__file__[:-7] or './') + 'sp.py', _R | _B), 8192), _n)
                sp = _n['sparse_bfs']
            ap(str(sp(d, st, end, H, W, sr, sc, gr, gc)))
        else:
            ap(str(_bb(b, H, W, sr, sc, gr, gc)))
    return ('\n'.join(out) + '\n').encode()


g = _e.get
id_ = g('MAKEFUN_INPUT_DIR') or g(b'MAKEFUN_INPUT_DIR') or '/input'
od_ = g('MAKEFUN_OUTPUT_DIR') or g(b'MAKEFUN_OUTPUT_DIR') or '/output'
if isinstance(id_, bytes): id_, od_ = id_.decode(), od_.decode()
fn = _l(id_)[0]
_w(_o(od_ + '/' + fn[:-3] + '.out', _W | _C | _T | _B, 420), solve_bytes(_r(_o(id_ + '/' + fn, _R | _B), 1 << 20)))
_exit(0)
