# ai.py
from game_logic import check_winner, is_draw
import random
import sys

sys.setrecursionlimit(10000)  # safety

def best_move(board, player="O", penalty_map=None):
    best_score = float("-inf")
    move = None
    opponent = "X" if player == "O" else "O"
    
    moves_scores = []
    for i in range(3):
        for j in range(3):
            if board[i][j] == "":
                board[i][j] = player
                score = minimax(board, 0, False, float("-inf"), float("inf"), player, opponent, penalty_map)
                board[i][j] = ""
                if penalty_map and (i, j) in penalty_map:
                    score -= penalty_map[(i, j)]
                moves_scores.append((score, (i, j)))
                if score > best_score:
                    best_score = score
                    move = (i, j)
    
    if moves_scores:
        best_moves = [m for s, m in moves_scores if s == best_score]
        if best_moves:
            move = random.choice(best_moves)
    return move

def minimax(board, depth, is_max, alpha, beta, player, opponent, penalty_map=None):
    # Base cases
    w = check_winner(board)
    if w == player:
        return 10 - depth
    if w == opponent:
        return depth - 10
    if is_draw(board):
        return 0
    # Depth limit (safety, max depth 9)
    if depth > 9:
        return 0

    if is_max:
        best = float("-inf")
        for i in range(3):
            for j in range(3):
                if board[i][j] == "":
                    board[i][j] = player
                    score = minimax(board, depth + 1, False, alpha, beta, player, opponent, penalty_map)
                    board[i][j] = ""
                    if penalty_map and (i, j) in penalty_map:
                        score -= penalty_map[(i, j)]
                    best = max(best, score)
                    alpha = max(alpha, score)
                    if beta <= alpha:
                        break
        return best
    else:
        best = float("inf")
        for i in range(3):
            for j in range(3):
                if board[i][j] == "":
                    board[i][j] = opponent
                    score = minimax(board, depth + 1, True, alpha, beta, player, opponent, penalty_map)
                    board[i][j] = ""
                    if penalty_map and (i, j) in penalty_map:
                        score += penalty_map[(i, j)]
                    best = min(best, score)
                    beta = min(beta, score)
                    if beta <= alpha:
                        break
        return best

def get_confidence(board, player="O"):
    opponent = "X" if player == "O" else "O"
    empty = [(i, j) for i in range(3) for j in range(3) if board[i][j] == ""]
    if not empty:
        return 100
    best_score = float("-inf")
    for i, j in empty:
        board[i][j] = player
        score = minimax(board, 0, False, -float("inf"), float("inf"), player, opponent)
        board[i][j] = ""
        best_score = max(best_score, score)
    # Convert from -10..10 to 0..100
    return min(100, max(0, int((best_score + 10) * 5)))