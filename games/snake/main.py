import random
import sys

import pygame

CELL = 20
COLS, ROWS = 24, 24
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
FPS = 10


def random_food(snake):
    while True:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in snake:
            return pos


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("贪吃蛇 Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 48)

    snake = [(COLS // 2, ROWS // 2)]
    direction = (1, 0)
    food = random_food(snake)
    game_over = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                    direction = (0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                    direction = (0, 1)
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                    direction = (-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                    direction = (1, 0)

        if not game_over:
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
            if (
                head[0] < 0 or head[0] >= COLS
                or head[1] < 0 or head[1] >= ROWS
                or head in snake
            ):
                game_over = True
            else:
                snake.insert(0, head)
                if head == food:
                    food = random_food(snake)
                else:
                    snake.pop()

        screen.fill((15, 15, 20))
        fx, fy = food
        pygame.draw.rect(screen, (220, 60, 60), (fx * CELL, fy * CELL, CELL, CELL))
        for x, y in snake:
            pygame.draw.rect(screen, (80, 220, 120), (x * CELL, y * CELL, CELL - 1, CELL - 1))

        if game_over:
            text = font.render("Game Over", True, (255, 255, 255))
            screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
