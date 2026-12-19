import random
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
]


def check_winner(board):
    """Return (winner, line) where winner is 'X', 'O', 'draw' or None."""
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], [a, b, c]
    if all(board):
        return "draw", []
    return None, []


def minimax(board, is_ai_turn, ai, human):
    winner, _ = check_winner(board)
    if winner == ai:
        return 1
    if winner == human:
        return -1
    if winner == "draw":
        return 0

    scores = []
    for i in range(9):
        if not board[i]:
            board[i] = ai if is_ai_turn else human
            scores.append(minimax(board, not is_ai_turn, ai, human))
            board[i] = ""
    return max(scores) if is_ai_turn else min(scores)


def best_move(board, ai, human):
    best_score, best_idx = -2, None
    for i in range(9):
        if not board[i]:
            board[i] = ai
            score = minimax(board, False, ai, human)
            board[i] = ""
            if score > best_score:
                best_score, best_idx = score, i
    return best_idx


def random_move(board):
    empty = [i for i, v in enumerate(board) if not v]
    return random.choice(empty) if empty else None


def pick_ai_move(board, ai, human, difficulty):
    if difficulty == "easy":
        return random_move(board)
    if difficulty == "medium" and random.random() < 0.5:
        return random_move(board)
    return best_move(board, ai, human)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/ai-move", methods=["POST"])
def ai_move():
    """Receive the board, return the computer's move and the game status."""
    data = request.get_json(silent=True) or {}
    board = data.get("board", [])
    human = data.get("human", "X")
    difficulty = data.get("difficulty", "hard")

    if (
        not isinstance(board, list)
        or len(board) != 9
        or any(c not in ("", "X", "O") for c in board)
        or human not in ("X", "O")
    ):
        return jsonify({"error": "Invalid board"}), 400

    ai = "O" if human == "X" else "X"

    winner, _ = check_winner(board)
    if winner:
        return jsonify({"move": None, "winner": winner})

    move = pick_ai_move(board, ai, human, difficulty)
    if move is not None:
        board[move] = ai

    winner, line = check_winner(board)
    return jsonify({"move": move, "winner": winner, "line": line})


if __name__ == "__main__":
    app.run(debug=True)