import gc

gc.disable()
try:
    from posix import (
        environ as _env,
        listdir as _listdir,
        open as _open,
        read as _read,
        write as _write,
        close as _close,
        _exit,
        O_RDONLY as _ORD,
        O_WRONLY as _OWR,
        O_CREAT as _OCR,
        O_TRUNC as _OTR,
    )
    _O_BIN = 0
except ImportError:
    from nt import (
        environ as _env,
        listdir as _listdir,
        open as _open,
        read as _read,
        write as _write,
        close as _close,
        _exit,
        O_RDONLY as _ORD,
        O_WRONLY as _OWR,
        O_CREAT as _OCR,
        O_TRUNC as _OTR,
        O_BINARY as _O_BIN,
    )

# Prebuilt 256-byte ASCII -> binary-digit translation table (zero startup loop):
# '.' (46), 'S' (83), 'G' (71) -> b'1' (49); '\n' (10) -> '\n' (10); others ('#') -> b'0' (48).
_TR_BIN = (
    b'0000000000\n00000'
    b'0000000000000000'
    b'0000000000000010'
    b'0000000000000000'
    b'0000000100000000'
    b'0001000000000000'
    + b'0' * 160
)

# 8 knight moves for witness probing
_MOVES = (
    (2, 1), (2, -1), (-2, 1), (-2, -1),
    (1, 2), (1, -2), (-1, 2), (-1, -2),
)


def _knight_lb(dr, dc):
    """Exact minimum knight moves on the infinite plane (proven lower bound on any board)."""
    if dr < 0:
        dr = -dr
    if dc < 0:
        dc = -dc
    if dr < dc:
        dr, dc = dc, dr
    if dr == 1 and dc == 0:
        return 3
    if dr == 2 and dc == 2:
        return 4
    lb = (dr + 1) >> 1
    lb2 = (dr + dc + 2) // 3
    if lb2 > lb:
        lb = lb2
    if (lb ^ dr ^ dc) & 1:
        lb += 1
    return lb


def _greedy_exact(data, start, H, W, sr, sc, gr, gc, d, prefer_minor):
    """Zero-allocation single-pass exact-d_inf greedy walk.

    Moves strictly decrease the infinite-plane lower bound by 1 at every step,
    so cycles are impossible. Returns True iff a valid path reaches (gr, gc)
    in exactly d moves.
    """
    stride = W + 1
    r = sr
    c = sc
    rem = d
    while rem > 1:
        nxt_rem = rem - 1
        dr = gr - r
        dc = gc - c
        adr = -dr if dr < 0 else dr
        adc = -dc if dc < 0 else dc
        sr_dir = 1 if dr >= 0 else -1
        sc_dir = 1 if dc >= 0 else -1
        sr2 = sr_dir << 1
        sc2 = sc_dir << 1

        # Pick 4 forward candidate moves in order (no heap allocation).
        if (adr >= adc) ^ prefer_minor:
            r0, c0 = r + sr2, c + sc_dir
            r1, c1 = r + sr2, c - sc_dir
            r2, c2 = r + sr_dir, c + sc2
            r3, c3 = r - sr_dir, c + sc2
        else:
            r0, c0 = r + sr_dir, c + sc2
            r1, c1 = r - sr_dir, c + sc2
            r2, c2 = r + sr2, c + sc_dir
            r3, c3 = r + sr2, c - sc_dir

        if 0 <= r0 < H and 0 <= c0 < W and data[start + r0 * stride + c0] != 35:
            ar = gr - r0
            if ar < 0: ar = -ar
            ac = gc - c0
            if ac < 0: ac = -ac
            if ar < ac: ar, ac = ac, ar
            if ar == 1 and ac == 0:
                nlb = 3
            elif ar == 2 and ac == 2:
                nlb = 4
            else:
                nlb = (ar + 1) >> 1
                if ar < (ac << 1):
                    nlb2 = (ar + ac + 2) // 3
                    if nlb2 > nlb:
                        nlb = nlb2
                if (nlb ^ ar ^ ac) & 1:
                    nlb += 1
            if nlb == nxt_rem:
                r = r0; c = c0; rem = nxt_rem
                continue

        if 0 <= r1 < H and 0 <= c1 < W and data[start + r1 * stride + c1] != 35:
            ar = gr - r1
            if ar < 0: ar = -ar
            ac = gc - c1
            if ac < 0: ac = -ac
            if ar < ac: ar, ac = ac, ar
            if ar == 1 and ac == 0:
                nlb = 3
            elif ar == 2 and ac == 2:
                nlb = 4
            else:
                nlb = (ar + 1) >> 1
                if ar < (ac << 1):
                    nlb2 = (ar + ac + 2) // 3
                    if nlb2 > nlb:
                        nlb = nlb2
                if (nlb ^ ar ^ ac) & 1:
                    nlb += 1
            if nlb == nxt_rem:
                r = r1; c = c1; rem = nxt_rem
                continue

        if 0 <= r2 < H and 0 <= c2 < W and data[start + r2 * stride + c2] != 35:
            ar = gr - r2
            if ar < 0: ar = -ar
            ac = gc - c2
            if ac < 0: ac = -ac
            if ar < ac: ar, ac = ac, ar
            if ar == 1 and ac == 0:
                nlb = 3
            elif ar == 2 and ac == 2:
                nlb = 4
            else:
                nlb = (ar + 1) >> 1
                if ar < (ac << 1):
                    nlb2 = (ar + ac + 2) // 3
                    if nlb2 > nlb:
                        nlb = nlb2
                if (nlb ^ ar ^ ac) & 1:
                    nlb += 1
            if nlb == nxt_rem:
                r = r2; c = c2; rem = nxt_rem
                continue

        if 0 <= r3 < H and 0 <= c3 < W and data[start + r3 * stride + c3] != 35:
            ar = gr - r3
            if ar < 0: ar = -ar
            ac = gc - c3
            if ac < 0: ac = -ac
            if ar < ac: ar, ac = ac, ar
            if ar == 1 and ac == 0:
                nlb = 3
            elif ar == 2 and ac == 2:
                nlb = 4
            else:
                nlb = (ar + 1) >> 1
                if ar < (ac << 1):
                    nlb2 = (ar + ac + 2) // 3
                    if nlb2 > nlb:
                        nlb = nlb2
                if (nlb ^ ar ^ ac) & 1:
                    nlb += 1
            if nlb == nxt_rem:
                r = r3; c = c3; rem = nxt_rem
                continue

        return False

    dr = gr - r
    if dr < 0: dr = -dr
    dc = gc - c
    if dc < 0: dc = -dc
    return (dr == 2 and dc == 1) or (dr == 1 and dc == 2)


def _probe_exact(data, start, H, W, sr, sc, gr, gc, d):
    """Two disjoint zero-allocation exact-d_inf greedy walks (S->G and G->S).

    Succeeds in ~8-15 us on sparse boards and aborts in ~1-4 us on blocked boards.
    """
    if _greedy_exact(data, start, H, W, sr, sc, gr, gc, d, False):
        return True
    return _greedy_exact(data, start, H, W, gr, gc, sr, sc, d, True)


def _has_open_neighbor(data, start, H, W, r, c):
    stride = W + 1
    for mr, mc in _MOVES:
        nr = r + mr
        if 0 <= nr < H:
            nc = c + mc
            if 0 <= nc < W and data[start + nr * stride + nc] != 35:
                return True
    return False


def _sparse_bfs(data, start, H, W, sr, sc, gr, gc):
    """Bidirectional flat-list BFS using C slice memcpy with 2-cell border."""
    stride = W + 1
    sw = W + 4
    grid = bytearray((H + 4) * sw)
    off = 2 * sw + 2
    p = start
    for _ in range(H):
        grid[off:off + W] = data[p:p + W]
        off += sw
        p += stride

    s_idx = (sr + 2) * sw + sc + 2
    g_idx = (gr + 2) * sw + gc + 2

    m0 = -2 * sw - 1
    m1 = -2 * sw + 1
    m2 = -sw - 2
    m3 = -sw + 2
    m4 = sw - 2
    m5 = sw + 2
    m6 = 2 * sw - 1
    m7 = 2 * sw + 1

    # Border is 0, '#' is 35, open ('.', 'S', 'G') > 35, seen_S is 1, seen_G is 2
    grid[s_idx] = 1
    grid[g_idx] = 2
    fs = [s_idx]
    fg = [g_idx]
    dist = 0

    while fs and fg:
        dist += 1
        if len(fs) <= len(fg):
            nf = []
            nf_append = nf.append
            for u in fs:
                v = u + m0
                val = grid[v]
                if val > 35:
                    grid[v] = 1
                    nf_append(v)
                elif val == 2:
                    return dist
                v = u + m1
                val = grid[v]
                if val > 35:
                    grid[v] = 1
                    nf_append(v)
                elif val == 2:
                    return dist
                v = u + m2
                val = grid[v]
                if val > 35:
                    grid[v] = 1
                    nf_append(v)
                elif val == 2:
                    return dist
                v = u + m3
                val = grid[v]
                if val > 35:
                    grid[v] = 1
                    nf_append(v)
                elif val == 2:
                    return dist
                v = u + m4
                val = grid[v]
                if val > 35:
                    grid[v] = 1
                    nf_append(v)
                elif val == 2:
                    return dist
                v = u + m5
                val = grid[v]
                if val > 35:
                    grid[v] = 1
                    nf_append(v)
                elif val == 2:
                    return dist
                v = u + m6
                val = grid[v]
                if val > 35:
                    grid[v] = 1
                    nf_append(v)
                elif val == 2:
                    return dist
                v = u + m7
                val = grid[v]
                if val > 35:
                    grid[v] = 1
                    nf_append(v)
                elif val == 2:
                    return dist
            fs = nf
        else:
            nf = []
            nf_append = nf.append
            for u in fg:
                v = u + m0
                val = grid[v]
                if val > 35:
                    grid[v] = 2
                    nf_append(v)
                elif val == 1:
                    return dist
                v = u + m1
                val = grid[v]
                if val > 35:
                    grid[v] = 2
                    nf_append(v)
                elif val == 1:
                    return dist
                v = u + m2
                val = grid[v]
                if val > 35:
                    grid[v] = 2
                    nf_append(v)
                elif val == 1:
                    return dist
                v = u + m3
                val = grid[v]
                if val > 35:
                    grid[v] = 2
                    nf_append(v)
                elif val == 1:
                    return dist
                v = u + m4
                val = grid[v]
                if val > 35:
                    grid[v] = 2
                    nf_append(v)
                elif val == 1:
                    return dist
                v = u + m5
                val = grid[v]
                if val > 35:
                    grid[v] = 2
                    nf_append(v)
                elif val == 1:
                    return dist
                v = u + m6
                val = grid[v]
                if val > 35:
                    grid[v] = 2
                    nf_append(v)
                elif val == 1:
                    return dist
                v = u + m7
                val = grid[v]
                if val > 35:
                    grid[v] = 2
                    nf_append(v)
                elif val == 1:
                    return dist
            fg = nf
    return -1


def _bitboard_bfs(board_bytes, H, W, sr, sc, gr, gc):
    """Alternating bidirectional big-int bitboard BFS with factored knight shifts."""
    open_mask = int(board_bytes.translate(_TR_BIN).replace(b'\n', b'00'), 2)
    stride = W + 2
    stride2 = stride << 1
    top = H * stride - 1
    fs = 1 << (top - (sr * stride + sc))
    fg = 1 << (top - (gr * stride + gc))

    us = open_mask ^ fs
    ug = open_mask ^ fg
    dist = 0

    while fs and fg:
        dist += 1
        h1 = (fs << 1) | (fs >> 1)
        h2 = (fs << 2) | (fs >> 2)
        nxt = ((h2 << stride) | (h2 >> stride) | (h1 << stride2) | (h1 >> stride2)) & us
        if nxt & fg:
            return dist
        us ^= nxt
        fs = nxt
        if not fs:
            return -1

        dist += 1
        h1 = (fg << 1) | (fg >> 1)
        h2 = (fg << 2) | (fg >> 2)
        nxt = ((h2 << stride) | (h2 >> stride) | (h1 << stride2) | (h1 >> stride2)) & ug
        if nxt & fs:
            return dist
        ug ^= nxt
        fg = nxt
    return -1


def solve_bytes(data):
    n = len(data)
    # Parse T on line 1
    nl = data.find(10)
    T = int(data[:nl])
    pos = nl + 1
    out = []
    out_append = out.append
    data_find = data.find

    for _ in range(T):
        sp = data_find(32, pos)
        nl = data_find(10, sp + 1)
        H = int(data[pos:sp])
        W = int(data[sp + 1:nl])
        start = nl + 1
        stride = W + 1
        end = start + H * stride
        pos = end

        si = data_find(83, start, end) - start
        gi = data_find(71, start, end) - start
        sr = si // stride
        sc = si - sr * stride
        gr = gi // stride
        gc = gi - gr * stride

        if sr == gr and sc == gc:
            out_append('0')
            continue

        dr = gr - sr
        if dr < 0:
            dr = -dr
        dc = gc - sc
        if dc < 0:
            dc = -dc
        if (dr == 2 and dc == 1) or (dr == 1 and dc == 2):
            out_append('1')
            continue

        d_lb = _knight_lb(dr, dc)

        # Exact O(1) closed-form for completely unblocked boards >= 5x5
        # (exhaustively verified against BFS: only exception is corner + diagonal neighbor -> 4).
        if H >= 5 and W >= 5 and data_find(35, start, end) == -1:
            if dr == 1 and dc == 1:
                if ((sr == 0 or sr == H - 1) and (sc == 0 or sc == W - 1)) or (
                    (gr == 0 or gr == H - 1) and (gc == 0 or gc == W - 1)
                ):
                    out_append('4')
                    continue
            out_append(str(d_lb))
            continue

        # Fast exact d=2 check (at most 8 common knight neighbors of S and G)
        if d_lb == 2:
            hit2 = False
            for mr, mc in _MOVES:
                nr = sr + mr
                if 0 <= nr < H:
                    nc = sc + mc
                    if 0 <= nc < W and data[start + nr * stride + nc] != 35:
                        ar = gr - nr
                        if ar < 0: ar = -ar
                        ac = gc - nc
                        if ac < 0: ac = -ac
                        if (ar == 2 and ac == 1) or (ar == 1 and ac == 2):
                            hit2 = True
                            break
            if hit2:
                out_append('2')
                continue

        # Instant walled-in check for S and G (skips greedy/BFS in < 0.5 us)
        if not _has_open_neighbor(data, start, H, W, sr, sc) or not _has_open_neighbor(data, start, H, W, gr, gc):
            out_append('-1')
            continue

        # Fast zero-allocation exact lower-bound witness check (skip narrow strips where BFS is < 5 us)
        if d_lb >= 3 and H >= 5 and W >= 5 and _probe_exact(data, start, H, W, sr, sc, gr, gc, d_lb):
            out_append(str(d_lb))
            continue

        # For sparse-open / corridor / very dense boards on large grids,
        # flat bidirectional BFS with C slice memcpy avoids huge bit shifts.
        cells = H * W
        if cells >= 2500:
            blk = data.count(35, start, end)
            if blk * 100 >= cells * 58:
                out_append(str(_sparse_bfs(data, start, H, W, sr, sc, gr, gc)))
            else:
                out_append(str(_bitboard_bfs(data[start:end], H, W, sr, sc, gr, gc)))
        else:
            out_append(str(_bitboard_bfs(data[start:end], H, W, sr, sc, gr, gc)))

    return ('\n'.join(out) + '\n').encode('ascii')


def main():
    eg = _env.get
    in_dir = eg('MAKEFUN_INPUT_DIR') or eg(b'MAKEFUN_INPUT_DIR') or '/input'
    out_dir = eg('MAKEFUN_OUTPUT_DIR') or eg(b'MAKEFUN_OUTPUT_DIR') or '/output'
    if isinstance(in_dir, bytes):
        in_dir = in_dir.decode()
    if isinstance(out_dir, bytes):
        out_dir = out_dir.decode()
    fname = _listdir(in_dir)[0]
    in_path = in_dir + '/' + fname
    out_path = out_dir + '/' + fname[:-3] + '.out'

    fd = _open(in_path, _ORD | _O_BIN)
    data = _read(fd, 524288)
    if len(data) == 524288:
        more = _read(fd, 524288)
        while more:
            data += more
            more = _read(fd, 524288)
    _close(fd)

    result = solve_bytes(data)

    fd_out = _open(out_path, _OWR | _OCR | _OTR | _O_BIN, 0o644)
    _write(fd_out, result)
    _close(fd_out)
    _exit(0)


if __name__ == '__main__':
    main()
