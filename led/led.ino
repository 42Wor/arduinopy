void setup() {
  pinMode(13, OUTPUT);  // Built-in LED on pin 13
  Serial.begin(9600);   // Start serial at 9600 baud
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    if (command == '1') {
      digitalWrite(13, HIGH);  // Turn LED ON
    } else if (command == '0') {
      digitalWrite(13, LOW);   // Turn LED OFF
    }
  }
}