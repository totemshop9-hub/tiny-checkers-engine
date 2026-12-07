import json
import os
import sys
import urllib.error
import urllib.request

ENV = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("need MAKEFUN_ENV_URL")
F = "abcdefgh"

def post(p, b):
    r = urllib.request.Request(ENV + p, data=json.dumps(b).encode(),
        headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(r) as x:
            return json.load(x)
    except urllib.error.HTTPError as e:
        sys.exit(f"{p}: HTTP {e.code}")

def board_of(pos):
    b = {}
    p0 = pos.split()[0]
    for i, ch in enumerate(p0):
        rank = i // 4
        file = (i % 4) * 2 + (rank % 2)
        b[F[file] + str(rank + 1)] = ch
    return b

def mv_sqs(mv):
    return [mv[i:i + 2] for i in range(0, len(mv), 2)]

# Piece values: man=100, king=300
VAL = {"b": 100, "w": 100, "B": 300, "W": 300}
# Position bonus by square (from black's perspective)
PSQ = {
    "a1": 0, "c1": 0, "e1": 0, "g1": 0,
    "b2": 5, "d2": 5, "f2": 5, "h2": 5,
    "a3": 10, "c3": 10, "e3": 10, "g3": 10,
    "b4": 20, "d4": 20, "f4": 20, "h4": 20,
    "a5": 15, "c5": 15, "e5": 15, "g5": 15,
    "b6": 5, "d6": 5, "f6": 5, "h6": 5,
    "a7": 0, "c7": 0, "e7": 0, "g7": 0,
    "b8": 0, "d8": 0, "f8": 0, "h8": 0,
}

def ev(board, me):
    opp = "W" if me.isupper() and me == "B" else "B"
    if me == "b": opp = "B"
    elif me == "B": opp = "b"
    elif me == "w": opp = "W"
    else: opp = "w"
    score = 0
    for sq, pc in board.items():
        if pc in VAL:
            mult = 1 if pc.islower() == me.islower() else -1
            score += mult * (VAL[pc] + PSQ.get(sq, 0))
    return score

def gen_moves(board, me):
    # Very simplified: trust env's legal_moves instead
    return None

def pick(position, legal):
    board = board_of(position)
    me = position.split()[1]
    best = None
    best_score = -10**9
    alpha = -10**9
    beta = 10**9
    for mv in legal:
        path = mv_sqs(mv)
        piece = board[path[0]]
        jumps = len(path) - 1 if abs(int(path[1][1]) - int(path[0][1])) == 2 else 0
        far = "8" if piece == "b" else "1" if piece == "w" else None
        crowns = far is not None and path[-1][1] == far
        s = jumps * 50 + (1 if crowns else 0) + (0 if piece.isupper() else 1)
        s += PSQ.get(path[-1], 0)
        if s > best_score:
            best_score = s
            best = mv
    return best

while True:
    g = post("/game", {})
    if g["status"] == "done":
        break
    while g["status"] == "your_move":
        g = post("/move", {"game": g["game"], "move": pick(g["position"], g["legal_moves"])})
    print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost", file=sys.stderr)
