// ===================================================================
//  ESP P4 AI ABED2926 - student board simulation (Wokwi)
//  Abed Mihilia 2 2026
//
//  Wokwi has no Guition ESP32-P4 4.3" yet, so a normal ESP32 stands in
//  for the P4. The logic (I2C, PCF8574, D0-D7, buttons, PWM, ADC) is the
//  same on the real board - only the pin numbers change:
//
//    real board (P4)          simulation (ESP32)
//    SDA / SCL          ->    21 / 22
//    IO32 button MODE   ->    32
//    IO33 button BEEP   ->    33
//    IO49 IO50 IO51 RGB ->    25 26 27
//    IO31 buzzer        ->    14
//    IO30 servo         ->    13
//    IO52 potentiometer ->    34 (ADC)
//    PCF8574 P0-P7 -> 74HCT244 -> D0-D7 (5V outputs, LEDs here)
//
//  What it shows:
//   - PCF address comes from SW1 (A0 A1 A2): 0x20 ... 0x26.
//     Try switch 1-3 while running - the program finds the new address.
//     All three ON = 0x27 = SAME address as the LCD -> conflict (real lesson!)
//   - MODE button: running light / binary counter / bar graph from the pot
//   - BEEP button: buzzer + all D0-D7 blink
//   - Potentiometer: servo angle + RGB colour + LCD percent
// ===================================================================
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <ESP32Servo.h>

#define PIN_SDA 21
#define PIN_SCL 22
#define PIN_BTN_MODE 32
#define PIN_BTN_BEEP 33
#define PIN_R 25
#define PIN_G 26
#define PIN_B 27
#define PIN_BUZZER 14
#define PIN_SERVO 13
#define PIN_POT 34

LiquidCrystal_I2C lcd(0x27, 16, 2);
Servo servo;

uint8_t pcfAddr = 0;          // 0 = not found
uint8_t mode = 0;             // 0 run, 1 count, 2 bar
const char *modeName[] = {"RUN  ", "COUNT", "BAR  "};
uint8_t pattern = 1, counter = 0;
unsigned long tStep = 0, tScan = 0;

// ---------- PCF8574 ----------
uint8_t findPcf() {
  for (uint8_t a = 0x20; a <= 0x26; a++) {     // 0x27 is the LCD
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) return a;
  }
  return 0;
}

void pcfWrite(uint8_t v) {
  if (!pcfAddr) return;
  Wire.beginTransmission(pcfAddr);
  Wire.write(v);
  Wire.endTransmission();
}

// ---------- RGB colour wheel ----------
void rgbWheel(int pos) {                       // pos 0..255
  int r, g, b;
  if (pos < 85)       { r = 255 - pos * 3; g = pos * 3;       b = 0; }
  else if (pos < 170) { pos -= 85;  r = 0;   g = 255 - pos * 3; b = pos * 3; }
  else                { pos -= 170; r = pos * 3; g = 0;     b = 255 - pos * 3; }
  analogWrite(PIN_R, r);
  analogWrite(PIN_G, g);
  analogWrite(PIN_B, b);
}

bool pressed(int pin, bool &last) {            // true once per press
  bool now = digitalRead(pin) == LOW;
  bool edge = now && !last;
  last = now;
  return edge;
}

void setup() {
  Serial.begin(115200);
  Wire.begin(PIN_SDA, PIN_SCL);
  pinMode(PIN_BTN_MODE, INPUT_PULLUP);
  pinMode(PIN_BTN_BEEP, INPUT_PULLUP);
  pinMode(PIN_R, OUTPUT); pinMode(PIN_G, OUTPUT); pinMode(PIN_B, OUTPUT);
  servo.attach(PIN_SERVO);

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0); lcd.print("ESP P4 AI BOARD");
  lcd.setCursor(0, 1); lcd.print("Abed Mihilia");
  Serial.println("ESP P4 AI ABED2926 - simulation");
  Serial.println("PCF8574 powers up with ALL outputs HIGH -> D0-D7 ON (like the real board)");
  delay(1500);
  lcd.clear();
}

void loop() {
  static bool lastMode = false, lastBeep = false;
  unsigned long now = millis();

  // find the PCF again every second (the DIP switch may have changed)
  if (now - tScan > 1000) {
    tScan = now;
    uint8_t a = findPcf();
    if (a != pcfAddr) {
      pcfAddr = a;
      if (a) Serial.printf("PCF8574 found at 0x%02X\n", a);
      else   Serial.println("PCF8574 not found! SW1 = 1,2,3 all ON -> 0x27 = LCD address. Change SW1.");
    }
  }

  int pot = analogRead(PIN_POT);               // 0..4095
  int percent = map(pot, 0, 4095, 0, 100);
  int angle = map(pot, 0, 4095, 0, 180);
  servo.write(angle);
  rgbWheel(map(pot, 0, 4095, 0, 255));

  if (pressed(PIN_BTN_MODE, lastMode)) {
    mode = (mode + 1) % 3;
    Serial.printf("MODE -> %s\n", modeName[mode]);
  }
  if (pressed(PIN_BTN_BEEP, lastBeep)) {
    Serial.println("BEEP");
    tone(PIN_BUZZER, 1000, 150);
    pcfWrite(0xFF); delay(120); pcfWrite(0x00); delay(120);
  }

  if (now - tStep > 150) {
    tStep = now;
    uint8_t out = 0;
    if (mode == 0) {                           // running light D0 -> D7
      pattern = pattern == 0x80 ? 1 : pattern << 1;
      out = pattern;
    } else if (mode == 1) {                    // binary counter
      out = counter++;
    } else {                                   // bar graph from the pot
      int n = map(pot, 0, 4095, 0, 8);
      out = n == 0 ? 0 : (0xFF >> (8 - n));
    }
    pcfWrite(out);

    lcd.setCursor(0, 0);
    if (pcfAddr) lcd.printf("PCF 0x%02X %s ", pcfAddr, modeName[mode]);
    else         lcd.print("PCF ? SW1=0x27! ");
    lcd.setCursor(0, 1);
    lcd.printf("POT%3d%% SRV%3d ", percent, angle);
  }
}
