#!/usr/bin/env python3
"""
Classic Tetris Game
A fully-featured Tetris implementation using pygame.

Controls:
    Left/Right Arrow: Move piece
    Up Arrow: Rotate clockwise
    Down Arrow: Soft drop
    Space: Hard drop
    P: Pause
    R: Restart (when game over)
    ESC: Quit
"""

import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Screen dimensions
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDEBAR_WIDTH = 200
SCREEN_WIDTH = GRID_WIDTH * BLOCK_SIZE + SIDEBAR_WIDTH
SCREEN_HEIGHT = GRID_HEIGHT * BLOCK_SIZE

# Colors (RGB)
COLORS = {
    'black': (0, 0, 0),
    'white': (255, 255, 255),
    'gray': (128, 128, 128),
    'dark_gray': (40, 40, 40),
    'light_gray': (200, 200, 200),
    'cyan': (0, 255, 255),      # I piece
    'yellow': (255, 255, 0),    # O piece
    'purple': (128, 0, 128),    # T piece
    'green': (0, 255, 0),       # S piece
    'red': (255, 0, 0),         # Z piece
    'blue': (0, 0, 255),        # J piece
    'orange': (255, 165, 0),    # L piece
    'ghost': (100, 100, 100),   # Ghost piece
}

# Tetromino shapes (relative coordinates from center)
# Each shape has 4 rotation states
SHAPES = {
    'I': [
        [(0, -1), (0, 0), (0, 1), (0, 2)],
        [(-1, 0), (0, 0), (1, 0), (2, 0)],
        [(0, -1), (0, 0), (0, 1), (0, 2)],
        [(-1, 0), (0, 0), (1, 0), (2, 0)],
    ],
    'O': [
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
    ],
    'T': [
        [(0, 0), (-1, 0), (1, 0), (0, -1)],
        [(0, 0), (0, -1), (0, 1), (1, 0)],
        [(0, 0), (-1, 0), (1, 0), (0, 1)],
        [(0, 0), (0, -1), (0, 1), (-1, 0)],
    ],
    'S': [
        [(0, 0), (1, 0), (0, 1), (-1, 1)],
        [(0, 0), (0, -1), (1, 0), (1, 1)],
        [(0, 0), (1, 0), (0, 1), (-1, 1)],
        [(0, 0), (0, -1), (1, 0), (1, 1)],
    ],
    'Z': [
        [(0, 0), (-1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (1, -1), (0, 1)],
        [(0, 0), (-1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (1, -1), (0, 1)],
    ],
    'J': [
        [(0, 0), (-1, 0), (1, 0), (-1, -1)],
        [(0, 0), (0, -1), (0, 1), (1, -1)],
        [(0, 0), (-1, 0), (1, 0), (1, 1)],
        [(0, 0), (0, -1), (0, 1), (-1, 1)],
    ],
    'L': [
        [(0, 0), (-1, 0), (1, 0), (1, -1)],
        [(0, 0), (0, -1), (0, 1), (1, 1)],
        [(0, 0), (-1, 0), (1, 0), (-1, 1)],
        [(0, 0), (0, -1), (0, 1), (-1, -1)],
    ],
}

SHAPE_COLORS = {
    'I': COLORS['cyan'],
    'O': COLORS['yellow'],
    'T': COLORS['purple'],
    'S': COLORS['green'],
    'Z': COLORS['red'],
    'J': COLORS['blue'],
    'L': COLORS['orange'],
}


class Tetromino:
    """Represents a falling tetromino piece."""
    
    def __init__(self, shape_type, x=None, y=None):
        self.shape_type = shape_type
        self.x = x if x is not None else GRID_WIDTH // 2
        self.y = y if y is not None else 0
        self.rotation = 0
        self.color = SHAPE_COLORS[shape_type]
    
    def get_blocks(self, rotation=None):
        """Get absolute block positions for current rotation."""
        if rotation is None:
            rotation = self.rotation
        return [
            (self.x + dx, self.y + dy) 
            for dx, dy in SHAPES[self.shape_type][rotation]
        ]
    
    def rotate(self, direction=1):
        """Rotate piece. direction: 1=clockwise, -1=counter-clockwise."""
        self.rotation = (self.rotation + direction) % 4
    
    def move(self, dx, dy):
        """Move piece by offset."""
        self.x += dx
        self.y += dy


class TetrisGame:
    """Main Tetris game class."""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tetris")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.reset_game()
    
    def reset_game(self):
        """Reset the game state."""
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = None
        self.next_piece = None
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.paused = False
        self.drop_time = 0
        self.drop_interval = 1000  # ms between drops
        self.spawn_piece()
    
    def spawn_piece(self):
        """Spawn a new piece at the top."""
        if self.next_piece is None:
            self.next_piece = Tetromino(random.choice(list(SHAPES.keys())))
        
        self.current_piece = self.next_piece
        self.current_piece.x = GRID_WIDTH // 2
        self.current_piece.y = 0
        self.next_piece = Tetromino(random.choice(list(SHAPES.keys())))
        
        # Check if spawn position is valid (game over check)
        if not self.is_valid_position(self.current_piece):
            self.game_over = True
    
    def is_valid_position(self, piece, dx=0, dy=0, rotation=None):
        """Check if piece position is valid."""
        test_piece = Tetromino(piece.shape_type, piece.x + dx, piece.y + dy)
        test_piece.rotation = rotation if rotation is not None else piece.rotation
        
        for x, y in test_piece.get_blocks():
            # Check bounds
            if x < 0 or x >= GRID_WIDTH or y >= GRID_HEIGHT:
                return False
            # Check collision with placed blocks (only if y >= 0)
            if y >= 0 and self.grid[y][x] is not None:
                return False
        return True
    
    def lock_piece(self):
        """Lock current piece in place and check for line clears."""
        for x, y in self.current_piece.get_blocks():
            if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
                self.grid[y][x] = self.current_piece.color
        
        self.clear_lines()
        self.spawn_piece()
    
    def clear_lines(self):
        """Clear completed lines and update score."""
        lines_to_clear = []
        for y in range(GRID_HEIGHT):
            if all(self.grid[y][x] is not None for x in range(GRID_WIDTH)):
                lines_to_clear.append(y)
        
        if lines_to_clear:
            # Remove cleared lines and add empty ones at top
            for y in sorted(lines_to_clear, reverse=True):
                del self.grid[y]
                self.grid.insert(0, [None for _ in range(GRID_WIDTH)])
            
            # Update score (more lines = more points)
            line_scores = {1: 100, 2: 300, 3: 500, 4: 800}
            self.score += line_scores.get(len(lines_to_clear), 0) * self.level
            self.lines_cleared += len(lines_to_clear)
            
            # Level up every 10 lines
            new_level = self.lines_cleared // 10 + 1
            if new_level > self.level:
                self.level = new_level
                # Increase speed
                self.drop_interval = max(100, 1000 - (self.level - 1) * 100)
    
    def get_ghost_position(self):
        """Get the position where the piece would land."""
        ghost = Tetromino(self.current_piece.shape_type, 
                          self.current_piece.x, 
                          self.current_piece.y)
        ghost.rotation = self.current_piece.rotation
        
        while self.is_valid_position(ghost, dy=1):
            ghost.y += 1
        
        return ghost
    
    def move_piece(self, dx, dy):
        """Try to move the current piece."""
        if self.is_valid_position(self.current_piece, dx=dx, dy=dy):
            self.current_piece.move(dx, dy)
            return True
        return False
    
    def rotate_piece(self, direction=1):
        """Try to rotate the current piece with wall kicks."""
        original_rotation = self.current_piece.rotation
        new_rotation = (original_rotation + direction) % 4
        
        # Try basic rotation
        if self.is_valid_position(self.current_piece, rotation=new_rotation):
            self.current_piece.rotation = new_rotation
            return True
        
        # Try wall kicks (offset the piece if rotation fails)
        kicks = [(-1, 0), (1, 0), (0, -1), (-2, 0), (2, 0)]
        for dx, dy in kicks:
            if self.is_valid_position(self.current_piece, dx=dx, dy=dy, rotation=new_rotation):
                self.current_piece.rotation = new_rotation
                self.current_piece.move(dx, dy)
                return True
        
        return False
    
    def hard_drop(self):
        """Instantly drop piece to bottom."""
        while self.move_piece(0, 1):
            self.score += 2  # Bonus points for hard drop
        self.lock_piece()
    
    def soft_drop(self):
        """Move piece down one row."""
        if self.move_piece(0, 1):
            self.score += 1  # Bonus point for soft drop
        else:
            self.lock_piece()
    
    def update(self, dt):
        """Update game state."""
        if self.game_over or self.paused:
            return
        
        self.drop_time += dt
        if self.drop_time >= self.drop_interval:
            self.drop_time = 0
            if not self.move_piece(0, 1):
                self.lock_piece()
    
    def draw_block(self, x, y, color, ghost=False):
        """Draw a single block."""
        rect = pygame.Rect(
            x * BLOCK_SIZE,
            y * BLOCK_SIZE,
            BLOCK_SIZE - 1,
            BLOCK_SIZE - 1
        )
        if ghost:
            pygame.draw.rect(self.screen, color, rect, 2)
        else:
            pygame.draw.rect(self.screen, color, rect)
            # Add highlight
            highlight = pygame.Rect(
                x * BLOCK_SIZE + 2,
                y * BLOCK_SIZE + 2,
                BLOCK_SIZE // 3,
                BLOCK_SIZE // 3
            )
            lighter = tuple(min(255, c + 50) for c in color)
            pygame.draw.rect(self.screen, lighter, highlight)
    
    def draw_grid(self):
        """Draw the game grid."""
        # Draw background
        pygame.draw.rect(
            self.screen, 
            COLORS['dark_gray'],
            (0, 0, GRID_WIDTH * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE)
        )
        
        # Draw grid lines
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(
                self.screen,
                COLORS['gray'],
                (x * BLOCK_SIZE, 0),
                (x * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE)
            )
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(
                self.screen,
                COLORS['gray'],
                (0, y * BLOCK_SIZE),
                (GRID_WIDTH * BLOCK_SIZE, y * BLOCK_SIZE)
            )
        
        # Draw placed blocks
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x]:
                    self.draw_block(x, y, self.grid[y][x])
        
        # Draw ghost piece
        if self.current_piece:
            ghost = self.get_ghost_position()
            for x, y in ghost.get_blocks():
                if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
                    self.draw_block(x, y, COLORS['ghost'], ghost=True)
        
        # Draw current piece
        if self.current_piece:
            for x, y in self.current_piece.get_blocks():
                if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
                    self.draw_block(x, y, self.current_piece.color)
    
    def draw_sidebar(self):
        """Draw the sidebar with score, level, and next piece."""
        sidebar_x = GRID_WIDTH * BLOCK_SIZE + 10
        
        # Draw background
        pygame.draw.rect(
            self.screen,
            COLORS['dark_gray'],
            (GRID_WIDTH * BLOCK_SIZE, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT)
        )
        
        # Draw score
        score_text = self.font.render("SCORE", True, COLORS['white'])
        self.screen.blit(score_text, (sidebar_x, 20))
        score_value = self.font.render(str(self.score), True, COLORS['cyan'])
        self.screen.blit(score_value, (sidebar_x, 50))
        
        # Draw level
        level_text = self.font.render("LEVEL", True, COLORS['white'])
        self.screen.blit(level_text, (sidebar_x, 100))
        level_value = self.font.render(str(self.level), True, COLORS['green'])
        self.screen.blit(level_value, (sidebar_x, 130))
        
        # Draw lines
        lines_text = self.font.render("LINES", True, COLORS['white'])
        self.screen.blit(lines_text, (sidebar_x, 180))
        lines_value = self.font.render(str(self.lines_cleared), True, COLORS['yellow'])
        self.screen.blit(lines_value, (sidebar_x, 210))
        
        # Draw next piece preview
        next_text = self.font.render("NEXT", True, COLORS['white'])
        self.screen.blit(next_text, (sidebar_x, 280))
        
        if self.next_piece:
            preview_x = sidebar_x + 50
            preview_y = 340
            for dx, dy in SHAPES[self.next_piece.shape_type][0]:
                rect = pygame.Rect(
                    preview_x + dx * (BLOCK_SIZE // 2 + 5),
                    preview_y + dy * (BLOCK_SIZE // 2 + 5),
                    BLOCK_SIZE // 2,
                    BLOCK_SIZE // 2
                )
                pygame.draw.rect(self.screen, self.next_piece.color, rect)
        
        # Draw controls
        controls_y = 450
        controls = [
            "CONTROLS:",
            "← → : Move",
            "↑ : Rotate",
            "↓ : Soft drop",
            "Space: Hard drop",
            "P : Pause",
        ]
        for i, text in enumerate(controls):
            color = COLORS['white'] if i == 0 else COLORS['light_gray']
            ctrl_text = self.small_font.render(text, True, color)
            self.screen.blit(ctrl_text, (sidebar_x, controls_y + i * 22))
    
    def draw_overlay(self, text, subtext=None):
        """Draw a semi-transparent overlay with text."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(COLORS['black'])
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        main_text = self.font.render(text, True, COLORS['white'])
        text_rect = main_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(main_text, text_rect)
        
        if subtext:
            sub_text = self.small_font.render(subtext, True, COLORS['light_gray'])
            sub_rect = sub_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.screen.blit(sub_text, sub_rect)
    
    def draw(self):
        """Draw everything."""
        self.screen.fill(COLORS['black'])
        self.draw_grid()
        self.draw_sidebar()
        
        if self.game_over:
            self.draw_overlay("GAME OVER", "Press R to restart")
        elif self.paused:
            self.draw_overlay("PAUSED", "Press P to resume")
        
        pygame.display.flip()
    
    def handle_input(self):
        """Handle keyboard input."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.reset_game()
                elif self.paused:
                    if event.key == pygame.K_p:
                        self.paused = False
                else:
                    if event.key == pygame.K_LEFT:
                        self.move_piece(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.move_piece(1, 0)
                    elif event.key == pygame.K_UP:
                        self.rotate_piece()
                    elif event.key == pygame.K_DOWN:
                        self.soft_drop()
                    elif event.key == pygame.K_SPACE:
                        self.hard_drop()
                    elif event.key == pygame.K_p:
                        self.paused = True
        
        return True
    
    def run(self):
        """Main game loop."""
        running = True
        while running:
            dt = self.clock.tick(60)  # 60 FPS, returns milliseconds
            running = self.handle_input()
            self.update(dt)
            self.draw()
        
        pygame.quit()
        sys.exit()


def main():
    """Entry point."""
    game = TetrisGame()
    game.run()


if __name__ == "__main__":
    main()
