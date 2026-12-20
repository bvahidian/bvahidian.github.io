"""Minimal QR code encoder (byte mode, error correction M, versions 1-5).
Standard library only. qr_svg(text) returns an SVG <path> drawing of the code."""

# (data codewords, EC codewords per block, blocks) for level M
TABLE = {1: (16, 10, 1), 2: (28, 16, 1), 3: (44, 26, 1), 4: (64, 18, 2), 5: (86, 24, 2)}
ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30]}

EXP, LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x
    LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def mul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def rs_ec(data, n):
    gen = [1]
    for i in range(n):
        nxt = [0] * (len(gen) + 1)
        for j, g in enumerate(gen):
            nxt[j] ^= g
            nxt[j + 1] ^= mul(g, EXP[i])
        gen = nxt
    rem = list(data) + [0] * n
    for i in range(len(data)):
        f = rem[i]
        if f:
            for j in range(1, n + 1):
                rem[i + j] ^= mul(gen[j], f)
    return rem[len(data):]


def encode(text):
    raw = text.encode("utf-8")
    for ver in sorted(TABLE):
        dcw, ecn, blocks = TABLE[ver]
        if len(raw) + 2 <= dcw:
            break
    else:
        raise ValueError("text too long for this QR encoder")
    bits = "0100" + format(len(raw), "08b") + "".join(format(b, "08b") for b in raw)
    bits += "0" * min(4, dcw * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    k = 0
    while len(data) < dcw:
        data.append(0xEC if k % 2 == 0 else 0x11)
        k += 1
    per = dcw // blocks
    dblocks = [data[i * per:(i + 1) * per] for i in range(blocks)]
    eblocks = [rs_ec(b, ecn) for b in dblocks]
    out = [b[i] for i in range(per) for b in dblocks] + [b[i] for i in range(ecn) for b in eblocks]
    return ver, out


def matrix(text):
    ver, cw = encode(text)
    n = 17 + 4 * ver
    m = [[False] * n for _ in range(n)]
    fn = [[False] * n for _ in range(n)]

    def setf(x, y, v):
        m[y][x] = v
        fn[y][x] = True

    for i in range(n):
        setf(6, i, i % 2 == 0)
        setf(i, 6, i % 2 == 0)
    for cx, cy in [(3, 3), (n - 4, 3), (3, n - 4)]:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < n and 0 <= y < n:
                    d = max(abs(dx), abs(dy))
                    setf(x, y, d not in (2, 4))
    al = ALIGN[ver]
    for ax in al:
        for ay in al:
            if (ax, ay) in [(6, 6), (6, al[-1]), (al[-1], 6)]:
                continue
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    setf(ax + dx, ay + dy, max(abs(dx), abs(dy)) != 1)

    def fmt(mask):
        data = (0 << 3) | mask  # level M = 00
        rem = data
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        b = ((data << 10) | rem) ^ 0x5412
        bit = lambda i: (b >> i) & 1 == 1
        for i in range(6):
            setf(8, i, bit(i))
        setf(8, 7, bit(6))
        setf(8, 8, bit(7))
        setf(7, 8, bit(8))
        for i in range(9, 15):
            setf(14 - i, 8, bit(i))
        for i in range(8):
            setf(n - 1 - i, 8, bit(i))
        for i in range(8, 15):
            setf(8, n - 15 + i, bit(i))
        setf(8, n - 8, True)

    fmt(0)
    i = 0
    right = n - 1
    while right >= 1:
        if right == 6:
            right = 5
        for vert in range(n):
            for j in range(2):
                x = right - j
                up = ((right + 1) & 2) == 0
                y = n - 1 - vert if up else vert
                if not fn[y][x] and i < len(cw) * 8:
                    m[y][x] = (cw[i >> 3] >> (7 - (i & 7))) & 1 == 1
                    i += 1
        right -= 2

    masks = [lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0,
             lambda x, y: (x + y) % 3 == 0, lambda x, y: (x // 3 + y // 2) % 2 == 0,
             lambda x, y: x * y % 2 + x * y % 3 == 0, lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
             lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0]

    def apply(k):
        for y in range(n):
            for x in range(n):
                if not fn[y][x] and masks[k](x, y):
                    m[y][x] = not m[y][x]

    def penalty():
        p = 0
        for grid in (m, [list(r) for r in zip(*m)]):
            for row in grid:
                run = 1
                for a, b in zip(row, row[1:]):
                    if a == b:
                        run += 1
                    else:
                        p += run - 2 if run >= 5 else 0
                        run = 1
                p += run - 2 if run >= 5 else 0
        for y in range(n - 1):
            for x in range(n - 1):
                if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                    p += 3
        dark = sum(map(sum, m))
        p += abs(dark * 20 - n * n * 10) // (n * n) * 10
        return p

    best = None
    for k in range(8):
        apply(k)
        fmt(k)
        score = penalty()
        if best is None or score < best[0]:
            best = (score, k)
        apply(k)
    apply(best[1])
    fmt(best[1])
    return m


def qr_svg(text, fill="#1c1b19", quiet=0):
    m = matrix(text)
    n = len(m)
    d = "".join(f"M{x + quiet} {y + quiet}h1v1h-1z" for y in range(n) for x in range(n) if m[y][x])
    size = n + 2 * quiet
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" shape-rendering="crispEdges"><path fill="{fill}" d="{d}"/></svg>'
