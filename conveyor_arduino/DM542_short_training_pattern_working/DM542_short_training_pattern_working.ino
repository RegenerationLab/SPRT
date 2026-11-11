// Included libraries
#include <AccelStepper.h>
#include <MultiStepper.h>
// Register pins to control motors with libraries (motortype, Dir+Pin, Pul+Pin)
AccelStepper stepper1 = AccelStepper(1, 48, 46);
AccelStepper stepper2 = AccelStepper(1, 44, 42);
// Set up paizo buzzer and button pins
int buzzer = 52; //input is set to pin 52
const int buttonPin = 50;
// Push button elements
int buttonPushCounter = 0;
int buttonState = 0;
int lastButtonState = 0;
// Qty of tray movements
int n1 = 10;
int n2 = 11+n1;
int i;


void setup() {
  Serial.begin(115200);
  stepper1.setMaxSpeed(10000);
  stepper1.setAcceleration(5000);
  stepper2.setMaxSpeed(10000);
  stepper2.setAcceleration(5000);
}

void moveForward(void) {
  Serial.print(" moveForeward: ");
  Serial.print(stepper1.currentPosition());
  Serial.print(", ");
  Serial.print(stepper2.currentPosition());
  while (stepper1.currentPosition() >= -2950 || stepper2.currentPosition() >= -2950) {
    stepper1.setSpeed(-5000);
    stepper2.setSpeed(-5000);
    while (stepper1.runSpeed() || stepper2.runSpeed()) {};
  };
}

void moveBackward(void) {
  Serial.print(" moveBackward: ");
  Serial.print(stepper1.currentPosition());
  Serial.print(", ");
  Serial.print(stepper2.currentPosition());
  while (stepper1.currentPosition() <= 2950 || stepper2.currentPosition() <= 2950) {
    stepper1.setSpeed(5000);
    stepper2.setSpeed(5000);
    while (stepper1.runSpeed() || stepper2.runSpeed()) {};
  };
}

void resetPos(void) {
  stepper1.setCurrentPosition(0);
  stepper2.setCurrentPosition(0);
}

void debounce(void) {
  delay(20);
}

void operatorBeep(void) {
  tone(buzzer,1000,500);
}

void pelletBeep(void) {
  tone(buzzer,4000,1000);
}

void emptyBeep(void) {
  tone(buzzer,500,1000);
}

void endBeep(void) {
  tone(buzzer,2000,5000);
}

void pelletWait(void) {
  delay(15000);
}

void emptyWait(void) {
  delay(5000);
}

void imageWait(void) {
  delay(60000);
}

void runBehaviorLoop(void) {
  resetPos();
  moveForward();
  pelletBeep();
  pelletWait();
  emptyBeep();
  resetPos();
  moveForward();
  emptyWait();
  resetPos();
  moveBackward();
  pelletBeep();
  pelletWait();
  emptyBeep();
  resetPos();
  moveForward();
  emptyWait();
  resetPos();
  moveBackward();
  pelletBeep();
  pelletWait();
  emptyBeep();
  resetPos();
  moveForward();
  emptyWait();
  resetPos();
  moveBackward();
  pelletBeep();
  pelletWait();
  emptyBeep();
  resetPos();
  moveForward();
  emptyWait();
  resetPos();
  moveBackward();
  pelletBeep();
  pelletWait();
  emptyBeep();
  resetPos();
  moveForward();
  emptyWait();
}




void loop() {
  // DO NOT EDIT THIS SECTION //
  buttonState = digitalRead(buttonPin);
  if (buttonState != lastButtonState) {
    buttonPushCounter++;
  } else {
    //do nothing
  }
  delay(20); 
  if (buttonPushCounter % 2 == 1) {
    operatorBeep();
    delay (200);
    for (i=0; i<n1; i++) {
      runBehaviorLoop();
      debounce();
      }
    delay (200);
    operatorBeep();
    resetPos();
    moveForward();
    endBeep();
    imageWait();
    int i = 0;
    delay (20);
    for (i=0; i<n2; i++) {
      resetPos();
      moveBackward();
      delay (20);
      }
    endBeep();
    delay (20);
    }
  lastButtonState = buttonState;
  delay (200);
}
