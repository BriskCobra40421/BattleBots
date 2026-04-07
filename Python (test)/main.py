import time

class Motor:
    def __init__(self, name, direction = 1):
        self.name = name
        self.direction = direction
        self.speed = 0
        self.targetSpeed = 0
        self.stopGrad = False
        self.speedWeight = 1

        # --- NEW ---
        self.maxAccel = 5
        self.tractionLimit = 15

    def spin(self, percent):
        self.targetSpeed = percent

    def update(self):
        # --- Traction Control ---
        diff = self.targetSpeed - self.speed
        if abs(diff) > self.tractionLimit:
            diff = self.tractionLimit if diff > 0 else -self.tractionLimit

        # --- Acceleration Ramping ---
        if diff > 0:
            self.speed += min(self.maxAccel, diff)
        elif diff < 0:
            self.speed += max(-self.maxAccel, diff)

        # Clamp
        self.speed = max(-100, min(100, self.speed))

        print(f"{self.name} spinning at {self.speed:.1f}%")

    def gradualSpeed(self, target, step_delay=0.05):
        step = 1 if target > self.speed else -1
        for i in range(int(self.speed), int(target*self.direction) + step, step):
            if self.stopGrad:
                return
            self.speed = i
            print(f"{self.name} spinning at {self.speed}%")
            time.sleep(step_delay)

    def stop(self):
        self.speed = 0
        self.targetSpeed = 0
        print(f"{self.name} stopped")
    
    def flipDir(self):
        self.direction *= -1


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

    def turnRight(self, speed):
        self.leftMotor.spin(speed)
        self.rightMotor.spin(-speed)

    def turnLeft(self, speed):
        self.leftMotor.spin(-speed)
        self.rightMotor.spin(speed)
    
    def setSpeedWeight(self, speedTarget):
        self.leftMotor.speedWeight = speedTarget
        self.rightMotor.speedWeight = speedTarget

    def update(self):
        self.leftMotor.update()
        self.rightMotor.update()


class Controller:
    def __init__(self, drivetrain, weapon):
        self.drivetrain = drivetrain
        self.weapon = weapon

        self.forwardAxis = 0
        self.turnAxis = 1
        self.buttonA = 0
        self.buttonB = 1
        self.buttonC = 2
        self.buttonUp = 3
        self.buttonDown = 4

    def readAxis(self, axis):
        return 0

    def readButton(self, button):
        return False


# --- Motors ---
leftDrive = Motor("Left Drive")
rightDrive = Motor("Right Drive")
weapon = Motor("Weapon")

driveTrain = DriveTrain(leftDrive, rightDrive)
controller = Controller(driveTrain, weapon)

try:
    while True:
        # --- Controller Input ---
        forward = controller.readAxis(controller.forwardAxis)
        turn = controller.readAxis(controller.turnAxis)

        # --- DRIVE (now normalized internally) ---
        driveTrain.drive(forward, turn)

        # --- Weapon Controls ---
        if controller.readButton(controller.buttonA):
            weapon.stopGrad = False
            weapon.spin(100)

        if controller.readButton(controller.buttonB):
            weapon.flipDir()

        if controller.readButton(controller.buttonC):
            weapon.stopGrad = True
            weapon.stop()

        # --- Speed Weight ---
        if controller.readButton(controller.buttonUp):
            if leftDrive.speedWeight < 1:
                driveTrain.setSpeedWeight(leftDrive.speedWeight + 0.1)

        if controller.readButton(controller.buttonDown):
            if leftDrive.speedWeight > 0:
                driveTrain.setSpeedWeight(leftDrive.speedWeight - 0.1)

        # --- UPDATE MOTORS (IMPORTANT) ---
        driveTrain.update()
        weapon.update()

        time.sleep(0.05)

except KeyboardInterrupt:
    leftDrive.stop()
    rightDrive.stop()
    weapon.stop()