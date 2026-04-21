#include <WiFi.h>
#include <WebServer.h>
#include <LiquidCrystal.h>
#include <ESP32Servo.h>

// ================= WIFI =================
const char* ssid = "ESP_TEST";
const char* password = "12345678";

WebServer server(80);

// ================= LCD =================
LiquidCrystal lcd(13, 12, 14, 27, 26, 25);

// ================= SERVO =================
Servo gateServo;

// ================= PINS =================
#define ENTRY_TRIG 23
#define ENTRY_ECHO 22

#define EXIT_TRIG 21
#define EXIT_ECHO 19

#define IR_SLOT1 33
#define IR_SLOT2 32

// ================= VARIABLES =================
bool entryDetected = false;
bool exitDetected = false;

unsigned long entryTime = 0;
unsigned long exitTime = 0;

unsigned long lastEventTime = 0;
unsigned long displayTimer = 0;

// ================= FUNCTIONS =================

long readDistance(int trig, int echo) {
  digitalWrite(trig, LOW);
  delayMicroseconds(5);

  digitalWrite(trig, HIGH);
  delayMicroseconds(10);
  digitalWrite(trig, LOW);

  long duration = pulseIn(echo, HIGH, 30000);

  if (duration == 0) return -1;

  return duration * 0.034 / 2;
}

unsigned long timeDiff(unsigned long a, unsigned long b) {
  return (a > b) ? (a - b) : (b - a);
}

// 🔥 DISPLAY CONTROL
void showWelcome() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("WELCOME");
}

// 🔥 GATE FUNCTION
void openGate() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Gate Opening");

  for (int angle = 0; angle <= 90; angle += 5) {
    gateServo.write(angle);
    delay(20);
  }

  delay(4000);

  for (int angle = 90; angle >= 0; angle -= 5) {
    gateServo.write(angle);
    delay(20);
  }

  displayTimer = millis();
}

// ================= API =================

void handleAssign() {
  String plate = server.arg("plate");

  if (plate != "") {
    openGate();
  }

  server.send(200, "text/plain", "OK");
}

// ================= SETUP =================

void setup() {
  Serial.begin(115200);

  lcd.begin(16, 2);
  showWelcome();

  delay(2000);

  gateServo.attach(18);
  gateServo.write(0);

  pinMode(ENTRY_TRIG, OUTPUT);
  pinMode(ENTRY_ECHO, INPUT);

  pinMode(EXIT_TRIG, OUTPUT);
  pinMode(EXIT_ECHO, INPUT);

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
  }

  server.on("/assign", handleAssign);
  server.begin();
}

// ================= LOOP =================

void loop() {
  server.handleClient();

  // ===== COOLDOWN =====
  if (millis() - lastEventTime < 3000) return;

  // ===== READ SENSORS =====
  long entryDist = readDistance(ENTRY_TRIG, ENTRY_ECHO);
  delay(60);
  long exitDist = readDistance(EXIT_TRIG, EXIT_ECHO);
  delay(60);

  if (entryDist == -1) entryDist = 200;
  if (exitDist == -1) exitDist = 200;

  // ===== FILTER =====
  static int entryStable = 0;
  static int exitStable = 0;

  if (entryDist > 3 && entryDist < 20) entryStable++;
  else entryStable = 0;

  if (exitDist > 3 && exitDist < 20) exitStable++;
  else exitStable = 0;

  // ===== DETECT =====
  if (entryStable > 2 && !entryDetected) {
    entryDetected = true;
    entryTime = millis();
    Serial.println("ENTRY DETECTED");
  }

  if (exitStable > 2 && !exitDetected) {
    exitDetected = true;
    exitTime = millis();
    Serial.println("EXIT DETECTED");
  }

  // ===== SEQUENCE =====
  if (entryDetected && exitDetected) {

    if (timeDiff(entryTime, exitTime) < 1500) {

      lcd.clear();

      if (entryTime < exitTime) {
        Serial.println("ENTRY CONFIRMED");

        lcd.setCursor(0, 0);
        lcd.print("ENTRY CONFIRMED");

      } else {
        Serial.println("EXIT CONFIRMED");

        lcd.setCursor(0, 0);
        lcd.print("EXIT CONFIRMED");
      }

      displayTimer = millis();
      lastEventTime = millis();
    }

    entryDetected = false;
    exitDetected = false;
  }

  // ===== RETURN TO WELCOME =====
  if (millis() - displayTimer > 4000) {
    showWelcome();
  }

  // ===== RESET =====
  if (millis() - entryTime > 2000) entryDetected = false;
  if (millis() - exitTime > 2000) exitDetected = false;
}