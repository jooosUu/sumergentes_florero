const int LEDS[] = {18, 19, 21, 22, 23};
void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 5; i++) pinMode(LEDS[i], OUTPUT);
}
void loop() {
  int fase = (millis() / 700) % 6;            // LED1..LED5 uno a uno, luego todos apagados
  for (int i = 0; i < 5; i++) digitalWrite(LEDS[i], i == fase ? HIGH : LOW);
  long s = 0; for (int i = 0; i < 16; i++) s += touchRead(4);
  Serial.print("led="); Serial.print(fase < 5 ? fase + 1 : 0);
  Serial.print(" touchD4="); Serial.println(s / 16);
  delay(100);
}
