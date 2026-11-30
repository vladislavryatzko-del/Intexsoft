import config
import game


def test_config_is_consistent():
    assert 1 <= config.WIN_LENGTH <= config.BOARD_SIZE
    assert config.FIRST_PLAYER in ("X", "O")
    for (r, c), mark in config.START_CELLS.items():
        assert 0 <= r < config.BOARD_SIZE and 0 <= c < config.BOARD_SIZE
        assert mark in ("X", "O")


def test_new_board_has_configured_size():
    board = game.new_board()
    assert len(board) == config.BOARD_SIZE
    assert all(len(row) == config.BOARD_SIZE for row in board)


def test_row_win_is_detected():
    board = game.new_board()
    for c in range(config.WIN_LENGTH):
        board[0][c] = "X"
    assert game.winner(board) == "X"


def test_empty_board_has_no_winner_unless_start_cells_win():
    assert game.winner(game.new_board()) is None
