"""
Project 3: Tic-Tac-Toe (X-O) Game  -  single-file submission
=============================================================
Run game      :  python tictactoe.py
Run tests     :  python tictactoe.py --test
Show UML      :  python tictactoe.py --uml

UML CLASS DIAGRAM
-----------------
                         +------------------+
                         |       Game       |  runs loop, turns, scores
                         +------------------+
                          | has-a         | has-a
                          v 1             v 2
        +-----------------+      +---------------------+
        |      Board      |      |   Player (abstract) |
        | - cells[9]      |      | + symbol            |
        | + place()       |      | + choose_move(b)*   |
        | + winner()      |      +---------------------+
        | + is_draw()     |         ^                ^
        | + reset()       |         | inherits       | inherits
        +-----------------+  +-------------+   +----------------+
                             | HumanPlayer |   | ComputerPlayer |
                             | + pending   |   | - strategy     |
                             +-------------+   +----------------+
                                                       | uses (Strategy pattern)
                                                       v
                                         +---------------------------+
                                         |  Strategy (interface)     |
                                         |  + pick(board, me, opp)*  |
                                         +---------------------------+
                                            ^          ^           ^
                                  RandomStrategy  MediumStrategy  MinimaxStrategy
                                    (Easy)          (Medium)         (Hard)

MINIMAX EXPLANATION
-------------------
Minimax searches the whole game tree. The computer ("max") tries to maximise
the score, the opponent ("min") tries to minimise it. Leaf scores:
    computer wins  -> +10 - depth   (faster win is better)
    opponent wins  -> depth - 10    (slower loss is better)
    draw           ->  0
At each node, max picks the child with the highest score, min the lowest.
Alpha-beta pruning skips branches that cannot change the final decision
(alpha = best value max can guarantee, beta = best value min can guarantee;
prune when beta <= alpha). Tic-Tac-Toe is small, so the tree is searched
completely and the Hard computer is unbeatable (best result for you = draw).

OOP CONCEPTS
------------
Polymorphism : Game treats HumanPlayer / ComputerPlayer identically.
Inheritance  : Player hierarchy; Strategy implementations.
Strategy     : difficulty changes without modifying ComputerPlayer.
Encapsulation: board state changes only through validated place()/reset().
"""
import random
import sys
import unittest
from abc import ABC, abstractmethod


# ----------------------------------------------------------------- Board ---
class Board:
    LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

    def __init__(self):
        self._cells = [""] * 9

    def __getitem__(self, i):
        return self._cells[i]

    def place(self, i, mark):
        if not 0 <= i < 9 or self._cells[i]:
            raise ValueError(f"Invalid move: {i}")
        self._cells[i] = mark

    def undo(self, i):
        self._cells[i] = ""

    def empty_cells(self):
        return [i for i, c in enumerate(self._cells) if not c]

    def winner(self):
        """Return (mark, line) if someone won, else None."""
        for a, b, c in self.LINES:
            if self._cells[a] and self._cells[a] == self._cells[b] == self._cells[c]:
                return self._cells[a], (a, b, c)
        return None

    def is_full(self):
        return not self.empty_cells()

    def is_draw(self):
        return self.is_full() and self.winner() is None

    def reset(self):
        self._cells = [""] * 9


# ------------------------------------------------------------ Strategies ---
class Strategy(ABC):
    @abstractmethod
    def pick(self, board, me, opp):
        ...


class RandomStrategy(Strategy):  # Easy
    def pick(self, board, me, opp):
        return random.choice(board.empty_cells())


class MediumStrategy(Strategy):  # wins / blocks when possible
    def pick(self, board, me, opp):
        for mark in (me, opp):
            for i in board.empty_cells():
                board.place(i, mark)
                won = board.winner()
                board.undo(i)
                if won:
                    return i
        return random.choice(board.empty_cells())


class MinimaxStrategy(Strategy):  # Hard (unbeatable)
    def pick(self, board, me, opp):
        best, moves = -99, []
        for i in board.empty_cells():
            board.place(i, me)
            score = self._minimax(board, False, me, opp, -99, 99, 1)
            board.undo(i)
            if score > best:
                best, moves = score, [i]
            elif score == best:
                moves.append(i)
        return random.choice(moves)

    def _minimax(self, board, maximizing, me, opp, alpha, beta, depth):
        w = board.winner()
        if w:
            return 10 - depth if w[0] == me else depth - 10
        if board.is_full():
            return 0
        best = -99 if maximizing else 99
        for i in board.empty_cells():
            board.place(i, me if maximizing else opp)
            s = self._minimax(board, not maximizing, me, opp, alpha, beta, depth + 1)
            board.undo(i)
            if maximizing:
                best, alpha = max(best, s), max(alpha, s)
            else:
                best, beta = min(best, s), min(beta, s)
            if beta <= alpha:
                break
        return best


STRATEGIES = {"Easy": RandomStrategy, "Medium": MediumStrategy, "Hard": MinimaxStrategy}


# --------------------------------------------------------------- Players ---
class Player(ABC):
    def __init__(self, symbol):
        self.symbol = symbol

    @abstractmethod
    def choose_move(self, board):
        ...


class HumanPlayer(Player):
    def __init__(self, symbol):
        super().__init__(symbol)
        self.pending = None  # set by GUI click

    def choose_move(self, board):
        move, self.pending = self.pending, None
        return move


class ComputerPlayer(Player):
    def __init__(self, symbol, strategy):
        super().__init__(symbol)
        self.strategy = strategy

    def choose_move(self, board):
        opp = "O" if self.symbol == "X" else "X"
        return self.strategy.pick(board, self.symbol, opp)


# ------------------------------------------------------------------ Game ---
class Game:
    def __init__(self):
        self.board = Board()
        self.scores = {"X": 0, "O": 0, "Draw": 0}
        self.configure()

    def configure(self, mode="PvC", difficulty="Hard", human="X", first="X"):
        other = "O" if human == "X" else "X"
        if mode == "PvP":
            self.players = {"X": HumanPlayer("X"), "O": HumanPlayer("O")}
        else:
            self.players = {human: HumanPlayer(human), other: ComputerPlayer(other, STRATEGIES[difficulty]())}
        self.first = first
        self.new_round()

    def new_round(self):
        self.board.reset()
        self.current = self.players[self.first]
        self.over, self.result, self.line = False, None, ()

    def reset_scores(self):
        self.scores = {"X": 0, "O": 0, "Draw": 0}

    def step(self):
        """Ask current player for a move. Returns the move or None."""
        if self.over:
            return None
        move = self.current.choose_move(self.board)
        if move is None:
            return None
        try:
            self.board.place(move, self.current.symbol)
        except ValueError:
            return None
        w = self.board.winner()
        if w:
            self.over, self.result, self.line = True, w[0], w[1]
            self.scores[w[0]] += 1
        elif self.board.is_full():
            self.over, self.result = True, "Draw"
            self.scores["Draw"] += 1
        else:
            self.current = self.players["O" if self.current.symbol == "X" else "X"]
        return move


# ----------------------------------------------------------------- Tests ---
class TestTicTacToe(unittest.TestCase):
    def fill(self, marks):
        b = Board()
        for i, m in enumerate(marks):
            if m != ".":
                b.place(i, m)
        return b

    def test_all_win_lines(self):
        for line in Board.LINES:
            for mark in "XO":
                b = Board()
                for i in line:
                    b.place(i, mark)
                self.assertEqual(b.winner(), (mark, line))

    def test_draw(self):
        b = self.fill("XOXXOOOXX")
        self.assertIsNone(b.winner())
        self.assertTrue(b.is_draw())

    def test_no_winner_empty(self):
        self.assertIsNone(Board().winner())
        self.assertFalse(Board().is_draw())

    def test_invalid_moves(self):
        b = Board()
        b.place(4, "X")
        for bad in (4, -1, 9):
            with self.assertRaises(ValueError):
                b.place(bad, "O")

    def test_reset(self):
        b = self.fill("XXX......")
        b.reset()
        self.assertEqual(len(b.empty_cells()), 9)

    def test_medium_wins_and_blocks(self):
        self.assertEqual(MediumStrategy().pick(self.fill("OO.XX...."), "O", "X"), 2)  # win
        self.assertEqual(MediumStrategy().pick(self.fill("XX.O....."), "O", "X"), 2)  # block

    def test_minimax_takes_win_and_blocks(self):
        self.assertEqual(MinimaxStrategy().pick(self.fill("XX.OO...."), "X", "O"), 2)
        self.assertEqual(MinimaxStrategy().pick(self.fill("XX.O....."), "O", "X"), 2)

    def test_minimax_never_loses(self):
        """Minimax as O against EVERY possible X line of play."""
        def explore(b, turn):
            if b.winner():
                self.assertEqual(b.winner()[0], "X" if False else b.winner()[0])
                self.assertNotEqual(b.winner()[0], "X", "Minimax lost!")
                return
            if b.is_full():
                return
            if turn == "X":
                for i in b.empty_cells():
                    b.place(i, "X"); explore(b, "O"); b.undo(i)
            else:
                i = MinimaxStrategy().pick(b, "O", "X")
                b.place(i, "O"); explore(b, "X"); b.undo(i)
        explore(Board(), "X")

    def test_game_polymorphism_and_scores(self):
        g = Game()
        g.configure("PvP", first="X")
        for m in (0, 3, 1, 4, 2):
            g.current.pending = m
            g.step()
        self.assertTrue(g.over)
        self.assertEqual((g.result, g.scores["X"]), ("X", 1))
        g.new_round()
        self.assertFalse(g.over)
        self.assertEqual(g.scores["X"], 1)  # score persists across rounds

    def test_game_draw_detection(self):
        g = Game()
        g.configure("PvP", first="X")
        for m in (0, 1, 2, 4, 3, 5, 7, 6, 8):
            g.current.pending = m
            g.step()
        self.assertEqual(g.result, "Draw")
        self.assertEqual(g.scores["Draw"], 1)

    def test_occupied_cell_ignored(self):
        g = Game()
        g.configure("PvP")
        g.current.pending = 0; g.step()
        g.current.pending = 0
        self.assertIsNone(g.step())
        self.assertEqual(g.current.symbol, "O")


# ------------------------------------------------------------------- GUI ---
def run_gui():
    import tkinter as tk

    BG, CARD, CELL, HOVER = "#0f172a", "#1e293b", "#273449", "#334155"
    CX, CO, WIN, TXT, MUTED, ACC = "#38bdf8", "#f472b6", "#22c55e", "#e2e8f0", "#94a3b8", "#6366f1"
    COLORS = {"X": CX, "O": CO}

    class Segmented(tk.Frame):
        def __init__(self, master, options, default, command):
            super().__init__(master, bg=CARD)
            self.value, self.command, self.btns = default, command, {}
            for o in options:
                b = tk.Label(self, text=o, font=("Segoe UI", 10, "bold"), padx=12, pady=5, cursor="hand2")
                b.pack(side="left", padx=2)
                b.bind("<Button-1>", lambda e, o=o: self.set(o))
                self.btns[o] = b
            self.paint()

        def set(self, o):
            self.value = o
            self.paint()
            self.command()

        def paint(self):
            for o, b in self.btns.items():
                b.config(bg=ACC if o == self.value else CELL, fg="white" if o == self.value else MUTED)

        def enable(self, on):
            for b in self.btns.values():
                b.config(state="normal" if on else "disabled")

    class App(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Tic-Tac-Toe")
            self.configure(bg=BG)
            self.resizable(False, False)
            self.game = Game()

            tk.Label(self, text="TIC · TAC · TOE", font=("Segoe UI", 24, "bold"), bg=BG, fg=TXT).pack(pady=(18, 4))
            self.status = tk.Label(self, font=("Segoe UI", 13), bg=BG, fg=MUTED)
            self.status.pack()

            sb = tk.Frame(self, bg=BG)
            sb.pack(pady=12)
            self.score = {}
            for k, c in (("X", CX), ("Draw", MUTED), ("O", CO)):
                card = tk.Frame(sb, bg=CARD, padx=22, pady=8)
                card.pack(side="left", padx=6)
                tk.Label(card, text=k, font=("Segoe UI", 10, "bold"), bg=CARD, fg=c).pack()
                self.score[k] = tk.Label(card, text="0", font=("Segoe UI", 22, "bold"), bg=CARD, fg=TXT)
                self.score[k].pack()

            grid = tk.Frame(self, bg=BG)
            grid.pack(padx=20, pady=6)
            self.cells = []
            for i in range(9):
                c = tk.Label(grid, width=4, height=1, font=("Segoe UI", 44, "bold"), bg=CELL, fg=TXT, cursor="hand2")
                c.grid(row=i // 3, column=i % 3, padx=5, pady=5, ipadx=6)
                c.bind("<Button-1>", lambda e, i=i: self.click(i))
                c.bind("<Enter>", lambda e, i=i: self.hover(i, True))
                c.bind("<Leave>", lambda e, i=i: self.hover(i, False))
                self.cells.append(c)

            panel = tk.Frame(self, bg=CARD, padx=14, pady=10)
            panel.pack(fill="x", padx=20, pady=12)
            self.mode = self.row(panel, "Mode", ["PvP", "PvC"], "PvC")
            self.diff = self.row(panel, "Level", ["Easy", "Medium", "Hard"], "Hard")
            self.me = self.row(panel, "You are", ["X", "O"], "X")
            self.first = self.row(panel, "Starts", ["X", "O"], "X")

            bt = tk.Frame(self, bg=BG)
            bt.pack(pady=(0, 18))
            for text, cmd, col in (("Restart round", self.restart, ACC), ("Reset scores", self.reset_all, HOVER)):
                tk.Label(bt, text=text, font=("Segoe UI", 11, "bold"), bg=col, fg="white", padx=16, pady=8,
                         cursor="hand2").pack(side="left", padx=6)
                bt.winfo_children()[-1].bind("<Button-1>", lambda e, cmd=cmd: cmd())
            self.apply(reset=True)

        def row(self, parent, label, options, default):
            f = tk.Frame(parent, bg=CARD)
            f.pack(fill="x", pady=3)
            tk.Label(f, text=label, width=8, anchor="w", font=("Segoe UI", 10), bg=CARD, fg=MUTED).pack(side="left")
            s = Segmented(f, options, default, lambda: self.apply(reset=True))
            s.pack(side="left")
            return s

        def apply(self, reset=False):
            pvc = self.mode.value == "PvC"
            self.diff.enable(pvc); self.me.enable(pvc)
            self.game.configure(self.mode.value, self.diff.value, self.me.value, self.first.value)
            if reset:
                self.game.reset_scores()
            self.refresh()
            self.after(300, self.auto)

        def restart(self):
            self.game.new_round()
            self.refresh()
            self.after(300, self.auto)

        def reset_all(self):
            self.game.reset_scores()
            self.restart()

        def hover(self, i, on):
            if not self.game.over and not self.game.board[i] and not self.busy():
                self.cells[i].config(bg=HOVER if on else CELL)

        def busy(self):
            return isinstance(self.game.current, ComputerPlayer)

        def click(self, i):
            p = self.game.current
            if self.game.over or not isinstance(p, HumanPlayer) or self.game.board[i]:
                return
            p.pending = i
            self.game.step()
            self.refresh()
            self.after(350, self.auto)

        def auto(self):
            if not self.game.over and self.busy():
                self.game.step()
                self.refresh()

        def refresh(self):
            g = self.game
            for i, c in enumerate(self.cells):
                m = g.board[i]
                c.config(text=m, fg=COLORS.get(m, TXT), bg=CELL, cursor="arrow" if m or g.over else "hand2")
            for i in g.line:
                self.cells[i].config(bg="#14532d", fg=WIN)
            for k, l in self.score.items():
                l.config(text=g.scores[k])
            if g.over:
                msg = "It's a draw!" if g.result == "Draw" else f"{g.result} wins!"
                self.status.config(text=msg, fg=WIN if g.result != "Draw" else MUTED)
            else:
                self.status.config(text=f"{g.current.symbol}'s turn", fg=COLORS[g.current.symbol])

    App().mainloop()


# ------------------------------------------------------------------ Main ---
if __name__ == "__main__":
    if "--test" in sys.argv:
        unittest.main(argv=[sys.argv[0], "-v"])
    elif "--uml" in sys.argv:
        print(__doc__)
    else:
        run_gui()
