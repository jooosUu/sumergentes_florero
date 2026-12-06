# Sumergentes

Respaldo completo y organizado de todos los módulos del proyecto **Sumergentes**.

## Estructura del repositorio

- **`esp32/`** (`C:\sumergentes_esp32`): Código ESP32 (`esp32_agua.ino`, `diag.ino`) para lectura capacitiva de nivel de agua y control de barra de 5 LEDs + scripts de calibración y registro serial.
- **`florero/`** (`C:\sumergentes_florero`): Escenas Blender del florero (`florero.blend`, `florero_caida.blend`, `florero_espiral.blend`), script `florero.py` y secuencias renderizadas.
- **`arbol/`** (`C:\sumergentes_arbol`): Escena Blender del árbol (`arbolito.blend`), `arbolito.py`, `tracking.json` y secuencias renderizadas.
- **`mediapipe/`** (`C:\sumergentes_mp`): Modelos de MediaPipe (`face_landmarker.task`, `hand_landmarker.task`) y assets de ojos/seguimiento (sin entorno virtual Python).
- **`td_puente/`** (`C:\td_puente`): Scripts Python de puente, mapping y diagnóstico para TouchDesigner.
