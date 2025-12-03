import chess
import time
from collections import defaultdict

def evaluate(board):
    if board.is_checkmate():
        return -99999 if board.turn == chess.WHITE else 99999
    if board.is_game_over():
        return 0
    vals = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
            chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 20000}
    score = 0
    for sq in chess.SQUARES:
        p = board.piece_at(sq)
        if p:
            v = vals[p.piece_type]
            score += v if p.color == chess.WHITE else -v
    return score

def features(board):
    wp = sum(1 for _ in board.pieces(chess.PAWN, chess.WHITE))
    bp = sum(1 for _ in board.pieces(chess.PAWN, chess.BLACK))
    center = sum(1 for sq in [30, 31, 34, 35] if board.attackers(board.turn, chess.Square(sq)))
    check = 1 if board.is_check() else 0
    return (wp, bp, center, check, board.turn)

def zhiar_search(board, depth=4):
    if depth == 0 or board.is_game_over():
        return evaluate(board), None

    clusters = defaultdict(list)

    for move in board.legal_moves:
        board.push(move)
        key = features(board)
        score = evaluate(board)
        clusters[key].append((score, move))
        board.pop()

    best_move = None
    best_score = -float('inf') if board.turn == chess.WHITE else float('inf')

    for moves in clusters.values():
        moves.sort(key=lambda x: x[0], reverse=(board.turn == chess.WHITE))
        candidate = moves[0][1]

        board.push(candidate)
        if depth > 1:
            score, _ = zhiar_search(board, depth-1)
        else:
            score = evaluate(board)
        board.pop()

        if board.turn == chess.WHITE:
            if score > best_score:
                best_score = score
                best_move = candidate
        else:
            if score < best_score:
                best_score = score
                best_move = candidate

    return best_score, best_move

board = chess.Board()
start = time.time()
score, move = zhiar_search(board, depth=4)
print(f"Best move: {move.uci() if move else '?'} | Score: {score} | Time: {time.time()-start:.3f} seconds")
