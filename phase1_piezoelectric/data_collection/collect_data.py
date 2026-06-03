"""
collect_data.py
Phase 1 — Piezoelectric sensor array data collection
Reads labeled CSV from ESP32 and saves to file.

Usage:
    python collect_data.py --port /dev/ttyUSB0 --output data/raw_piezo.csv
    python collect_data.py --port COM5 --output data/raw_piezo.csv

Interactive operator workflow:
    1. Run this script
    2. Type X<val>, Y<val>, F<val>, R<val> to set labels
    3. Type START to begin collecting
    4. Apply weight at labeled position
    5. Type STOP after ~10 seconds
    6. Repeat for all grid points
"""

import serial
import argparse
import os
import sys
import time
from datetime import datetime


def collect(port: str, baud: int, output: str):
    os.makedirs(os.path.dirname(output) if os.path.dirname(output) else ".", exist_ok=True)

    print(f"Opening {port} at {baud} baud...")
    try:
        ser = serial.Serial(port, baud, timeout=0.1)
    except serial.SerialException as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    time.sleep(2)  # wait for ESP32 boot

    file_exists = os.path.isfile(output)
    f = open(output, "a")

    # Write header only if new file
    if not file_exists:
        f.write("timestamp_ms,ch1,ch2,ch3,ch4,"
                "dR1R0,dR2R0,dR3R0,dR4R0,"
                "true_x,true_y,force_g,rep_id\n")
        f.flush()

    print(f"Logging to: {output}")
    print("Type commands (X, Y, F, R, START, STOP, STATUS, BASELINE, quit):")

    sample_count = 0

    try:
        while True:
            # Non-blocking read from ESP32
            try:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
            except Exception:
                line = ""

            if line:
                # Data line: starts with digit (timestamp)
                if line[0].isdigit():
                    f.write(line + "\n")
                    f.flush()
                    sample_count += 1
                    if sample_count % 50 == 0:
                        print(f"  [Collected {sample_count} samples]")
                else:
                    # Info/status from ESP32
                    print(f"ESP32: {line}")

            # Non-blocking keyboard input
            import select
            rlist, _, _ = select.select([sys.stdin], [], [], 0)
            if rlist:
                cmd = sys.stdin.readline().strip()
                if cmd.lower() in ("quit", "exit", "q"):
                    break
                if cmd:
                    ser.write((cmd + "\n").encode())

    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    finally:
        ser.close()
        f.close()
        print(f"\nDone. Total samples: {sample_count}")
        print(f"Saved to: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port",   default="/dev/ttyUSB0")
    parser.add_argument("--baud",   type=int, default=115200)
    parser.add_argument("--output", default="data/raw_piezo.csv")
    args = parser.parse_args()
    collect(args.port, args.baud, args.output)
