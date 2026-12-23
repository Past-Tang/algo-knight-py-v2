_TS = (
    b'\x00' * 10 + b'\n' + b'\x00' * 35 + b'\x03'
    + b'\x00' * 24 + b'\x03' + b'\x00' * 11 + b'\x03' + b'\x00' * 172
)


def sparse_bfs(data, st, end, H, W, sr, sc, gr, gc):
    sw = W + 4
    pad = b'\x00' * (2 * sw + 2)
    grid = bytearray(pad + data[st:end - 1].translate(_TS).replace(b'\n', b'\x00\x00\x00\x00') + pad)
    si = (sr + 2) * sw + sc + 2
    gi = (gr + 2) * sw + gc + 2
    s2 = sw << 1
    d0, d1, d2, d3 = -s2 - 1, -s2 + 1, -sw - 2, -sw + 2
    d4, d5, d6, d7 = sw - 2, sw + 2, s2 - 1, s2 + 1
    grid[si] = 1
    grid[gi] = 2
    fs, fg, dist = [si], [gi], 0

    while fs and fg:
        if len(fs) <= len(fg):
            me, opp, cur, is_s = 1, 2, fs, True
        else:
            me, opp, cur, is_s = 2, 1, fg, False
        dist += 1
        nf = []
        app = nf.append
        if len(cur) == 1:
            u = cur[0]
            while True:
                if (x := grid[u + d0]):
                    if x == 3:
                        grid[u + d0] = me
                        app(u + d0)
                    elif x == opp:
                        return dist
                if (x := grid[u + d1]):
                    if x == 3:
                        grid[u + d1] = me
                        app(u + d1)
                    elif x == opp:
                        return dist
                if (x := grid[u + d2]):
                    if x == 3:
                        grid[u + d2] = me
                        app(u + d2)
                    elif x == opp:
                        return dist
                if (x := grid[u + d3]):
                    if x == 3:
                        grid[u + d3] = me
                        app(u + d3)
                    elif x == opp:
                        return dist
                if (x := grid[u + d4]):
                    if x == 3:
                        grid[u + d4] = me
                        app(u + d4)
                    elif x == opp:
                        return dist
                if (x := grid[u + d5]):
                    if x == 3:
                        grid[u + d5] = me
                        app(u + d5)
                    elif x == opp:
                        return dist
                if (x := grid[u + d6]):
                    if x == 3:
                        grid[u + d6] = me
                        app(u + d6)
                    elif x == opp:
                        return dist
                if (x := grid[u + d7]):
                    if x == 3:
                        grid[u + d7] = me
                        app(u + d7)
                    elif x == opp:
                        return dist
                ln = len(nf)
                if ln == 1:
                    u = nf.pop()
                    dist += 1
                    continue
                if ln == 0:
                    return -1
                break
        else:
            for u in cur:
                if (x := grid[u + d0]):
                    if x == 3:
                        grid[u + d0] = me
                        app(u + d0)
                    elif x == opp:
                        return dist
                if (x := grid[u + d1]):
                    if x == 3:
                        grid[u + d1] = me
                        app(u + d1)
                    elif x == opp:
                        return dist
                if (x := grid[u + d2]):
                    if x == 3:
                        grid[u + d2] = me
                        app(u + d2)
                    elif x == opp:
                        return dist
                if (x := grid[u + d3]):
                    if x == 3:
                        grid[u + d3] = me
                        app(u + d3)
                    elif x == opp:
                        return dist
                if (x := grid[u + d4]):
                    if x == 3:
                        grid[u + d4] = me
                        app(u + d4)
                    elif x == opp:
                        return dist
                if (x := grid[u + d5]):
                    if x == 3:
                        grid[u + d5] = me
                        app(u + d5)
                    elif x == opp:
                        return dist
                if (x := grid[u + d6]):
                    if x == 3:
                        grid[u + d6] = me
                        app(u + d6)
                    elif x == opp:
                        return dist
                if (x := grid[u + d7]):
                    if x == 3:
                        grid[u + d7] = me
                        app(u + d7)
                    elif x == opp:
                        return dist
        if is_s:
            fs = nf
        else:
            fg = nf
    return -1
