# game_logic.py
def check_winner(board):
    for row in board:
        if row[0] == row[1] == row[2] != "":
            return row[0]
    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] != "":
            return board[0][col]
    if board[0][0] == board[1][1] == board[2][2] != "":
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] != "":
        return board[0][2]
    return None

def is_draw(board):
    return all(cell != "" for row in board for cell in row)

def get_winning_cells(board, winner):
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] == winner:
            return [(i, 0), (i, 1), (i, 2)]
    for j in range(3):
        if board[0][j] == board[1][j] == board[2][j] == winner:
            return [(0, j), (1, j), (2, j)]
    if board[0][0] == board[1][1] == board[2][2] == winner:
        return [(0, 0), (1, 1), (2, 2)]
    if board[0][2] == board[1][1] == board[2][0] == winner:
        return [(0, 2), (1, 1), (2, 0)]
    return []