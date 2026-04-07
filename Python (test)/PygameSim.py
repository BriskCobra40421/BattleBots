import pygame
import math
import time
import threading

pygame.init()

WIDTH, HEIGHT = 900, 550
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Robot Simulator")

font = pygame.font.SysFont("Arial", 20)
clock = pygame.time.Clock()


# -----------------------
# MOTOR (UPDATED)
# -----------------------
class Motor:
    def __init__(self, name, direction=1):
        self.name = name
        self.direction = direction

        self.speed = 0
        self.targetSpeed = 0

        self.stopGrad = False
        self.speedWeight = 1

        # NEW
        self.maxAccel = 5
        self.tractionLimit = 15

    def spin(self, percent):
        self.targetSpeed = percent * self.speedWeight

    def update(self):
        diff = self.targetSpeed - self.speed

        # Traction control
        if abs(diff) > self.tractionLimit:
            diff = self.tractionLimit if diff > 0 else -self.tractionLimit

        # Acceleration ramping
        if diff > 0:
            self.speed += min(self.maxAccel, diff)
        elif diff < 0:
            self.speed += max(-self.maxAccel, diff)

        self.speed = max(-100, min(100, self.speed))

    def gradualSpeed(self, target, step_delay=0.05):
        def run():
            self.stopGrad = False
            step = 1 if target > self.speed else -1

            for i in range(
                int(self.speed),
                int(target * self.direction + self.direction),
                int(step * self.direction),
            ):
                if self.stopGrad:
                    return
                self.targetSpeed = i
                time.sleep(step_delay)

        threading.Thread(target=run, daemon=True).start()

    def stop(self):
        self.speed = 0
        self.targetSpeed = 0

    def flipDir(self):
        self.direction *= -1
        self.targetSpeed *= -1


# -----------------------
# DRIVETRAIN (UPDATED)
# -----------------------
class DriveTrain:
    def __init__(self, leftMotor, rightMotor):
        self.leftMotor = leftMotor
        self.rightMotor = rightMotor

    def normalizeDrive(self, forward, turn):
        left = forward + turn
        right = forward - turn

        max_val = max(abs(left), abs(right), 100)

        left = (left / max_val) * 100
        right = (right / max_val) * 100

        return left, right

    def drive(self, forward, turn):
        leftSpeed, rightSpeed = self.normalizeDrive(forward, turn)

        self.leftMotor.spin(leftSpeed)
        self.rightMotor.spin(rightSpeed)

    def setSpeedWeight(self, speedTarget):
        self.leftMotor.speedWeight = max(0, min(1, speedTarget))
        self.rightMotor.speedWeight = max(0, min(1, speedTarget))

    def update(self):
        self.leftMotor.update()
        self.rightMotor.update()


# -----------------------
# JOYSTICK (UNCHANGED)
# -----------------------
class Joystick:
    def __init__(self, x, y, radius=60):
        self.x = x
        self.y = y
        self.radius = radius
        self.knob_x = x
        self.knob_y = y
        self.dragging = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if math.hypot(event.pos[0]-self.knob_x, event.pos[1]-self.knob_y) < 15:
                self.dragging = True

        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
            self.knob_x, self.knob_y = self.x, self.y

        elif event.type == pygame.MOUSEMOTION and self.dragging:
            dx = event.pos[0] - self.x
            dy = event.pos[1] - self.y

            dist = math.hypot(dx, dy)
            if dist > self.radius:
                dx = dx / dist * self.radius
                dy = dy / dist * self.radius

            self.knob_x = self.x + dx
            self.knob_y = self.y + dy

    def get(self):
        dx = (self.knob_x - self.x) / self.radius
        dy = (self.knob_y - self.y) / self.radius
        return dx * 100, -dy * 100

    def draw(self):
        pygame.draw.circle(screen, (100, 100, 100), (self.x, self.y), self.radius, 2)
        pygame.draw.circle(screen, (0, 255, 0), (int(self.knob_x), int(self.knob_y)), 12)


# -----------------------
# BUTTON (UNCHANGED)
# -----------------------
class Button:
    def __init__(self, x, y, label):
        self.x = x
        self.y = y
        self.radius = 25
        self.label = label
        self.pressed = False
        self.wasPressed = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if math.hypot(event.pos[0]-self.x, event.pos[1]-self.y) < self.radius:
                self.pressed = True

        if event.type == pygame.MOUSEBUTTONUP:
            self.pressed = False

    def clicked(self):
        if self.pressed and not self.wasPressed:
            self.wasPressed = True
            return True
        if not self.pressed:
            self.wasPressed = False
        return False

    def draw(self):
        color = (0, 200, 0) if self.pressed else (100, 100, 100)
        pygame.draw.circle(screen, color, (self.x, self.y), self.radius)

        text = font.render(self.label, True, (255, 255, 255))
        screen.blit(text, (self.x - 10, self.y - 10))


# -----------------------
# CONTROLLER
# -----------------------
class Controller:
    def __init__(self, drivetrain, weapon, joystick, buttons):
        self.drivetrain = drivetrain
        self.weapon = weapon
        self.joystick = joystick
        self.buttons = buttons

        self.axis_vals = [0, 0]

    def update(self):
        turn, forward = self.joystick.get()
        self.axis_vals[0] = forward
        self.axis_vals[1] = turn

    def readAxis(self, axis):
        return self.axis_vals[axis]

    def readButton(self, name):
        return self.buttons[name].clicked()


# -----------------------
# DRAW
# -----------------------
def draw_bar(x, y, value, label):
    pygame.draw.rect(screen, (50, 50, 50), (x, y, 200, 20))
    width = int((value / 100) * 100)
    color = (0, 200, 0) if value >= 0 else (200, 0, 0)
    pygame.draw.rect(screen, color, (x + 100, y, width, 20))

    text = font.render(f"{label}: {int(value)}%", True, (255, 255, 255))
    screen.blit(text, (x, y - 20))


# -----------------------
# SETUP
# -----------------------
leftDrive = Motor("Left")
rightDrive = Motor("Right")
weapon = Motor("Weapon")

driveTrain = DriveTrain(leftDrive, rightDrive)

joystick = Joystick(550, 250)

buttons = {
    "A": Button(750, 120, "A"),
    "B": Button(810, 180, "B"),
    "C": Button(750, 240, "C"),
    "UP": Button(850, 120, "↑"),
    "DOWN": Button(850, 200, "↓"),
}

controller = Controller(driveTrain, weapon, joystick, buttons)


# -----------------------
# MAIN LOOP
# -----------------------
running = True
while running:
    screen.fill((30, 30, 30))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        joystick.handle_event(event)
        for b in buttons.values():
            b.handle_event(event)

    controller.update()

    forward = controller.readAxis(0)
    turn = controller.readAxis(1)

    # UPDATED DRIVE
    driveTrain.drive(forward, turn)

    if controller.readButton("A"):
        weapon.stopGrad = False
        weapon.spin(100)

    if controller.readButton("B"):
        weapon.flipDir()

    if controller.readButton("C"):
        weapon.stopGrad = True
        weapon.stop()

    if controller.readButton("UP"):
        driveTrain.setSpeedWeight(leftDrive.speedWeight + 0.1)

    if controller.readButton("DOWN"):
        driveTrain.setSpeedWeight(leftDrive.speedWeight - 0.1)

    # IMPORTANT UPDATE
    driveTrain.update()
    weapon.update()

    # UI
    draw_bar(50, 50, leftDrive.speed, "Left Motor")
    draw_bar(50, 100, rightDrive.speed, "Right Motor")
    draw_bar(50, 150, weapon.speed, "Weapon")

    weight_text = font.render(f"Speed Weight: {round(leftDrive.speedWeight,2)}", True, (255,255,255))
    screen.blit(weight_text, (50, 200))

    joystick.draw()
    for b in buttons.values():
        b.draw()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()