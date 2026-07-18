"""
Sudoku Game — Generator, Solver, and Playable Console Game
=============================================================
Run: python sudoku.py

Features:
- Random puzzle generator (3 difficulty levels)
- Backtracking solver (also usable to check/validate a board)
- Playable console interface with move validation
- Solve-for-me option and hint system
"""

"""
Sudoku Game — Generator, Solver, and Playable Console Game
=============================================================
Run: python sudoku.py

Features:
- Random puzzle generator (3 difficulty levels)
- Backtracking solver (also usable to check/validate a board)
- Playable console interface with move validation
- Solve-for-me option and hint system
"""

import random
import copy
import time

N = 9
BOX = 3


# ----------------------------- Core Sudoku Logic -----------------------------

def is_valid(board, row, col, num):
    """Check if placing `num` at (row, col) is valid."""
    # Row check
    if num in board[row]:
        return False
    # Column check
    if num in [board[r][col] for r in range(N)]:
        return False
    # Box check
    start_row, start_col = BOX * (row // BOX), BOX * (col // BOX)
    for r in range(start_row, start_row + BOX):
        for c in range(start_col, start_col + BOX):
            if board[r][c] == num:
                return False
    return True


def find_empty(board):
    """Find next empty cell (value 0). Returns (row, col) or None."""
    for r in range(N):
        for c in range(N):
            if board[r][c] == 0:
                return r, c
    return None


def solve(board):
    """Solve the board in-place using backtracking. Returns True if solved."""
    empty = find_empty(board)
    if not empty:
        return True
    row, col = empty

    nums = list(range(1, 10))
    random.shuffle(nums)  # randomize for puzzle generation variety
    for num in nums:
        if is_valid(board, row, col, num):
            board[row][col] = num
            if solve(board):
                return True
            board[row][col] = 0
    return False


def count_solutions(board, limit=2):
    """Count solutions up to `limit` (used to ensure puzzle has unique solution)."""
    empty = find_empty(board)
    if not empty:
        return 1
    row, col = empty
    count = 0
    for num in range(1, 10):
        if is_valid(board, row, col, num):
            board[row][col] = num
            count += count_solutions(board, limit)
            board[row][col] = 0
            if count >= limit:
                break
    return count


# ----------------------------- Puzzle Generator -----------------------------

def generate_full_board():
    """Generate a fully solved, valid Sudoku board."""
    board = [[0] * N for _ in range(N)]
    solve(board)
    return board


def generate_puzzle(difficulty="medium"):
    """
    Generate a puzzle by removing cells from a full solution,
    ensuring the puzzle still has a unique solution.
    """
    difficulty_map = {
        "easy": 36,     # cells remaining
        "medium": 30,
        "hard": 24,
    }
    clues = difficulty_map.get(difficulty, 30)

    full_board = generate_full_board()
    puzzle = copy.deepcopy(full_board)

    cells = [(r, c) for r in range(N) for c in range(N)]
    random.shuffle(cells)

    cells_to_remove = (N * N) - clues

    removed = 0
    for (r, c) in cells:
        if removed >= cells_to_remove:
            break
        backup = puzzle[r][c]
        puzzle[r][c] = 0

        # Check uniqueness
        test_board = copy.deepcopy(puzzle)
        if count_solutions(test_board, limit=2) != 1:
            puzzle[r][c] = backup  # revert, not safe to remove
        else:
            removed += 1

    return puzzle, full_board


# ----------------------------- Display Helpers -----------------------------

def print_board(board, original=None):
    """Pretty-print the board. If `original` given, marks user-filled cells."""
    horizontal = "+-------+-------+-------+"
    print(horizontal)
    for r in range(N):
        row_str = "| "
        for c in range(N):
            val = board[r][c]
            cell = str(val) if val != 0 else "."
            row_str += cell + " "
            if (c + 1) % BOX == 0:
                row_str += "| "
        print(row_str)
        if (r + 1) % BOX == 0:
            print(horizontal)


def board_is_full(board):
    return all(board[r][c] != 0 for r in range(N) for c in range(N))


# ----------------------------- Game Loop -----------------------------

def play_game():
    print("\n=== SUDOKU ===")
    print("Choose difficulty:")
    print("1. Easy")
    print("2. Medium")
    print("3. Hard")
    choice = input("Enter choice (1-3): ").strip()
    difficulty = {"1": "easy", "2": "medium", "3": "hard"}.get(choice, "medium")

    print(f"\nGenerating {difficulty} puzzle...")
    start = time.time()
    puzzle, solution = generate_puzzle(difficulty)
    print(f"Puzzle ready in {time.time() - start:.2f}s\n")

    board = copy.deepcopy(puzzle)
    fixed_cells = {(r, c) for r in range(N) for c in range(N) if puzzle[r][c] != 0}
    auto_solved = False  # tracks whether 'solve' command was used

    print("Commands:")
    print("  Enter move as: row col value   (e.g. '3 5 7')  [1-indexed]")
    print("  'hint'   -> reveal one correct cell")
    print("  'solve'  -> auto-solve the puzzle")
    print("  'reset'  -> reset to original puzzle")
    print("  'quit'   -> exit\n")

    while True:
        print_board(board)

        if board_is_full(board):
            if board == solution and not auto_solved:
                print("\n🎉 Congratulations! You solved the puzzle correctly!\n")
            elif board == solution and auto_solved:
                print("\n(This is the auto-solved answer, shown above.)\n")
            else:
                print("\nBoard is full but contains errors. Type 'reset' or fix your entries.\n")
            # allow continuing to fix/quit
        cmd = input("\nYour move: ").strip().lower()

        if cmd == "quit":
            print("Thanks for playing!")
            break

        elif cmd == "reset":
            board = copy.deepcopy(puzzle)
            auto_solved = False
            print("Board reset.\n")
            continue

        elif cmd == "solve":
            board = copy.deepcopy(solution)
            auto_solved = True
            print("Here's the full solution:\n")
            continue

        elif cmd == "hint":
            empties = [(r, c) for r in range(N) for c in range(N) if board[r][c] == 0]
            if not empties:
                print("No empty cells left!\n")
                continue
            r, c = random.choice(empties)
            board[r][c] = solution[r][c]
            print(f"Hint: Placed {solution[r][c]} at row {r+1}, col {c+1}\n")
            continue

        # Parse "row col value"
        parts = cmd.split()
        if len(parts) != 3:
            print("Invalid input. Use format: row col value (e.g. '3 5 7')\n")
            continue

        try:
            row, col, val = int(parts[0]) - 1, int(parts[1]) - 1, int(parts[2])
        except ValueError:
            print("Please enter numbers only.\n")
            continue

        if not (0 <= row < N and 0 <= col < N and 1 <= val <= 9):
            print("Row/col must be 1-9, value must be 1-9.\n")
            continue

        if (row, col) in fixed_cells:
            print("That cell is a given clue and cannot be changed.\n")
            continue

        if solution[row][col] != val:
            print("❌ That's not correct for this cell. Try again.\n")
            continue

        board[row][col] = val
        print("✅ Correct!\n")


# ----------------------------- Entry Point -----------------------------

if __name__ == "__main__":
    play_game()