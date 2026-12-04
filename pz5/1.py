import pygame
import sys

print("pygame version:", pygame.version.ver)
pygame.init()
print("init OK")

try:
    info = pygame.display.Info()
    print("display info:", info)
except Exception as e:
    print("display.Info() failed:", e)

screen = pygame.display.set_mode((400, 300))
print("set_mode OK")

pygame.display.set_caption("test")
clock = pygame.time.Clock()

running = True
frames = 0
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False
    screen.fill((30, 30, 40))
    pygame.display.flip()
    clock.tick(60)
    frames += 1
    if frames > 300:      # авто-выход через ~5 секунд
        running = False

pygame.quit()
print("done, frames =", frames)