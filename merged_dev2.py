import json, os, urllib.request
ENV = os.environ["MAKEFUN_ENV_URL"]
import json, os, urllib.request
ALL4 = ((1, -1), (1, 1), (-1, -1), (-1, 1))
NM = {}
for i in range(32):
    r = i // 4
    NM[chr(97 + (i % 4) * 2 + (r % 2)) + str(r + 1)] = i
INV = {v: k for k, v in NM.items()}


EGTB = {}
EG_MAX = 40000

def solve_endgame(bl, wh, kg, side, ncp):
    if ncp >= 40:
        return 0
    key = (bl, wh, kg, side)
    v = EGTB.get(key)
    if v is not None:
        return v
    ms = bb_moves(bl, wh, kg, side)
    if not ms:
        return -EG_MAX
    best = -2 * EG_MAX
    for mv in ms:
        nb, nw, nk = bb_apply(bl, wh, kg, side, mv)
        cap = len(mv) > 2
        v = -solve_endgame(nb, nw, nk, 1 - side, 0 if cap else ncp + 1)
        if v > best:
            best = v
    EGTB[key] = best
    return best

SQ = []
for i in range(32):
    r = i // 4
    SQ.append((r, (i % 4) * 2 + (r % 2)))
BB_MASK = 0xFFFFFFFF
BB_DIRS = ((1, -1), (1, 1), (-1, -1), (-1, 1))
BB_MEN_B = (0, 1)                 # black men move NW/NE
BB_MEN_W = (2, 3)                 # white men move SW/SE
BB_ALL4 = (0, 1, 2, 3)
BB_STEP = [[0, 0] for _ in range(4)]      # BB_STEP[d][row parity] -> single-step shift
for _p in (0, 1):
    BB_STEP[0][_p] = 3 if _p == 0 else 4      # NW: +3 even row, +4 odd row
    BB_STEP[1][_p] = 4 if _p == 0 else 5      # NE: +4 even row, +5 odd row
    BB_STEP[2][_p] = -5 if _p == 0 else -4    # SW: -5 even row, -4 odd row
    BB_STEP[3][_p] = -4 if _p == 0 else -3    # SE: -4 even row, -3 odd row

# BB_OK[d][p]: origin squares where that single step stays on the board.
# BB_JUMP[d][p]: origin squares where a full jump stays on the board.
BB_OK = [[0, 0] for _ in range(4)]
BB_JUMP = [[0, 0] for _ in range(4)]
for _i in range(32):
    _par = (_i >> 2) & 1
    for _d in range(4):
        _s1 = BB_STEP[_d][_par]
        _j = _i + _s1
        if not 0 <= _j < 32:
            continue
        _r1, _c1 = SQ[_i]
        _r2, _c2 = SQ[_j]
        _dr, _dc = BB_DIRS[_d]
        if _r2 - _r1 != _dr or _c2 - _c1 != _dc:
            continue
        BB_OK[_d][_par] |= 1 << _i
        _s2 = BB_STEP[_d][_par ^ 1]
        _k = _j + _s2
        if 0 <= _k < 32 and SQ[_k][0] - _r2 == _dr and SQ[_k][1] - _c2 == _dc:
            BB_JUMP[_d][_par] |= 1 << _i


def bb_parse(pos):
    """'<32 chars> <b|w> <ncp>' -> (black, white, kings, side, ncp)."""
    parts = pos.split()
    black = white = kings = 0
    for i, ch in enumerate(parts[0]):
        if ch == 'b':
            black |= 1 << i
        elif ch == 'B':
            black |= 1 << i
            kings |= 1 << i
        elif ch == 'w':
            white |= 1 << i
        elif ch == 'W':
            white |= 1 << i
            kings |= 1 << i
    side = 1 if len(parts) > 1 and parts[1] == 'w' else 0
    ncp = int(parts[2]) if len(parts) > 2 else 0
    return black, white, kings, side, ncp


def bb_moves(black, white, kings, side):
    """Move list, same tuples as legal_moves(); captures only when any exist."""
    if side == 0:
        own, opp = black, white
        md = BB_MEN_B
    else:
        own, opp = white, black
        md = BB_MEN_W
    occ = black | white
    caps = []
    t = own
    while t:
        pb = t & -t
        t -= pb
        is_king = pb & kings
        dirs = BB_ALL4 if is_king else md
        if not (is_king or pb & (BB_JUMP[md[0]][(pb.bit_length() - 1) >> 2 & 1] |
                                 BB_JUMP[md[1]][(pb.bit_length() - 1) >> 2 & 1])):
            continue
        # explicit stack; path is a tuple so continuation shares no mutable state.
        # the moving piece vacates each square it leaves (the reference does nb[i]=0),
        # so its current square is excluded from the occupancy used for landing checks.
        stack = [(pb, opp, occ & ~pb, (pb.bit_length() - 1,))]
        while stack:
            pbx, oppx, occx, path = stack.pop()
            ix = pbx.bit_length() - 1
            par = (ix >> 2) & 1
            found = False
            for d in dirs:
                if not pbx & BB_JUMP[d][par]:
                    continue
                s1 = BB_STEP[d][par]
                over = (pbx << s1) & BB_MASK if s1 > 0 else pbx >> -s1
                if not over & oppx:
                    continue
                s2 = BB_STEP[d][par ^ 1]
                dest = (over << s2) & BB_MASK if s2 > 0 else over >> -s2
                if not dest or dest & occx:
                    continue
                found = True
                j = dest.bit_length() - 1
                if not is_king and ((side == 0 and j >= 28) or (side == 1 and j < 4)):
                    caps.append(path + (j,))
                else:
                    stack.append((dest, oppx & ~over, occx & ~over, path + (j,)))
            if not found and len(path) > 1:
                caps.append(path)
    if caps:
        return caps
    ms = []
    t = own
    while t:
        pb = t & -t
        t -= pb
        i = pb.bit_length() - 1
        par = (i >> 2) & 1
        dirs = BB_ALL4 if pb & kings else md
        for d in dirs:
            if not pb & BB_OK[d][par]:
                continue
            s = BB_STEP[d][par]
            dest = (pb << s) & BB_MASK if s > 0 else pb >> -s
            if dest and not dest & occ:
                ms.append((i, dest.bit_length() - 1))
    return ms


def bb_apply(black, white, kings, side, move):
    """Apply a move tuple; returns (black, white, kings)."""
    i0, last = move[0], move[-1]
    pb = 1 << i0
    kb = kings & pb
    captured = 0
    prev = i0
    for cur in move[1:]:
        ra, ca = SQ[prev]
        rb, cb = SQ[cur]
        if abs(rb - ra) == 2:
            captured |= 1 << (((ra + rb) // 2) * 4 + ((ca + cb) // 2) // 2)
        prev = cur
    crown = not kb and ((side == 0 and last >= 28) or (side == 1 and last < 4))
    own, opp = (black, white) if side == 0 else (white, black)
    own = (own & ~pb) | (1 << last)
    opp &= ~captured
    kings = (kings & ~pb) | ((1 << last) if (kb or crown) else 0)
    return (own, opp, kings) if side == 0 else (opp, own, kings)

# ---------- eval on masks ----------
PSQ = [0]*32
PSQK = [0]*32
for i in range(32):
    r = i//4; c = (i%4)*2 + (r%2)
    PSQ[i] = 2*r + (10 if r == 0 else 0)
    edge = c in (0, 7)
    PSQK[i] = 3 if 2 <= r <= 5 and not edge else (0 if edge else 1)

NB_MOB = [0]*32
for i in range(32):
    r = i//4; c = (i%4)*2 + (r%2)
    for dr in (-1, 1):
        for dc in (-1, 1):
            r2, c2 = r+dr, c+dc
            if 0 <= r2 < 8 and 0 <= c2 < 8:
                NB_MOB[i] |= 1 << (r2*4 + c2//2)
FW_FREEM = 0  # squares whose occupant (black man) has forward room: mask of squares NOT on last rank rows
for i in range(32):
    if i//4 < 7: FW_FREEM |= 1 << i
BW_FREEM = 0
for i in range(32):
    if i//4 > 0: BW_FREEM |= 1 << i

def bits(x):
    while x:
        b = x & -x
        yield b.bit_length()-1
        x ^= b

def pc(x):
    return x.bit_count()


from itertools import combinations
def _pre_egtb():
    for n in (1, 2, 3):
        for _sq in combinations(range(32), n):
            for _color in range(3 ** n):
                bl = wh = kg = 0
                ok = True
                _c = _color
                for _s in _sq:
                    _t = _c % 3
                    _c //= 3
                    if _t == 0:
                        bl |= 1 << _s
                    elif _t == 1:
                        wh |= 1 << _s
                    else:
                        bl |= 1 << _s; kg |= 1 << _s
                for _side in (0, 1):
                    solve_endgame(bl, wh, kg, _side, 0)
_pre_egtb()

def evaluate(bl, wh, kg, side, ncp):
    nb, nw = pc(bl), pc(wh)
    total = nb + nw
    if total <= 3 and solve_endgame is not None:
        return solve_endgame(bl, wh, kg, side, ncp)
    bm = bl & ~kg; bk = bl & kg
    wm = wh & ~kg; wk = wh & kg
    my, their = 0, 0
    for i in bits(bm): my += 100 + PSQ[i]
    for i in bits(bk): my += 135 + PSQK[i] + pc(NB_MOB[i] & ~(bl | wh))
    for i in bits(wm): their += 100 + (2*(7-i//4) + (8 if i//4 == 7 else 0))
    for i in bits(wk): their += 135 + PSQK[i] + pc(NB_MOB[i] & ~(bl | wh))
    # man freedom: men with empty forward squares
    my += 3 * pc(bm & FW_FREEM & ~wh)
    their += 3 * pc(wm & BW_FREEM & ~wh)
    v = (my - their) if side == 0 else (their - my)
    if v > 40:
        v += (24 - total)*3 - (4*(ncp-20) if ncp > 20 else 0)
    elif v < -40:
        v -= (24 - total)*3
    return v

NODES = 0

TT = {}
KILL = {}
HIST = {}

def order(ms, tt_mv, km):
    if len(ms) <= 1:
        return ms
    ms.sort(key=lambda m: (m == tt_mv, m == km, HIST.get((m[0], m[-1]), 0), len(m)), reverse=True)
    return ms

def search(bl, wh, kg, side, ncp, depth, alpha, beta):
    global NODES
    NODES += 1
    if NODES > BUDGET:
        return evaluate(bl, wh, kg, side, ncp)
    if ncp >= 40:
        return 0
    key = (bl, wh, kg, side)
    tt = TT.get(key)
    if tt is not None and tt[0] >= depth:
        return tt[1]
    ms = bb_moves(bl, wh, kg, side)
    if not ms:
        return -100000 + depth
    if depth <= 0:
        return evaluate(bl, wh, kg, side, ncp)
    km = KILL.get((side, depth))
    ms = order(ms, tt[2] if tt else None, km)
    best = -1000000
    for mv in ms:
        nb, nw, nk = bb_apply(bl, wh, kg, side, mv)
        cap = len(mv) > 2
        d2 = depth if cap else depth - 1
        v = -search(nb, nw, nk, 1-side, 0 if cap else ncp+1, d2, -beta, -alpha)
        if v > best:
            best = v
            if v > alpha:
                alpha = v
                if alpha >= beta:
                    KILL[(side, depth)] = mv
                    h = HIST.get((mv[0], mv[-1]), 0)
                    HIST[(mv[0], mv[-1])] = (h >> 1) + depth*depth
                    break
    if NODES <= BUDGET:
        TT[key] = (depth, best, ms[0] if ms else None)
    return best

def pick_masks(bl, wh, kg, side, ncp, ms, own_moves=0):
    global NODES, TT, BUDGET
    NODES = 0
    TT.clear()
    BUDGET = max(8000, 600000 // (own_moves + 20))
    best_mv, best_v, deep = ms[0], 0, 0
    for depth in (2, 4, 6, 8, 10, 12, 14, 16):
        bm, bv = None, -1000000
        alpha = -1000000
        for mv in ms:
            nb, nw, nk = bb_apply(bl, wh, kg, side, mv)
            cap = len(mv) > 2
            v = -search(nb, nw, nk, 1-side, 0 if cap else ncp+1, depth, -1000000, -alpha)
            if v > bv:
                bv, bm = v, mv
                if v > alpha:
                    alpha = v
        if NODES > BUDGET:
            break
        best_mv, best_v, deep = bm, bv, depth
        ms = order(list(ms), bm, None)
        if bv > 900 and depth >= 6:
            break
    return best_mv, (best_v if deep >= 6 else 0)

def req(route, body):
    r = urllib.request.Request(ENV + route, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=60))

def main():
    while True:
        g = req("/game", {})
        if g.get("status") == "done":
            print("TRIAL DONE", g.get("wins"), g.get("draws"), g.get("losses"), g.get("stop"), flush=True)
            return
        n = g["game"]
        st = {}
        while g.get("status") == "your_move":
            bl, wh, kg, side, ncp = bb_parse(g["position"])
            lm = [tuple(NM[m[i:i+2]] for i in range(0, len(m), 2)) for m in g["legal_moves"]]
            if len(lm) == 1:
                mv = lm[0]
            else:
                mv, v = pick_masks(bl, wh, kg, side, ncp, lm, st.get("own_moves", 0))
            st["own_moves"] = st.get("own_moves", 0) + 1
            msent = "".join(INV[s] for s in mv)
            g = req("/move", {"game": n, "move": msent})
        if g.get("status") == "over":
            print("game", n, "level", g["level"], g.get("outcome"), g.get("reason"), "plies", g["plies"], "clock_left", g["clock_left_ms"], flush=True)

if __name__ == "__main__":
    main()

