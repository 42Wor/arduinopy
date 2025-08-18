import pygame
import serial
import math
import time
import random

# Initialize Pygame and set up the display
pygame.init()
WIDTH, HEIGHT = 800, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Motor Control Dashboard")
clock = pygame.time.Clock()

# Serial connection (change COM port)
arduino = serial.Serial('COM4', 9600, timeout=1)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 100, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)

# Motor parameters
motor_speed = 0
motor_running = False
duration = 5  # Default duration in seconds
start_time = 0

# Animation parameters
gear_angle = 0
speed_lines = []
for i in range(20):
    speed_lines.append([0, 0, 0, 0])


class Button:
    def __init__(self, x, y, w, h, text, color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover = False

    def draw(self):
        color = (min(self.color[0] + 30, 255),
                 min(self.color[1] + 30, 255),
                 min(self.color[2] + 30, 255)) if self.hover else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)

        font = pygame.font.SysFont('Arial', 20)
        text = font.render(self.text, True, WHITE)
        text_rect = text.get_rect(center=self.rect.center)
        screen.blit(text, text_rect)

    def check_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)
        return self.hover


# Create buttons
run_button = Button(WIDTH // 2 - 100, 350, 200, 50, "RUN MOTOR", GREEN)
speed_buttons = [
    Button(50, 150, 120, 40, "LOW (64)", BLUE),
    Button(200, 150, 120, 40, "MED (128)", BLUE),
    Button(350, 150, 120, 40, "HIGH (192)", BLUE),
    Button(500, 150, 120, 40, "MAX (255)", BLUE)
]
duration_buttons = [
    Button(50, 250, 80, 40, "3 sec", BLUE),
    Button(150, 250, 80, 40, "5 sec", BLUE),
    Button(250, 250, 80, 40, "10 sec", BLUE),
    Button(350, 250, 80, 40, "15 sec", BLUE)
]


def draw_gear(x, y, size, angle, teeth=12):
    pygame.draw.circle(screen, WHITE, (x, y), size, 3)

    for i in range(teeth):
        angle_rad = math.radians(angle + i * (360 / teeth))
        inner_x = x + (size - 5) * math.cos(angle_rad)
        inner_y = y + (size - 5) * math.sin(angle_rad)
        outer_x = x + (size + 15) * math.cos(angle_rad)
        outer_y = y + (size + 15) * math.sin(angle_rad)
        pygame.draw.line(screen, WHITE, (inner_x, inner_y), (outer_x, outer_y), 5)


def update_speed_lines():
    global speed_lines

    if motor_running:
        speed_factor = motor_speed / 255
        for line in speed_lines:
            if line[3] < -20:  # Reset line if off screen
                line[0] = WIDTH // 2 + 200
                line[1] = 150 + (random.random() * 100 - 50)
                line[2] = line[0] + random.random() * 50 * speed_factor
                line[3] = line[1] + random.random() * 40 - 20
            else:
                line[0] -= 10 * speed_factor
                line[2] -= 10 * speed_factor


def send_motor_command(speed, duration_sec):
    global motor_speed, motor_running, start_time
    motor_speed = speed
    motor_running = True
    start_time = time.time()
    arduino.write(f"{speed},{duration_sec * 1000}\n".encode())


# Main game loop
running = True
while running:
    screen.fill(BLACK)
    mouse_pos = pygame.mouse.get_pos()

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if run_button.check_hover(mouse_pos) and not motor_running:
                send_motor_command(motor_speed, duration)

            for i, btn in enumerate(speed_buttons):
                if btn.check_hover(mouse_pos):
                    motor_speed = [64, 128, 192, 255][i]

            for i, btn in enumerate(duration_buttons):
                if btn.check_hover(mouse_pos):
                    duration = [3, 5, 10, 15][i]

    # Update motor status
    if motor_running and time.time() - start_time > duration:
        motor_running = False

    # Update animations
    gear_angle += motor_speed / 50 if motor_running else 0
    update_speed_lines()

    # Draw title
    title_font = pygame.font.SysFont('Arial', 40)
    title = title_font.render("ARDUINO MOTOR CONTROL", True, WHITE)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 30))

    # Draw gear animation
    draw_gear(WIDTH // 2, 150, 60, gear_angle)

    # Draw speed lines
    for line in speed_lines:
        pygame.draw.line(screen, (100, 100, 255), (line[0], line[1]), (line[2], line[3]), 2)

    # Draw buttons
    run_button.check_hover(mouse_pos)
    run_button.draw()

    for btn in speed_buttons:
        btn.check_hover(mouse_pos)
        btn.draw()

    for btn in duration_buttons:
        btn.check_hover(mouse_pos)
        btn.draw()

    # Draw status
    status_font = pygame.font.SysFont('Arial', 24)
    status_text = f"SPEED: {motor_speed}/255 | DURATION: {duration}s | STATUS: {'RUNNING' if motor_running else 'READY'}"
    status_color = GREEN if motor_running else WHITE
    status = status_font.render(status_text, True, status_color)
    screen.blit(status, (WIDTH // 2 - status.get_width() // 2, 420))

    # Countdown timer
    if motor_running:
        remaining = max(0, duration - (time.time() - start_time))
        timer_font = pygame.font.SysFont('Arial', 30)
        timer = timer_font.render(f"Time left: {remaining:.1f}s", True, RED)
        screen.blit(timer, (WIDTH // 2 - timer.get_width() // 2, 450))

    pygame.display.flip()
    clock.tick(60)

# Cleanup
arduino.write(b"0,0\n")  # Stop motor
arduino.close()
pygame.quit()