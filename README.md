# ADB + scrcpy Launcher

Lanzador de escritorio que detecta un telefono Android conectado por ADB y abre su pantalla con **scrcpy**. No guarda seriales, rutas ni datos de ningun equipo.

## Caracteristicas

- Autodeteccion de `adb` y `scrcpy` en el PATH.
- Selector de dispositivo cuando hay varios conectados.
- Argumentos para resolucion, FPS, bitrate y audio.
- Sin dependencias de Python (solo biblioteca estandar).

## Requisitos

- Python 3.10 o superior.
- [Android Platform Tools](https://developer.android.com/tools/releases/platform-tools) (`adb`).
- [scrcpy](https://github.com/Genymobile/scrcpy) en el PATH.
- Depuracion USB activada y permiso aceptado en el telefono.

## Instalacion y uso

```bash
pip install -r requirements.txt
python adb_scrcpy_launcher.py
```

Opciones utiles:

```bash
python adb_scrcpy_launcher.py --list
python adb_scrcpy_launcher.py --serial ABC123 --max-size 720
python adb_scrcpy_launcher.py --no-audio --max-fps 30
```

Si `adb` no esta en el PATH, define `ADB_PATH` (ver `.env.example`).

## Privacidad

El programa no envia informacion a ningun servidor ni incluye cuentas, seriales o rutas de ejemplo. Todo ocurre en tu equipo.

## Licencia

MIT. Consulta `LICENSE`.
