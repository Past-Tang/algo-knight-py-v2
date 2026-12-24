_TS = b'\x00' * 10 + b'\n' + b'\x00' * 35 + b'\x03' + b'\x00' * 24 + b'\x03' + b'\x00' * 11 + b'\x03' + b'\x00' * 172


def sparse_bfs(d, st, end, H, W, sr, sc, gr, gc):
    sw = W + 4
    pad = b'\x00' * (2 * sw + 2)
    g = bytearray(pad + d[st:end - 1].translate(_TS).replace(b'\n', b'\x00\x00\x00\x00') + pad)
    si = (sr + 2) * sw + sc + 2
    gi = (gr + 2) * sw + gc + 2
    s2 = sw << 1
    d0, d1, d2, d3 = -s2 - 1, -s2 + 1, -sw - 2, -sw + 2
    d4, d5, d6, d7 = sw - 2, sw + 2, s2 - 1, s2 + 1
    ms = (d0, d1, d2, d3, d4, d5, d6, d7)
    g[si] = 1
    g[gi] = 2
    fs, fg, dist = [si], [gi], 0
    while fs and fg:
        if len(fs) <= len(fg):
            me, op, cur, iss = 1, 2, fs, 1
        else:
            me, op, cur, iss = 2, 1, fg, 0
        dist += 1
        nf = []
        ap = nf.append
        if len(cur) == 1:
            u = cur[0]
            while 1:
                if (x := g[u + d0]):
                    if x == 3: g[u + d0] = me; ap(u + d0)
                    elif x == op: return dist
                if (x := g[u + d1]):
                    if x == 3: g[u + d1] = me; ap(u + d1)
                    elif x == op: return dist
                if (x := g[u + d2]):
                    if x == 3: g[u + d2] = me; ap(u + d2)
                    elif x == op: return dist
                if (x := g[u + d3]):
                    if x == 3: g[u + d3] = me; ap(u + d3)
                    elif x == op: return dist
                if (x := g[u + d4]):
                    if x == 3: g[u + d4] = me; ap(u + d4)
                    elif x == op: return dist
                if (x := g[u + d5]):
                    if x == 3: g[u + d5] = me; ap(u + d5)
                    elif x == op: return dist
                if (x := g[u + d6]):
                    if x == 3: g[u + d6] = me; ap(u + d6)
                    elif x == op: return dist
                if (x := g[u + d7]):
                    if x == 3: g[u + d7] = me; ap(u + d7)
                    elif x == op: return dist
                ln = len(nf)
                if ln == 1:
                    u = nf.pop()
                    dist += 1
                    continue
                if not ln:
                    return -1
                break
        else:
            for u in cur:
                for m in ms:
                    if (x := g[v := u + m]):
                        if x == 3: g[v] = me; ap(v)
                        elif x == op: return dist
        if iss:
            fs = nf
        else:
            fg = nf
    return -1
