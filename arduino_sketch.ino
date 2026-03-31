String inputString = "";
bool stringComplete = false;

void setup() {
  Serial.begin(9600);
  inputString.reserve(200);
  
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);
}

void loop() {
  serialEvent();
  
  if (stringComplete) {
    processCommand(inputString);
    inputString = "";
    stringComplete = false;
  }
}

void serialEvent() {
  while (Serial.available()) {
    char inChar = (char)Serial.read();
    inputString += inChar;
    if (inChar == '\n') {
      stringComplete = true;
    }
  }
}

void processCommand(String cmd) {
  cmd.trim();
  
  if (cmd == "HELLO") {
    Serial.println("Arduino: Hello received!");
  }
  else if (cmd == "LED_ON") {
    digitalWrite(LED_BUILTIN, HIGH);
    Serial.println("LED: ON");
  }
  else if (cmd == "LED_OFF") {
    digitalWrite(LED_BUILTIN, LOW);
    Serial.println("LED: OFF");
  }
  else if (cmd.startsWith("READ_A0")) {
    int value = analogRead(A0);
    Serial.println(value);
  }
  else if (cmd.startsWith("WRITE:")) {
    int pin = cmd.substring(6, cmd.indexOf(":")).toInt();
    int val = cmd.substring(cmd.indexOf(":") + 1).toInt();
    pinMode(pin, OUTPUT);
    digitalWrite(pin, val);
    Serial.println("OK");
  }
  else {
    Serial.println("Unknown command");
  }
}