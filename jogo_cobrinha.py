"""
Jogo da Cobrinha (Snake) em Python usando Pygame
Arquivo: jogo_cobrinha.py

Requisitos:
    pip install pygame

Funcionalidades:
- Tela inicial (pressione Enter para começar)
- Pausar com 'P'
- Controles com setas ou WASD
- Placar na tela, melhor pontuação salva em 'highscore.txt'
- Velocidade aumenta conforme a cobra cresce
- Game Over com opção de reiniciar (R) ou sair (ESC)
- Teletransporte ao passar das paredes (wrap around)
- Variáveis configuráveis de cores (cobra e fundo com 2 tons cada)

Como rodar:
    python jogo_cobrinha.py

Desenvolvido para ser fácil de personalizar e subir no GitHub.
"""

import pygame
import sys
import random
import os

# -------- CONFIGURAÇÕES --------
CELL_SIZE = 20
GRID_WIDTH = 30  # número de células horizontais
GRID_HEIGHT = 20  # número de células verticais
WIDTH = CELL_SIZE * GRID_WIDTH
HEIGHT = CELL_SIZE * GRID_HEIGHT + 40  # espaço extra para HUD
FPS_BASE = 8
FPS_INCREMENT_EVERY = 3  # a cada quantos food a velocidade aumenta
FPS_INCREMENT = 1

# -------- CORES --------
# Variáveis para facilitar personalização
# Cobra: duas cores alternadas + cor da cabeça
SNAKE_COLOR1 = (200, 30, 30)   # vermelho
SNAKE_COLOR2 = (150, 0, 0)     # vermelho escuro
SNAKE_HEAD_COLOR = (255, 60, 60)  # cabeça em vermelho mais claro

# Fundo (grid): duas cores alternadas
BG_COLOR1 = (80, 80, 80)   # cinza
BG_COLOR2 = (0, 0, 0)      # preto

# Outras cores fixas
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 30, 30)
GRAY = (30, 30, 30)

HS_FILE = 'highscore.txt'

# -------- UTILITÁRIOS --------
def load_highscore():
    try:
        if not os.path.exists(HS_FILE):
            with open(HS_FILE, 'w') as f:
                f.write('0')
            return 0
        with open(HS_FILE, 'r') as f:
            return int(f.read().strip() or 0)
    except Exception:
        return 0


def save_highscore(score):
    try:
        with open(HS_FILE, 'w') as f:
            f.write(str(score))
    except Exception:
        pass


# -------- JOGO --------
class SnakeGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption('Cobrinha - Python / Pygame')
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('consolas', 20)
        self.bigfont = pygame.font.SysFont('consolas', 36)

        self.highscore = load_highscore()
        self.reset()

    def reset(self):
        self.direction = (1, 0)  # começa indo para direita
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2),
                      (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2),
                      (GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2)]
        self.spawn_food()
        self.score = 0
        self.paused = False
        self.game_over = False
        self.show_start = True
        self.fps = FPS_BASE

    def spawn_food(self):
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in self.snake:
                self.food = pos
                return

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if self.show_start:
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self.show_start = False
                    continue

                if event.key == pygame.K_p:
                    self.paused = not self.paused
                    continue

                if event.key == pygame.K_r and self.game_over:
                    self.reset()
                    continue

                # controles (setas e WASD)
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.change_direction((0, -1))
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.change_direction((0, 1))
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    self.change_direction((-1, 0))
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.change_direction((1, 0))

    def change_direction(self, new_dir):
        # evita ir na direção oposta direta
        if (new_dir[0] * -1, new_dir[1] * -1) == self.direction and len(self.snake) > 1:
            return
        self.direction = new_dir

    def update(self):
        if self.paused or self.game_over or self.show_start:
            return

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # -------- TELETRANSPORTE (wrap around) --------
        new_head = (new_head[0] % GRID_WIDTH, new_head[1] % GRID_HEIGHT)

        # colisão com o próprio corpo
        if new_head in self.snake:
            self.game_over = True
            return

        # move a cobra
        self.snake.insert(0, new_head)

        # comeu a comida?
        if new_head == self.food:
            self.score += 1
            # aumenta velocidade a cada FPS_INCREMENT_EVERY comidas
            if self.score % FPS_INCREMENT_EVERY == 0:
                self.fps += FPS_INCREMENT
            self.spawn_food()
        else:
            self.snake.pop()  # remove a cauda

        # atualiza highscore
        if self.score > self.highscore:
            self.highscore = self.score
            save_highscore(self.highscore)

    def draw_grid(self):
        for x in range(GRID_WIDTH):
            for y in range(GRID_HEIGHT):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE + 40, CELL_SIZE, CELL_SIZE)
                if (x + y) % 2 == 0:
                    pygame.draw.rect(self.screen, BG_COLOR1, rect)
                else:
                    pygame.draw.rect(self.screen, BG_COLOR2, rect)

    def draw(self):
        # fundo
        self.screen.fill(BLACK)

        # HUD superior
        hud_rect = pygame.Rect(0, 0, WIDTH, 40)
        pygame.draw.rect(self.screen, GRAY, hud_rect)
        score_surf = self.font.render(f'Score: {self.score}', True, WHITE)
        hs_surf = self.font.render(f'Best: {self.highscore}', True, WHITE)
        instr_surf = self.font.render('Enter: Start  P: Pause  R: Restart  Esc: Quit', True, WHITE)
        self.screen.blit(score_surf, (8, 8))
        self.screen.blit(hs_surf, (150, 8))
        self.screen.blit(instr_surf, (WIDTH - instr_surf.get_width() - 10, 8))

        # grid (área do jogo)
        self.draw_grid()

        # comida
        fx, fy = self.food
        food_rect = pygame.Rect(fx * CELL_SIZE, fy * CELL_SIZE + 40, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, RED, food_rect)

        # cobra
        for i, (sx, sy) in enumerate(self.snake):
            r = pygame.Rect(sx * CELL_SIZE, sy * CELL_SIZE + 40, CELL_SIZE, CELL_SIZE)
            if i == 0:
                pygame.draw.rect(self.screen, SNAKE_HEAD_COLOR, r)
                # olhinhos simples
                eye_x = r.x + (CELL_SIZE // 4 if self.direction[0] >= 0 else CELL_SIZE // 8)
                eye_y1 = r.y + CELL_SIZE // 4
                eye_y2 = r.y + (CELL_SIZE * 3 // 4)
                pygame.draw.circle(self.screen, BLACK, (eye_x + 4, eye_y1), 2)
                pygame.draw.circle(self.screen, BLACK, (eye_x + 4, eye_y2), 2)
            else:
                pygame.draw.rect(self.screen, SNAKE_COLOR1 if i % 2 == 0 else SNAKE_COLOR2, r)

        # telas especiais
        if self.show_start:
            self.draw_center_message('Jogo da Cobrinha', 'Pressione ENTER para começar')
        if self.paused:
            self.draw_center_message('PAUSADO', 'Pressione P para continuar')
        if self.game_over:
            self.draw_center_message('GAME OVER', 'R: Reiniciar    Esc: Sair')

        pygame.display.flip()

    def draw_center_message(self, title, subtitle=''):
        # retângulo semitransparente
        s = pygame.Surface((WIDTH - 80, HEIGHT - 160), pygame.SRCALPHA)
        s.fill((10, 10, 10, 220))
        self.screen.blit(s, (40, 80))
        title_surf = self.bigfont.render(title, True, WHITE)
        sub_surf = self.font.render(subtitle, True, WHITE)
        self.screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 120))
        self.screen.blit(sub_surf, (WIDTH // 2 - sub_surf.get_width() // 2, 120 + title_surf.get_height() + 8))

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            # controla FPS com base na velocidade atual
            self.clock.tick(self.fps)


if __name__ == '__main__':
    game = SnakeGame()
    game.run()
