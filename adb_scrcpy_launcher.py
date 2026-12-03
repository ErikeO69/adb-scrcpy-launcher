#!/usr/bin/env python3
"""Lanza scrcpy sobre el teléfono Android conectado por ADB.

Requisitos
----------
- Android Platform Tools (adb) en el PATH, o define ADB_PATH.
- scrcpy en el PATH.

Uso
---
    python adb_scrcpy_launcher.py
    python adb_scrcpy_launcher.py --serial ABC123 --max-size 720
    python adb_scrcpy_launcher.py --list

Variables de entorno opcionales
-------------------------------
    ADB_PATH         Ruta explícita a adb.exe / adb.
    ANDROID_SERIAL   Serial del dispositivo a usar por defecto.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ADB_NAME = "adb.exe" if os.name == "nt" else "adb"
SCRCPY_NAME = "scrcpy.exe" if os.name == "nt" else "scrcpy"


def find_adb() -> str | None:
    """Busca adb sin rutas fijas de una máquina concreta."""
    candidates: list[Path] = []
    env_path = os.environ.get("ADB_PATH")
    if env_path:
        candidates.append(Path(env_path).expanduser())
    candidates += [
        Path.home() / "platform-tools" / ADB_NAME,
        Path.cwd() / "platform-tools" / ADB_NAME,
        Path.cwd() / ADB_NAME,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return shutil.which("adb")


def run(command: list[str], timeout: int = 30, capture: bool = False):
    """Ejecuta un comando y devuelve el resultado (o None si falla)."""
    options = {"timeout": timeout, "check": False}
    if capture:
        options.update(
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    try:
        return subprocess.run(command, **options)
    except subprocess.TimeoutExpired:
        print("  Tiempo agotado.")
    except FileNotFoundError:
        print(f"  No se encontró el programa: {command[0]}")
    return None


def list_devices(adb: str) -> dict[str, str]:
    """Devuelve {serial: estado} según 'adb devices'."""
    result = run([adb, "devices"], timeout=20, capture=True)
    devices: dict[str, str] = {}
    if result is None:
        return devices
    for line in (result.stdout or "").splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2:
            devices[parts[0]] = parts[1]
    return devices


def choose_device(devices: dict[str, str], requested: str | None) -> str | None:
    """Elige un dispositivo autorizado (por argumento, entorno o menú)."""
    authorized = [serial for serial, state in devices.items() if state == "device"]

    if requested:
        state = devices.get(requested)
        if state is None:
            print(f"\nEl serial {requested} no aparece en 'adb devices'.")
            return None
        if state != "device":
            print(f"\n{requested} aparece como '{state}'. Autoriza ADB en el teléfono.")
            return None
        return requested

    env_serial = os.environ.get("ANDROID_SERIAL")
    if env_serial in authorized:
        return env_serial

    if len(authorized) == 1:
        return authorized[0]

    if len(authorized) > 1:
        print("\nHay varios teléfonos autorizados:")
        for index, serial in enumerate(authorized, 1):
            print(f"  {index}. {serial}")
        choice = input("Número del teléfono: ").strip()
        if not choice.isdigit() or not (1 <= int(choice) <= len(authorized)):
            print("Selección inválida.")
            return None
        return authorized[int(choice) - 1]

    print("\nNo hay teléfonos autorizados.")
    if devices:
        for serial, state in devices.items():
            print(f"  {serial}: {state}")
    print("Desbloquea el teléfono y acepta el permiso USB.")
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Lanza scrcpy sobre un dispositivo Android.")
    parser.add_argument("--serial", help="Serial ADB concreto (si no, autodetección)")
    parser.add_argument("--max-size", type=int, default=720, help="Resolución máxima (px)")
    parser.add_argument("--max-fps", type=int, default=30, help="FPS máximos")
    parser.add_argument("--bit-rate", default="2M", help="Bitrate de vídeo, p. ej. 2M")
    parser.add_argument("--no-audio", action="store_true", help="Desactivar el audio")
    parser.add_argument("--list", action="store_true", help="Listar dispositivos y salir")
    args = parser.parse_args()

    print("=" * 45)
    print("    ADB + SCRCPY")
    print("=" * 45)

    adb = find_adb()
    scrcpy = shutil.which("scrcpy")

    if not adb:
        print("\nERROR: no se encontró adb.exe.")
        print("Instala Android Platform Tools o define la variable ADB_PATH.")
        return 1

    if not scrcpy:
        print("\nERROR: scrcpy no está en el PATH.")
        print("Descárgalo en https://github.com/Genymobile/scrcpy y agrégalo al PATH.")
        return 1

    print(f"\nADB:    {adb}")
    print(f"scrcpy: {scrcpy}")

    run([adb, "start-server"], timeout=30)
    time.sleep(1)

    devices = list_devices(adb)
    if args.list:
        if devices:
            for serial, state in devices.items():
                print(f"  {serial}: {state}")
        else:
            print("  (sin dispositivos)")
        return 0

    serial = choose_device(devices, args.serial)
    if not serial:
        return 1

    command = [
        scrcpy,
        "-s",
        serial,
        f"--max-size={args.max_size}",
        f"--max-fps={args.max_fps}",
        f"--video-bit-rate={args.bit_rate}",
    ]
    if args.no_audio:
        command.append("--no-audio")

    print(f"\nTeléfono conectado: {serial}")
    print("Abriendo pantalla... (Ctrl+C para salir)\n")
    try:
        run(command, timeout=86400)
    except KeyboardInterrupt:
        print("\nProyección interrumpida.")
    print("Proceso terminado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
