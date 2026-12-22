try:
    from posix import (
        environ as _e, listdir as _l, open as _o, read as _r,
        write as _w, _exit, O_RDONLY as _R, O_WRONLY as _W, O_CREAT as _C, O_TRUNC as _T,
    )
    _B = 0
except ImportError:
    from nt import (
        environ as _e, listdir as _l, open as _o, read as _r,
        write as _w, _exit, O_RDONLY as _R, O_WRONLY as _W, O_CREAT as _C, O_TRUNC as _T,
        O_BINARY as _B,
    )

_TR = (
    b'0000000000\n00000'
    b'0000000000000000'
    b'0000000000000010'
    b'0000000000000000'
    b'0000000100000000'
    b'0001000000000000'
    + b'0' * 160
)
_MV = ((2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2))


def _lb(dr, dc):
    if dr < 0: dr = -dr
    if dc < 0: dc = -dc
    if dr < dc: dr, dc = dc, dr
    if dr == 1 and dc == 0: return 3
    if dr == 2 and dc == 2: return 4
    k = (dr + 1) >> 1
    if dr < (dc << 1):
        k2 = (dr + dc + 2) // 3
        if k2 > k: k = k2
    return k + ((k ^ dr ^ dc) & 1)


def _greedy(data, st, H, W, sr, sc, gr, gc, d, pmin):
    sd = W + 1
    r, c, rem = sr, sc, d
    while rem > 1:
        nr = rem - 1
        dr, dc = gr - r, gc - c
        ad = -dr if dr < 0 else dr
        ac = -dc if dc < 0 else dc
        sr1 = 1 if dr >= 0 else -1
        sc1 = 1 if dc >= 0 else -1
        sr2, sc2 = sr1 << 1, sc1 << 1
        if (ad >= ac) ^ pmin:
            r0, c0, r1, c1, r2, c2, r3, c3 = r + sr2, c + sc1, r + sr2, c - sc1, r + sr1, c + sc2, r - sr1, c + sc2
        else:
            r0, c0, r1, c1, r2, c2, r3, c3 = r + sr1, c + sc2, r - sr1, c + sc2, r + sr2, c + sc1, r + sr2, c - sc1
        if 0 <= r0 < H and 0 <= c0 < W and data[st + r0 * sd + c0] != 35:
            ar = gr - r0
            if ar < 0: ar = -ar
            ac2 = gc - c0
            if ac2 < 0: ac2 = -ac2
            if ar < ac2: ar, ac2 = ac2, ar
            if nr >= 5 or not ((ar == 1 and ac2 == 0) or (ar == 2 and ac2 == 2)):
                k = (ar + 1) >> 1
                if ar < (ac2 << 1):
                    k2 = (ar + ac2 + 2) // 3
                    if k2 > k: k = k2
                if (k ^ ar ^ ac2) & 1: k += 1
            else:
                k = 3 if ar == 1 else 4
            if k == nr:
                r, c, rem = r0, c0, nr
                continue
        moved = False
        for rr, cc in ((r1, c1), (r2, c2), (r3, c3)):
            if 0 <= rr < H and 0 <= cc < W and data[st + rr * sd + cc] != 35:
                ar = gr - rr
                if ar < 0: ar = -ar
                ac2 = gc - cc
                if ac2 < 0: ac2 = -ac2
                if ar < ac2: ar, ac2 = ac2, ar
                if nr >= 5 or not ((ar == 1 and ac2 == 0) or (ar == 2 and ac2 == 2)):
                    k = (ar + 1) >> 1
                    if ar < (ac2 << 1):
                        k2 = (ar + ac2 + 2) // 3
                        if k2 > k: k = k2
                    if (k ^ ar ^ ac2) & 1: k += 1
                else:
                    k = 3 if ar == 1 else 4
                if k == nr:
                    r, c, rem, moved = rr, cc, nr, True
                    break
        if not moved:
            return False
    dr = gr - r
    if dr < 0: dr = -dr
    dc = gc - c
    if dc < 0: dc = -dc
    return (dr == 2 and dc == 1) or (dr == 1 and dc == 2)


def _sparse_bfs(data, st, end, H, W, sr, sc, gr, gc):
    sw = W + 4
    pad = b'\x00' * (2 * sw + 2)
    grid = bytearray(pad + data[st:end - 1].replace(b'\n', b'\x00\x00\x00\x00') + pad)
    si = (sr + 2) * sw + sc + 2
    gi = (gr + 2) * sw + gc + 2
    sw2 = sw << 1
    ms = (-sw2 - 1, -sw2 + 1, -sw - 2, -sw + 2, sw - 2, sw + 2, sw2 - 1, sw2 + 1)
    grid[si] = 1
    grid[gi] = 2
    fs, fg, dist = [si], [gi], 0

    while fs and fg:
        if len(fs) <= len(fg):
            me, opp = 1, 2
            cur = fs
            is_s = True
        else:
            me, opp = 2, 1
            cur = fg
            is_s = False
        if len(cur) == 1:
            u = cur[0]
            while True:
                dist += 1
                nxt = 0
                cnt = 0
                for d in ms:
                    v = u + d
                    val = grid[v]
                    if val > 35:
                        grid[v] = me
                        if cnt == 0:
                            nxt = v
                            cnt = 1
                        else:
                            if cnt == 1:
                                nf = [nxt, v]
                            else:
                                nf.append(v)
                            cnt += 1
                    elif val == opp:
                        return dist
                if cnt == 1:
                    u = nxt
                    continue
                if cnt == 0:
                    return -1
                if is_s:
                    fs = nf
                else:
                    fg = nf
                break
            continue
        dist += 1
        nf = []
        app = nf.append
        for u in cur:
            for d in ms:
                v = u + d
                val = grid[v]
                if val > 35:
                    grid[v] = me
                    app(v)
                elif val == opp:
                    return dist
        if is_s:
            fs = nf
        else:
            fg = nf
    return -1


def _bitboard_bfs(bb, H, W, sr, sc, gr, gc):
    om = int(bb.translate(_TR).replace(b'\n', b'00'), 2)
    sd = W + 2
    sd2 = sd << 1
    top = H * sd - 1
    fs = 1 << (top - (sr * sd + sc))
    fg = 1 << (top - (gr * sd + gc))
    us, ug, dist = om ^ fs, om ^ fg, 0
    go_s = True
    while fs and fg:
        if (dist & 7) == 0:
            go_s = fs.bit_count() <= fg.bit_count()
        dist += 1
        if go_s:
            h1 = (fs << 1) | (fs >> 1)
            h2 = (fs << 2) | (fs >> 2)
            nx = ((h2 << sd) | (h2 >> sd) | (h1 << sd2) | (h1 >> sd2)) & us
            if nx & fg: return dist
            us ^= nx
            fs = nx
        else:
            h1 = (fg << 1) | (fg >> 1)
            h2 = (fg << 2) | (fg >> 2)
            nx = ((h2 << sd) | (h2 >> sd) | (h1 << sd2) | (h1 >> sd2)) & ug
            if nx & fs: return dist
            ug ^= nx
            fg = nx
    return -1


def _has_nb(data, st, sd, H, W, r, c):
    for mr, mc in _MV:
        nr = r + mr
        if 0 <= nr < H:
            nc = c + mc
            if 0 <= nc < W and data[st + nr * sd + nc] != 35:
                return True
    return False


def solve_bytes(data):
    df = data.find
    nl = df(10)
    T = int(data[:nl])
    pos = nl + 1
    out = []
    app = out.append
    mv = _MV

    for _ in range(T):
        sp = df(32, pos)
        nl = df(10, sp + 1)
        H, W = int(data[pos:sp]), int(data[sp + 1:nl])
        st = nl + 1
        sd = W + 1
        end = st + H * sd
        pos = end

        si = df(83, st, end) - st
        gi = df(71, st, end) - st
        sr, sc = divmod(si, sd)
        gr, gc = divmod(gi, sd)
        if sr == gr and sc == gc:
            app('0')
            continue

        dr = gr - sr
        if dr < 0: dr = -dr
        dc = gc - sc
        if dc < 0: dc = -dc
        if (dr == 2 and dc == 1) or (dr == 1 and dc == 2):
            app('1')
            continue

        rlo, rhi = (sr, gr) if sr < gr else (gr, sr)
        if rhi - rlo >= 3:
            w2 = b'\n' + b'#' * W
            if df(w2 + w2 + b'\n', st + (rlo + 1) * sd - 1, st + rhi * sd) != -1:
                app('-1')
                continue

        clo, chi = (sc, gc) if sc < gc else (gc, sc)
        if chi - clo >= 3 and H >= 5 and data.count(35, st, st + W) * 2 <= W:
            mid_off = (H >> 1) * sd
            j = df(b'##', st + clo + 1, st + chi)
            cut_v = False
            while j != -1:
                col_off = j - st
                if data[st + mid_off + col_off] == 35 and data[st + mid_off + col_off + 1] == 35:
                    ok = True
                    p = st + sd + col_off
                    for _ in range(1, H):
                        if data[p] != 35 or data[p + 1] != 35:
                            ok = False
                            break
                        p += sd
                    if ok:
                        cut_v = True
                        break
                j = df(b'##', j + 1, st + chi)
            if cut_v:
                app('-1')
                continue

        dl = _lb(dr, dc)
        if H >= 5 and W >= 5 and df(35, st, end) == -1:
            if dr == 1 and dc == 1 and (
                ((sr == 0 or sr == H - 1) and (sc == 0 or sc == W - 1))
                or ((gr == 0 or gr == H - 1) and (gc == 0 or gc == W - 1))
            ):
                app('4')
            else:
                app(str(dl))
            continue

        if dl == 2:
            hit = False
            for mr, mc in mv:
                nr, nc = sr + mr, sc + mc
                if 0 <= nr < H and 0 <= nc < W and data[st + nr * sd + nc] != 35:
                    ar = gr - nr
                    if ar < 0: ar = -ar
                    ac = gc - nc
                    if ac < 0: ac = -ac
                    if (ar == 2 and ac == 1) or (ar == 1 and ac == 2):
                        hit = True
                        break
            if hit:
                app('2')
                continue

        if not _has_nb(data, st, sd, H, W, sr, sc) or not _has_nb(data, st, sd, H, W, gr, gc):
            app('-1')
            continue

        if dl >= 3 and H >= 5 and W >= 5 and (
            _greedy(data, st, H, W, sr, sc, gr, gc, dl, False)
            or _greedy(data, st, H, W, gr, gc, sr, sc, dl, True)
        ):
            app(str(dl))
            continue

        cells = H * W
        if cells >= 2500 and data.count(35, st, end) * 100 >= cells * 78:
            app(str(_sparse_bfs(data, st, end, H, W, sr, sc, gr, gc)))
        else:
            app(str(_bitboard_bfs(data[st:end], H, W, sr, sc, gr, gc)))

    return ('\n'.join(out) + '\n').encode()


def main():
    g = _e.get
    id_ = g('MAKEFUN_INPUT_DIR') or g(b'MAKEFUN_INPUT_DIR') or '/input'
    od_ = g('MAKEFUN_OUTPUT_DIR') or g(b'MAKEFUN_OUTPUT_DIR') or '/output'
    if isinstance(id_, bytes):
        id_, od_ = id_.decode(), od_.decode()
    fn = _l(id_)[0]
    fd = _o(id_ + '/' + fn, _R | _B)
    data = _r(fd, 1 << 20)
    res = solve_bytes(data)
    fo = _o(od_ + '/' + fn[:-3] + '.out', _W | _C | _T | _B, 420)
    _w(fo, res)
    _exit(0)


if __name__ == '__main__':
    main()
