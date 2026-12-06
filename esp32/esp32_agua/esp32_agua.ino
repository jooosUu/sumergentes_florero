// SUMERGENTES - florero de AGUA (sensor de nivel con 2 cables + 5 LEDs en barra)
//
// SENSOR: 2 cables (dupont en cadena) que bajan por la boca hasta el fondo, puntas tapadas
//   con cinta aislante. El pin tactil del ESP32 "siente" el agua: mas agua, mas cambia el valor.
//
// CONEXIONES:
//   cable sensor (punta tapada, dentro del agua) -> GPIO 4 (D4)
//   cable tierra (punta tapada, dentro del agua) -> GND
//   5 LEDs en barra (de abajo hacia arriba), cada uno:
//     pata larga -> resistencia 220 ohm -> GPIO ; pata corta -> GND
//     LED1 -> GPIO 18 | LED2 -> GPIO 19 | LED3 -> GPIO 21 | LED4 -> GPIO 22 | LED5 -> GPIO 23
//   Vacio: el LED1 respira. Se van prendiendo con el nivel (20 % cada uno).
//   Al echar agua destellan. Lleno: los 5 pulsan juntos (se rompe).
//
// SERIAL (115200): envia "nivel\n" (0.00 = vacio, 1.00 = lleno) cada 50 ms -> TouchDesigner
// Comandos por el Monitor Serie:
//   v = calibrar VACIO (con el florero vacio)
//   l = calibrar LLENO (con el florero lleno)
// La calibracion queda guardada aunque se desconecte.

#include <Preferences.h>

const int PIN_COBRE = 4;
const int LEDS[] = {18, 19, 21, 22, 23};
const int NL = 5;

Preferences prefs;

float vacio, lleno;
float valor = 0, nivel = 0, nivelPrev = 0, chispa = 0;

float leerCobre() {
  long s = 0;
  for (int i = 0; i < 16; i++) s += touchRead(PIN_COBRE);
  return s / 16.0;
}

void luz(int pin, float v) { analogWrite(pin, constrain(v, 0.0, 1.0) * 255); }

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < NL; i++) pinMode(LEDS[i], OUTPUT);
  prefs.begin("florero", false);
  valor = leerCobre();
  vacio = prefs.getFloat("vacio", valor);
  lleno = prefs.getFloat("lleno", vacio * 0.7);   // valor provisional hasta calibrar con 'l'
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    if (c == 'v') { vacio = valor; prefs.putFloat("vacio", vacio); Serial.println("# vacio calibrado"); }
    if (c == 'l') { lleno = valor; prefs.putFloat("lleno", lleno); Serial.println("# lleno calibrado"); }
  }

  valor = valor * 0.85 + leerCobre() * 0.15;                    // suavizado
  float n = (valor - vacio) / (lleno - vacio);
  float nivelMax = constrain(n, 0.0, 4.0);      // sigue midiendo por encima de 'lleno' (cada vaso nuevo se nota)
  nivel = constrain(n, 0.0, 1.0);               // los LEDs usan el nivel topado a 1

  // chispa cuando el nivel sube (alguien esta vertiendo)
  if (nivel - nivelPrev > 0.004) chispa = 1.0;
  chispa *= 0.93;
  nivelPrev = nivel;

  float t = millis() / 1000.0;
  if (nivel > 0.95) {                                   // lleno: los 5 pulsan juntos (se rompe)
    float p = 0.5 + 0.5 * sin(t * 6);
    for (int i = 0; i < NL; i++) luz(LEDS[i], p);
  } else {
    for (int i = 0; i < NL; i++) {
      float k = constrain(nivel * NL - i, 0.0, 1.0);    // barra: cada LED es 20 % del nivel
      if (i == 0) k = fmaxf(k, 0.1f + 0.25f * (0.5f + 0.5f * sinf(t * 1.5f)));   // el primero respira en reposo
      luz(LEDS[i], k * 0.8 + chispa * 0.6);             // destello al echar agua
    }
  }

  Serial.println(nivelMax, 2);
  delay(50);
}
