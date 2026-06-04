import pygame
import random
import sys
import time

# --- Modern Color Palette ---
COLORS = {
    "bg": (18, 18, 24),
    "card": (30, 30, 40),
    "grid": (45, 45, 60),
    "closed": (60, 60, 80),
    "opened": (25, 25, 35),
    "mine": (255, 65, 54),
    "text": (240, 240, 255),
    "flag": (0, 255, 127),
    "accent": (0, 191, 255),
    "hint": (255, 215, 0),
    "button_hover": (50, 50, 70),
    "confetti": [(0, 255, 255), (255, 0, 255), (0, 255, 127), (255, 255, 0)]
}

NUM_COLORS = {
    1: (0, 191, 255), 2: (0, 255, 127), 3: (255, 65, 54),
    4: (155, 89, 182), 5: (243, 156, 18), 6: (26, 188, 156),
    7: (236, 240, 241), 8: (127, 140, 141)
}

class Particle:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.vx, self.vy = random.uniform(-7, 7), random.uniform(-14, -5)
        self.color = random.choice(COLORS["confetti"])
        self.size = random.randint(3, 8)
        self.gravity = 0.3

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)

class Minesweeper:
    def __init__(self):
        pygame.init()
        self.cell_size = 38
        self.margin = 90
        self.font_main = pygame.font.SysFont("Inter", 26, bold=True)
        self.font_small = pygame.font.SysFont("Inter", 18)
        self.font_timer = pygame.font.SysFont("Consolas", 32, bold=True)
        
        self.state = 'MENU'
        self.screen = pygame.display.set_mode((480, 650))
        pygame.display.set_caption("Minesweeper: Explosive Edition")
        
        self.inputs = {"rows": "10", "cols": "10", "mines": "15"}
        self.active_field = None
        self.high_scores = {"Easy": None, "Medium": None, "Hard": None}
        self.win_streak = 0
        
        # Shake & Flash Variables
        self.shake_amount = 0
        self.flash_timer = 0
        self.particles = []
        
    def setup_game(self, rows, cols, mines, difficulty=None):
        self.rows, self.cols = rows, cols
        self.mines_count = min(mines, (rows * cols) - 10)
        self.current_difficulty = difficulty
        self.flags_placed = 0
        self.width = max(450, cols * self.cell_size + 20)
        self.height = rows * self.cell_size + self.margin
        self.screen = pygame.display.set_mode((self.width, self.height))
        
        self.grid = [[[False, False, False, 0] for _ in range(self.cols)] for _ in range(self.rows)]
        self.game_over = False
        self.won = False
        self.first_click = True
        self.elapsed_time = 0
        self.time_penalty = 0
        self.start_time = None
        self.particles = []
        self.shake_amount = 0
        self.flash_timer = 0
        self.state = 'GAME'

    def _get_neighbors(self, r, c):
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0: continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    yield nr, nc

    def _place_mines(self, safe_r, safe_c):
        placed = 0
        safe_zone = [(safe_r + dr, safe_c + dc) for dr in [-1,0,1] for dc in [-1,0,1]]
        while placed < self.mines_count:
            r, c = random.randint(0, self.rows-1), random.randint(0, self.cols-1)
            if not self.grid[r][c][0] and (r, c) not in safe_zone:
                self.grid[r][c][0] = True
                placed += 1
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.grid[r][c][0]:
                    self.grid[r][c][3] = sum(1 for nr, nc in self._get_neighbors(r, c) if self.grid[nr][nc][0])

    def trigger_explosion(self):
        self.shake_amount = 15
        self.flash_timer = 10  # Frames of red flash
        self.win_streak = 0

    def reveal(self, r, c):
        if self.first_click:
            self._place_mines(r, c)
            self.start_time = time.time()
            self.first_click = False
            
        if not (0 <= r < self.rows and 0 <= c < self.cols) or self.grid[r][c][1] or self.grid[r][c][2]:
            return
        
        self.grid[r][c][1] = True
        if self.grid[r][c][0]:
            self.game_over = True
            self.trigger_explosion()
            for row in range(self.rows):
                for col in range(self.cols):
                    if self.grid[row][col][0]: self.grid[row][col][1] = True
            return
            
        if self.grid[r][c][3] == 0:
            for nr, nc in self._get_neighbors(r, c):
                self.reveal(nr, nc)

    def chord(self, r, c):
        if not self.grid[r][c][1]: return
        flags = sum(1 for nr, nc in self._get_neighbors(r, c) if self.grid[nr][nc][2])
        if flags == self.grid[r][c][3]:
            for nr, nc in self._get_neighbors(r, c):
                if not self.grid[nr][nc][2] and not self.grid[nr][nc][1]:
                    self.reveal(nr, nc)

    def give_hint(self):
        if self.game_over or self.first_click: return
        unflagged_mines = [(r, c) for r in range(self.rows) for c in range(self.cols) if self.grid[r][c][0] and not self.grid[r][c][2]]
        unopened_safe = [(r, c) for r in range(self.rows) for c in range(self.cols) if not self.grid[r][c][0] and not self.grid[r][c][1] and not self.grid[r][c][2]]

        if unflagged_mines and random.random() > 0.5:
            r, c = random.choice(unflagged_mines)
            self.grid[r][c][2] = True
            self.flags_placed += 1
        elif unopened_safe:
            r, c = random.choice(unopened_safe)
            self.reveal(r, c)
        
        self.time_penalty += 10
        self.check_win()

    def check_win(self):
        unopened = sum(1 for r in range(self.rows) for c in range(self.cols) if not self.grid[r][c][1])
        if unopened == self.mines_count and not self.game_over:
            self.won = True
            self.game_over = True
            self.win_streak += 1
            for _ in range(250): self.particles.append(Particle(self.width//2, self.height//2))
            final_time = int(self.elapsed_time + self.time_penalty)
            if self.current_difficulty:
                best = self.high_scores[self.current_difficulty]
                if best is None or final_time < best:
                    self.high_scores[self.current_difficulty] = final_time

    def draw_menu(self):
        self.screen.fill(COLORS["bg"])
        title = self.font_main.render("MINESWEEPER MODERN", True, COLORS["accent"])
        self.screen.blit(title, (self.screen.get_width()//2 - title.get_width()//2, 50))
        streak_txt = self.font_small.render(f"WIN STREAK: {self.win_streak}", True, COLORS["flag"])
        self.screen.blit(streak_txt, (self.screen.get_width()//2 - streak_txt.get_width()//2, 90))
        
        mouse_pos = pygame.mouse.get_pos()
        presets = [("Easy", (9, 9, 10)), ("Medium", (16, 16, 40)), ("Hard", (16, 30, 99))]
        for i, (name, config) in enumerate(presets):
            rect = pygame.Rect(self.screen.get_width()//2 - 160, 150 + i*65, 320, 50)
            color = COLORS["button_hover"] if rect.collidepoint(mouse_pos) else COLORS["card"]
            pygame.draw.rect(self.screen, color, rect, border_radius=12)
            pygame.draw.rect(self.screen, COLORS["grid"], rect, 2, border_radius=12)
            name_t = self.font_main.render(name, True, COLORS["text"])
            self.screen.blit(name_t, (rect.x + 20, rect.y + 10))
            best = self.high_scores[name]
            score_t = self.font_small.render(f"Best: {best if best else '--'}s", True, COLORS["accent"])
            self.screen.blit(score_t, (rect.right - score_t.get_width() - 20, rect.y + 15))

        y_off = 360
        self.input_rects = {}
        for i, key in enumerate(["rows", "cols", "mines"]):
            rect = pygame.Rect(self.screen.get_width()//2 - 160 + i*110, y_off + 30, 100, 45)
            pygame.draw.rect(self.screen, COLORS["card"], rect, border_radius=10)
            border = COLORS["accent"] if self.active_field == key else COLORS["grid"]
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=10)
            val = self.font_small.render(self.inputs[key], True, COLORS["text"])
            self.screen.blit(val, (rect.centerx - val.get_width()//2, rect.centery - val.get_height()//2))
            self.input_rects[key] = rect
            lbl = self.font_small.render(key.upper(), True, COLORS["grid"])
            self.screen.blit(lbl, (rect.x, y_off + 5))

        start_rect = pygame.Rect(self.screen.get_width()//2 - 160, y_off + 100, 320, 55)
        scol = (0, 150, 255) if start_rect.collidepoint(mouse_pos) else COLORS["accent"]
        pygame.draw.rect(self.screen, scol, start_rect, border_radius=12)
        stxt = self.font_main.render("START MISSION", True, COLORS["bg"])
        self.screen.blit(stxt, (start_rect.centerx - stxt.get_width()//2, start_rect.centery - stxt.get_height()//2))
        self.custom_start_rect = start_rect

    def draw_game(self):
        # Handle Shake Offset
        offset_x = random.randint(-self.shake_amount, self.shake_amount) if self.shake_amount > 0 else 0
        offset_y = random.randint(-self.shake_amount, self.shake_amount) if self.shake_amount > 0 else 0
        if self.shake_amount > 0: self.shake_amount -= 1
        
        self.screen.fill(COLORS["bg"])
        if not self.game_over and self.start_time:
            self.elapsed_time = time.time() - self.start_time
            
        # Draw Grid with offset
        for r in range(self.rows):
            for c in range(self.cols):
                rect = pygame.Rect(c*self.cell_size + 10 + offset_x, r*self.cell_size + self.margin + offset_y, self.cell_size-4, self.cell_size-4)
                is_mine, is_opened, is_flagged, count = self.grid[r][c]
                
                if is_opened:
                    pygame.draw.rect(self.screen, COLORS["opened"], rect, border_radius=4)
                    if is_mine:
                        pygame.draw.circle(self.screen, (255, 100, 100), rect.center, self.cell_size//4)
                    elif count > 0:
                        txt = self.font_main.render(str(count), True, NUM_COLORS.get(count, COLORS["text"]))
                        self.screen.blit(txt, txt.get_rect(center=rect.center))
                else:
                    pygame.draw.rect(self.screen, COLORS["closed"], rect, border_radius=6)
                    if is_flagged:
                        pygame.draw.circle(self.screen, COLORS["flag"], rect.center, self.cell_size//5)
                pygame.draw.rect(self.screen, COLORS["grid"], rect, 1, border_radius=6)

        # Draw UI (Static, no shake)
        display_time = int(self.elapsed_time + self.time_penalty)
        timer_txt = self.font_timer.render(f"{display_time:03}", True, COLORS["accent"])
        self.screen.blit(timer_txt, (20, 25))
        flag_txt = self.font_main.render(f"🚩 {self.mines_count - self.flags_placed}", True, COLORS["text"])
        self.screen.blit(flag_txt, (100, 30))

        self.back_rect = pygame.Rect(self.width - 90, 25, 75, 40)
        self.hint_rect = pygame.Rect(self.width - 180, 25, 80, 40)
        pygame.draw.rect(self.screen, COLORS["card"], self.back_rect, border_radius=8)
        self.screen.blit(self.font_small.render("MENU", True, COLORS["text"]), (self.back_rect.centerx - 20, self.back_rect.centery - 10))
        pygame.draw.rect(self.screen, COLORS["card"], self.hint_rect, border_radius=8)
        self.screen.blit(self.font_small.render("HINT", True, COLORS["hint"]), (self.hint_rect.centerx - 18, self.hint_rect.centery - 10))

        if self.game_over:
            res_txt = "MISSION ACCOMPLISHED" if self.won else "CORE BREACHED"
            msg = self.font_main.render(res_txt, True, COLORS["flag"] if self.won else COLORS["mine"])
            self.screen.blit(msg, (self.width//2 - msg.get_width()//2, 5))

        # Red Flash Overlay
        if self.flash_timer > 0:
            flash_surf = pygame.Surface((self.width, self.height))
            flash_surf.fill((255, 0, 0))
            flash_surf.set_alpha(150)
            self.screen.blit(flash_surf, (0,0))
            self.flash_timer -= 1

        for p in self.particles[:]:
            p.update(); p.draw(self.screen)
            if p.y > self.height: self.particles.remove(p)

    def run(self):
        clock = pygame.time.Clock()
        while True:
            mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if self.state == 'MENU':
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        for i, name in enumerate(["Easy", "Medium", "Hard"]):
                            if pygame.Rect(self.screen.get_width()//2 - 160, 150 + i*65, 320, 50).collidepoint(mouse_pos):
                                self.setup_game(*[(9,9,10), (16,16,40), (16,30,99)][i], difficulty=name)
                        self.active_field = next((k for k, r in self.input_rects.items() if r.collidepoint(mouse_pos)), None)
                        if self.custom_start_rect.collidepoint(mouse_pos):
                            try:
                                r, c, m = int(self.inputs["rows"]), int(self.inputs["cols"]), int(self.inputs["mines"])
                                self.setup_game(max(5, min(r, 22)), max(5, min(c, 40)), m)
                            except: pass
                    if event.type == pygame.KEYDOWN and self.active_field:
                        if event.key == pygame.K_BACKSPACE: self.inputs[self.active_field] = self.inputs[self.active_field][:-1]
                        elif event.unicode.isdigit() and len(self.inputs[self.active_field]) < 3: self.inputs[self.active_field] += event.unicode
                elif self.state == 'GAME':
                    if event.type == pygame.KEYDOWN and self.game_over and event.key == pygame.K_r:
                        self.setup_game(self.rows, self.cols, self.mines_count, self.current_difficulty)
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if self.back_rect.collidepoint(mouse_pos):
                            self.state = 'MENU'; self.screen = pygame.display.set_mode((480, 650)); continue
                        if self.hint_rect.collidepoint(mouse_pos):
                            self.give_hint(); continue
                        if not self.game_over:
                            x, y = event.pos
                            if y < self.margin: continue
                            c, r = (x-10) // self.cell_size, (y - self.margin) // self.cell_size
                            if 0 <= r < self.rows and 0 <= c < self.cols:
                                if event.button == 1:
                                    if self.grid[r][c][1]: self.chord(r, c)
                                    else: self.reveal(r, c)
                                    self.check_win()
                                elif event.button == 3 and not self.grid[r][c][1]:
                                    self.grid[r][c][2] = not self.grid[r][c][2]
                                    self.flags_placed += 1 if self.grid[r][c][2] else -1

            if self.state == 'MENU': self.draw_menu()
            else: self.draw_game()
            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    Minesweeper().run()

    
