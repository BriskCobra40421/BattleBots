#include <Servo.h>  // For ESC control

class Motor {
  private:
    Servo esc;
    int pin;
    int speed; // -100 to 100

  public:
    Motor(int signalPin) {
      pin = signalPin;
      speed = 0;
    }

    void attach() {
      esc.attach(pin);
    }

    void spin(int percent) {
      speed = constrain(percent, -100, 100);
      int pwm = map(speed, -100, 100, 1000, 2000); // ESC pulse width
      esc.writeMicroseconds(pwm);
    }

    void gradualSpeed(int target, int stepDelay=50) {
      int step = (target > speed) ? 1 : -1;
      while(speed != target){
        speed += step;
        spin(speed);
        delay(stepDelay);
      }
    }

    void stop() {
      spin(0);
    }
};

class DriveTrain {
  public:
    Motor* leftMotor;
    Motor* rightMotor;

    DriveTrain(Motor* left, Motor* right) {
      leftMotor = left;
      rightMotor = right;
    }

    void drive(int leftSpeed, int rightSpeed) {
      leftMotor->spin(leftSpeed);
      rightMotor->spin(rightSpeed);
    }

    void turnRight(int speed) {
      leftMotor->spin(speed);
      rightMotor->spin(-speed);
    }

    void turnLeft(int speed) {
      leftMotor->spin(-speed);
      rightMotor->spin(speed);
    }
};

// --- Pins for RC receiver ---
int forwardPin = 2;   // left stick vertical
int turnPin = 3;      // right stick horizontal
int weaponPin = 4;    // weapon throttle
int buttonPin1 = 5;   // example button

Motor leftDrive(9);
Motor rightDrive(10);
Motor weapon(11);

DriveTrain driveTrain(&leftDrive, &rightDrive);

void setup() {
  leftDrive.attach();
  rightDrive.attach();
  weapon.attach();

  pinMode(buttonPin1, INPUT);
}

// Helper: read RC PWM (1000-2000 us)
int readPWM(int pin){
  int val = pulseIn(pin, HIGH, 25000); // microseconds
  return val;
}

void loop() {
  // --- Read RC channels ---
  int forward = readPWM(forwardPin) - 1500; // -500..500
  int turn = readPWM(turnPin) - 1500;       // -500..500

  // Map to -100..100
  int leftSpeed = constrain(map(forward + turn, -500, 500, -100, 100), -100, 100);
  int rightSpeed = constrain(map(forward - turn, -500, 500, -100, 100), -100, 100);

  driveTrain.drive(leftSpeed, rightSpeed);

  // Weapon channel
  int weaponPWM = readPWM(weaponPin);
  int weaponSpeed = map(weaponPWM, 1000, 2000, 0, 100);
  weapon.spin(weaponSpeed);

  // Button example
  if(digitalRead(buttonPin1) == HIGH){
    // do something, e.g., toggle weapon
  }

  delay(20); // loop every 20 ms (~50 Hz)
}