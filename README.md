# Tic Tac Toe

A Tic Tac Toe game in Python with a modern Tkinter GUI. Play against a friend or against the computer at three difficulty levels.

## Features

- Player vs Player and Player vs Computer modes
- Three difficulty levels:
  - **Easy**: random moves
  - **Medium**: wins or blocks when possible, otherwise random
  - **Hard**: Minimax with alpha-beta pruning (unbeatable)
- Choose your symbol (X/O) and who starts
- Score tracking across rounds (X / O / Draws)
- Winning line highlight
- Unit tests, including a test proving Minimax never loses

## How to Run

```
python tictactoe.py
```

Run the tests:

```
python tictactoe.py --test
```

Print the UML class diagram:

```
python tictactoe.py --uml
```

## Design

- **OOP**: `Board`, `Game`, and a `Player` hierarchy (`HumanPlayer`, `ComputerPlayer`)
- **Strategy pattern**: `RandomStrategy`, `MediumStrategy`, `MinimaxStrategy` are interchangeable
- **Polymorphism**: `Game` treats human and computer players the same way
- **Encapsulation**: board state changes only through validated `place()` / `reset()`

## Requirements

Python 3.8+ (Tkinter is included with the standard Python installer on Windows).
