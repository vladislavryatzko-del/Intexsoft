"""Минимальная логика игры. Все правила берутся из config.py."""
import config


def new_board():
    board = [["." for _ in range(config.BOARD_SIZE)] for _ in range(config.BOARD_SIZE)]
    for (r, c), mark in config.START_CELLS.items():
        board[r][c] = mark
    return board


def winner(board):
    """Возвращает 'X', 'O' или None. Ищет WIN_LENGTH одинаковых подряд."""
    n, k = config.BOARD_SIZE, config.WIN_LENGTH
    for r in range(n):
        for c in range(n):
            mark = board[r][c]
            if mark == ".":
                continue
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                end_r, end_c = r + dr * (k - 1), c + dc * (k - 1)
                if not (0 <= end_r < n and 0 <= end_c < n):
                    continue
                if all(board[r + dr * i][c + dc * i] == mark for i in range(k)):
                    return mark
    return None


def render(board):
    return "\n".join(" ".join(row) for row in board)


if __name__ == "__main__":
    print(render(new_board()))
