#include <Arduino.h>
#include <stdlib.h>

const byte PWM_L = 9, PWM_R = 10;
const byte DIR_L = 15, DIR_R = 16;
const byte ENC_L = 2, ENC_R = 3;
const byte FORWARD_L = HIGH, FORWARD_R = HIGH;

volatile long leftTicks = 0, rightTicks = 0;
volatile int8_t leftDirection = 1, rightDirection = 1;

char line[32];
byte used = 0;
bool discardLine = false;
unsigned long lastCommand = 0, lastReport = 0;

void leftEncoderCallback() {
  leftTicks += leftDirection;
}

void rightEncoderCallback() {
  rightTicks += rightDirection;
}

void setMotors(int left, int right) {
  // Keep the last direction at zero PWM so coasting edges keep their sign.
  if (left != 0) {
    int8_t sign = left > 0 ? 1 : -1;
    if (sign != leftDirection) analogWrite(PWM_L, 0);
    leftDirection = sign;
    digitalWrite(DIR_L, sign > 0 ? FORWARD_L : !FORWARD_L);
  }
  if (right != 0) {
    int8_t sign = right > 0 ? 1 : -1;
    if (sign != rightDirection) analogWrite(PWM_R, 0);
    rightDirection = sign;
    digitalWrite(DIR_R, sign > 0 ? FORWARD_R : !FORWARD_R);
  }
  analogWrite(PWM_L, abs(left));
  analogWrite(PWM_R, abs(right));
}

// Each motor value starts with a space and may have a + or - sign.
bool readPwm(byte &position, int &value) {
  if (line[position] != ' ') return false;
  while (line[position] == ' ') position++;

  bool reverse = line[position] == '-';
  if (reverse || line[position] == '+') position++;
  if (line[position] < '0' || line[position] > '9') return false;

  value = 0;
  while (line[position] >= '0' && line[position] <= '9') {
    value = value * 10 + (line[position] - '0');
    if (value > 255) return false;
    position++;
  }
  if (reverse) value = -value;
  return true;
}

void finishLine() {
  line[used] = '\0';
  byte position = 1;  // Skip the M in a command like M 90 -30.
  int left, right;
  if (!discardLine && line[0] == 'M' && readPwm(position, left)
      && readPwm(position, right) && line[position] == '\0') {
    setMotors(left, right);
    lastCommand = millis();
  } else {
    setMotors(0, 0);
  }
  used = 0;
  discardLine = false;
}

void setup() {
  Serial.begin(115200);
  pinMode(PWM_L, OUTPUT);
  pinMode(PWM_R, OUTPUT);
  pinMode(DIR_L, OUTPUT);
  pinMode(DIR_R, OUTPUT);
  pinMode(ENC_L, INPUT);
  pinMode(ENC_R, INPUT);
  setMotors(0, 0);
  digitalWrite(DIR_L, FORWARD_L);
  digitalWrite(DIR_R, FORWARD_R);
  attachInterrupt(digitalPinToInterrupt(ENC_L), leftEncoderCallback, CHANGE);
  attachInterrupt(digitalPinToInterrupt(ENC_R), rightEncoderCallback, CHANGE);
}

void loop() {
  for (byte i = 0; i < 64 && Serial.available(); ++i) {
    char c = Serial.read();
    if (c == '\n') finishLine();
    else if (used < sizeof(line) - 1 && c >= ' ' && c <= '~') line[used++] = c;
    else discardLine = true;
  }
  unsigned long now = millis();
  if (now - lastCommand >= 300) setMotors(0, 0);
  if (now - lastReport >= 100) {
    lastReport = now;
    noInterrupts();
    long left = leftTicks;
    long right = rightTicks;
    interrupts();
    Serial.print("E ");
    Serial.print(left);
    Serial.print(' ');
    Serial.println(right);
  }
}
