# Tetris

A classic Tetris game implementation in Python using pygame.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.0+-green.svg)

## Features

- **All 7 Tetrominoes**: I, O, T, S, Z, J, L pieces with authentic colors
- **Smooth Controls**: Responsive movement, rotation, and drops
- **Ghost Piece**: Shows where the current piece will land
- **Next Piece Preview**: See the upcoming piece
- **Scoring System**: Points based on lines cleared (more lines = more points)
- **Levels**: Speed increases every 10 lines cleared
- **Pause & Restart**: Take breaks or try again
- **Game Over Detection**: Clean end-game screen

## Installation

1. Ensure you have Python 3.8 or later installed
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## How to Play

Run the game:

```bash
python tetris.py
```

### Controls

| Key | Action |
|-----|--------|
| ← / → | Move piece left/right |
| ↑ | Rotate clockwise |
| ↓ | Soft drop (move down faster) |
| Space | Hard drop (instant drop) |
| P | Pause/Resume |
| R | Restart (when game over) |
| ESC | Quit |

### Scoring

| Lines Cleared | Base Points |
|---------------|-------------|
| 1 (Single) | 100 |
| 2 (Double) | 300 |
| 3 (Triple) | 500 |
| 4 (Tetris) | 800 |

Points are multiplied by your current level!

### Levels

- Game starts at Level 1
- Every 10 lines cleared increases the level
- Higher levels = faster drop speed (more challenging!)

## Project Structure

```
tetris-game/
├── tetris.py        # Main game file
├── requirements.txt # Python dependencies
└── README.md        # This file
```

## Technical Details

- **Grid Size**: 10 × 20 blocks (standard Tetris dimensions)
- **Block Size**: 30 × 30 pixels
- **Frame Rate**: 60 FPS
- **Wall Kicks**: Basic wall kick system for rotation near walls

## License

MIT License - feel free to use, modify, and distribute.
