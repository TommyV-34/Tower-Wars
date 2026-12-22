"""Local QR for a short ASCII LAN URL. Version 3-L, byte mode, mask 0."""


def codewords(url):
    data = url.encode('ascii')
    if len(data) > 53:
        raise ValueError("Adres QR için çok uzun.")
    bits = '0100' + format(len(data), '08b') + ''.join(format(b, '08b') for b in data) + '0000'
    payload = [int(bits[i:i+8], 2) for i in range(0, len(bits), 8)]
    payload += ([236, 17] * 28)[:55-len(payload)]

    # One Reed-Solomon block with 15 check bytes, GF(256).
    def mul(a, b):
        value = 0
        while b:
            if b & 1:
                value ^= a
            b >>= 1
            a = (a << 1) ^ (0x11d if a & 128 else 0)
        return value

    poly, root = [1], 1
    for _ in range(15):
        poly = [a ^ mul(b, root) for a, b in zip(poly + [0], [0] + poly)]
        root = mul(root, 2)
    check = [0] * 15
    for byte in payload:
        factor = check[0] ^ byte
        check = [a ^ mul(factor, b) for a, b in zip(check[1:] + [0], poly[1:])]
    return payload + check


def matrix(url):
    n = 29
    grid = [[None] * n for _ in range(n)]
    for cx, cy in [(3, 3), (25, 3), (3, 25), (22, 22)]:
        align = cx == 22
        r = 2 if align else 4
        for y in range(max(cy-r, 0), min(cy+r+1, n)):
            for x in range(max(cx-r, 0), min(cx+r+1, n)):
                d = max(abs(x-cx), abs(y-cy))
                grid[y][x] = d != 1 if align else d not in (2, 4)
    for i in range(8, n-8):
        grid[i][6] = grid[6][i] = i % 2 == 0
    for i in range(15):
        bit = bool(0x77c4 & (1 << i))
        grid[i if i < 6 else i+1 if i < 8 else n-15+i][8] = bit
        grid[8][n-1-i if i < 8 else 7 if i == 8 else 14-i] = bit
    grid[n-8][8] = True
    bits = iter(''.join(format(b, '08b') for b in codewords(url)) + '0000000')
    upward = True
    for pair in range(n-1, 0, -2):
        right = pair if pair > 6 else pair-1
        for row in range(n):
            y = n-1-row if upward else row
            for x in (right, right-1):
                if grid[y][x] is None:
                    grid[y][x] = (next(bits) == '1') ^ ((x+y) % 2 == 0)
        upward = not upward
    return grid


def svg(url):
    path = ''.join(f'M{x} {y}h1v1h-1z' for y, row in enumerate(matrix(url))
                   for x, dark in enumerate(row) if dark)
    return ('<svg viewBox="-4 -4 37 37" role="img" aria-label="Telefon için QR kodu" '
            'shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">'
            f'<rect x="-4" y="-4" width="37" height="37" fill="white"/><path d="{path}"/></svg>')
