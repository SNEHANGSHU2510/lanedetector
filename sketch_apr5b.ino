#include <Servo.h>

Servo steering;

String input = "";
int currentAngle = 90;

// Pins
const int leftLED = 3;
const int centerLED = 4;
const int rightLED = 5;
const int buzzer = 6;

// Calibration
const int LEFT = 40;
const int CENTER = 90;
const int RIGHT = 140;

void setup() {
  Serial.begin(9600);

  steering.attach(9);
  steering.write(currentAngle);

  pinMode(leftLED, OUTPUT);
  pinMode(centerLED, OUTPUT);
  pinMode(rightLED, OUTPUT);
  pinMode(buzzer, OUTPUT);

  setOutput(CENTER);
}

void loop() {
  readSerialData();
}

// 📥 Read angle
void readSerialData() {
  while (Serial.available()) {
    char c = Serial.read();

    if (c == '\n') {
      int target = input.toInt();
      input = "";

      // ❌ REMOVE constrain
      // target = constrain(target, 70, 110);

      updateServo(target);
      setOutput(target);
    } else {
      input += c;
    }
  }
}

// ⚡ Instant servo response (NO DELAY)
void updateServo(int target) {
  if (target != currentAngle) {
    steering.write(target);
    currentAngle = target;
  }
}

// 💡 LED + 🔊 Buzzer
void setOutput(int angle) {

  digitalWrite(leftLED, LOW);
  digitalWrite(centerLED, LOW);
  digitalWrite(rightLED, LOW);

  if (angle < 70) {
    digitalWrite(leftLED, HIGH);
    beepQuick(1);
  } 
  else if (angle > 110) {
    digitalWrite(rightLED, HIGH);
    beepQuick(2);
  } 
  else {
    digitalWrite(centerLED, HIGH);
    digitalWrite(buzzer, LOW);
  }
}

// 🔊 Faster buzzer
void beepQuick(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(buzzer, HIGH);
    delay(60);
    digitalWrite(buzzer, LOW);
    delay(60);
  }
}