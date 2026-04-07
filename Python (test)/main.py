import time

class Motor:
    def __init__(self, name):
        self.name = name
        self.speed = 0  # -100 to 100

    def spin(self, percent):
        self.speed = percent
        print(f"{self.name} spinning at {self.speed}%")

    def gradualSpeed(self, target, step_delay=0.05):
        step = 1 if target > self.speed else -1
        for i in range(self.speed, target + step, step):
            self.speed = i
            print(f"{self.name} spinning at {self.speed}%")
            time.sleep(step_delay)

    def stop(self):
        self.speed = 0
        print(f"{self.name} stopped")


class DriveTrain:
    def __init__(self, leftMotor, rightMotor):
        self.leftMotor = leftMotor
        self.rightMotor = rightMotor

    def drive(self, leftSpeed, rightSpeed):
        self.leftMotor.spin(leftSpeed)
        self.rightMotor.spin(rightSpeed)
        print(f"Driving: Left={leftSpeed}%, Right={rightSpeed}%")

    def turnRight(self, speed):
        self.leftMotor.spin(speed)
        self.rightMotor.spin(-speed)
        print(f"Turning Right at {speed}%")

    def turnLeft(self, speed):
        self.leftMotor.spin(-speed)
        self.rightMotor.spin(speed)
        print(f"Turning Left at {speed}%")


class Controller:
    """Simulated controller for readability; replace with actual input code as needed."""
    def __init__(self, drivetrain, weapon):
        self.drivetrain = drivetrain
        self.weapon = weapon
        # Here you can define axes and buttons mapping
        self.forwardAxis = 0
        self.turnAxis = 1
        self.weaponAxis = 2
        self.buttonA = 0
        self.buttonB = 1

    def readAxis(self, axis):
        """Simulate reading an axis, returns -100 to 100"""
        # Replace with your input code
        return 0

    def readButton(self, button):
        """Simulate reading a button, returns True/False"""
        # Replace with your input code
        return False


# --- Motors ---
leftDrive = Motor("Left Drive")
rightDrive = Motor("Right Drive")
weapon = Motor("Weapon")

driveTrain = DriveTrain(leftDrive, rightDrive)
controller = Controller(driveTrain, weapon)

# --- Main Loop (simulated) ---
try:
    while True:
        # Simulated controller reads
        forward = controller.readAxis(controller.forwardAxis)
        turn = controller.readAxis(controller.turnAxis)

        leftSpeed = max(-100, min(100, forward + turn))
        rightSpeed = max(-100, min(100, forward - turn))

        driveTrain.drive(leftSpeed, rightSpeed)

        weaponSpeed = controller.readAxis(controller.weaponAxis)
        weapon.spin(weaponSpeed)

        if controller.readButton(controller.buttonA):
            print("Button A pressed")
        if controller.readButton(controller.buttonB):
            print("Button B pressed")

        time.sleep(0.05)

except KeyboardInterrupt:
    leftDrive.stop()
    rightDrive.stop()
    weapon.stop()