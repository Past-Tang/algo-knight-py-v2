def sparse_bfs(data, st, end, H, W, sr, sc, gr, gc):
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
            me, opp, cur, is_s = 1, 2, fs, True
        else:
            me, opp, cur, is_s = 2, 1, fg, False
        if len(cur) == 1:
            u = cur[0]
            while True:
                dist += 1
                nxt = cnt = 0
                for d in ms:
                    v = u + d
                    val = grid[v]
                    if val > 35:
                        grid[v] = me
                        if cnt == 0:
                            nxt, cnt = v, 1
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
