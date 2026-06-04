import pygame
import random
import sys

# --- Configuration & Colors ---
COLORS = {
    "bg": (200, 200, 200),
    "grid": (150, 150, 150),
    "closed": (180, 180, 180),
    "opened": (220, 220, 220),
    "mine": (200, 50, 50),
    "text": (0, 0, 0),
    "flag": (50, 150, 50)
}

# Number colors for adjacent mines
NUM_COLORS = {
    1: (0, 0, 255), 2: (0, 128, 0), 3: (255, 0, 0),
    4: (0, 0, 128), 5: (128, 0, 0), 6: (0, 128, 128),
    7: (0, 0, 0), 8: (128, 128, 128)
}

class Minesweeper:
    def __init__(self, rows, cols, mines):
        self.rows = rows
        self.cols = cols
        self.mines_count = mines
        self.cell_size = 40
        self.margin = 50 # Top margin for UI
        
        self.width = cols * self.cell_size
        self.height = rows * self.cell_size + self.margin
        
        pygame.init()
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Pygame Minesweeper")
        self.font = pygame.font.SysFont("Arial", 22, bold=True)
        
        self.reset_game()

    def reset_game(self):
        # Create grid: [is_mine, is_opened, is_flagged, adjacent_count]
        self.grid = [[[False, False, False, 0] for _ in range(self.cols)] for _ in range(self.rows)]
        self.game_over = False
        self.won = False
        self._place_mines()
        self._calculate_neighbors()

    def _place_mines(self):
        placed = 0
        while placed < self.mines_count:
            r, c = random.randint(0, self.rows-1), random.randint(0, self.cols-1)
            if not self.grid[r][c][0]:
                self.grid[r][c][0] = True
                placed += 1

    def _calculate_neighbors(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c][0]: continue
                count = 0
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < self.rows and 0 <= nc < self.cols and self.grid[nr][nc][0]:
                            count += 1
                self.grid[r][c][3] = count

    def reveal(self, r, c):
        if not (0 <= r < self.rows and 0 <= c < self.cols) or self.grid[r][c][1] or self.grid[r][c][2]:
            return
        
        self.grid[r][c][1] = True
        if self.grid[r][c][0]:
            self.game_over = True
            return

        if self.grid[r][c][3] == 0:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    self.reveal(r + dr, c + dc)

    def check_win(self):
        unopened = sum(1 for r in range(self.rows) for c in range(self.cols) if not self.grid[r][c][1])
        if unopened == self.mines_count:
            self.won = True
            self.game_over = True

    def draw(self):
        self.screen.fill(COLORS["bg"])
        
        # Draw cells
        for r in range(self.rows):
            for c in range(self.cols):
                rect = pygame.Rect(c*self.cell_size, r*self.cell_size + self.margin, self.cell_size, self.cell_size)
                is_mine, is_opened, is_flagged, count = self.grid[r][c]
                
                if is_opened:
                    pygame.draw.rect(self.screen, COLORS["opened"], rect)
                    if is_mine:
                        pygame.draw.circle(self.screen, COLORS["mine"], rect.center, self.cell_size//3)
                    elif count > 0:
                        text = self.font.render(str(count), True, NUM_COLORS.get(count, COLORS["text"]))
                        self.screen.blit(text, text.get_rect(center=rect.center))
                else:
                    pygame.draw.rect(self.screen, COLORS["closed"], rect)
                    if is_flagged:
                        pygame.draw.polygon(self.screen, COLORS["flag"], [rect.midtop, rect.midright, rect.center])
                
                pygame.draw.rect(self.screen, COLORS["grid"], rect, 1)

        # UI Text
        status = "YOU WIN!" if self.won else ("GAME OVER" if self.game_over else "Minesweeper")
        msg = self.font.render(status, True, COLORS["text"])
        self.screen.blit(msg, (10, 10))

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                
                if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                    x, y = event.pos
                    if y < self.margin: continue
                    c, r = x // self.cell_size, (y - self.margin) // self.cell_size
                    
                    if event.button == 1: # Left click
                        self.reveal(r, c)
                        self.check_win()
                    elif event.button == 3: # Right click
                        self.grid[r][c][2] = not self.grid[r][c][2]
                
                if event.type == pygame.KEYDOWN and self.game_over:
                    if event.key == pygame.K_r: self.reset_game()

            self.draw()
            pygame.display.flip()

# --- Main Launcher ---
if __name__ == "__main__":
    print("--- Custom Minesweeper ---")
    rows = int(input("Enter rows (e.g. 10): "))
    cols = int(input("Enter columns (e.g. 10): "))
    mines = int(input(f"Enter number of mines (max {rows*cols - 1}): "))
    
    game = Minesweeper(rows, cols, mines)
    game.run()
