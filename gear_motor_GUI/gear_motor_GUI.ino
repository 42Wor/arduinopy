void setup() {
  pinMode(10, OUTPUT);  // Motor on Pin 10 (PWM)
  Serial.begin(9600);
}

void loop() {
  if (Serial.available() > 0) {
    int speed = Serial.parseInt();      // Read speed (0-255)
    int duration = Serial.parseInt();   // Read duration (ms)
    
    analogWrite(10, speed);             // Start motor
    delay(duration);                    // Run for duration
    analogWrite(10, 0);                 // Stop motor
  }
}