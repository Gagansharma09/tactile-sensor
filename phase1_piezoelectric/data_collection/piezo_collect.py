"""
piezo_collect.py  —  run this in Jupyter or as a script

Automates the full 4-position × 10-punch data collection session.
Guides you through each position, sends SET_POS commands automatically,
waits for 10 punches, then moves to the next position.

Usage in Jupyter:
    %run piezo_collect.py

Or terminal:
    python piezo_collect.py --port /dev/ttyUSB0
"""

import serial
import time
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import argparse

# ── CONFIG ──────────────────────────────────────────────────
PORT       = "/dev/ttyUSB0"   # change to COM5 etc on Windows
BAUD       = 115200
OUTPUT_CSV = "data/piezo_punches.csv"

# Grid positions: (label, x_cm, y_cm)
POSITIONS = [
    ("P1 — Top-Left",    2.5,  3.5),
    ("P2 — Top-Right",   7.5,  3.5),
    ("P3 — Bottom-Left", 2.5, 10.5),
    ("P4 — Bottom-Right",7.5, 10.5),
]

PUNCHES_PER_POS = 10
# ────────────────────────────────────────────────────────────


def show_grid(current_pos_idx):
    """Show the 14×10 pad with sensor positions and current target."""
    fig, ax = plt.subplots(figsize=(5, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.set_aspect('equal')
    ax.invert_yaxis()
    ax.set_xlabel("Width (cm)")
    ax.set_ylabel("Length (cm)")
    ax.set_title("Punch Target", fontsize=14, fontweight='bold')

    # Grid lines
    ax.axhline(7,  color='gray', linewidth=1, linestyle='--')
    ax.axvline(5,  color='gray', linewidth=1, linestyle='--')
    ax.add_patch(patches.Rectangle((0,0), 10, 14, fill=False,
                                   edgecolor='black', linewidth=2))

    # Sensor positions
    sensors = [(0,0,'S1'),(10,0,'S2'),(0,14,'S3'),(10,14,'S4')]
    for sx, sy, sl in sensors:
        ax.plot(sx, sy, 'ks', markersize=12)
        ax.annotate(sl, (sx, sy), textcoords="offset points",
                    xytext=(5, 5), fontsize=10, color='black')

    # All punch positions
    colors = ['#AEDFF7','#AEDFF7','#AEDFF7','#AEDFF7']
    for i, (label, x, y) in enumerate(POSITIONS):
        color = '#FF6B35' if i == current_pos_idx else '#AEDFF7'
        ax.plot(x, y, 'o', markersize=18, color=color,
                markeredgecolor='black', markeredgewidth=1.5)
        ax.annotate(f"P{i+1}", (x, y), ha='center', va='center',
                    fontsize=10, fontweight='bold')

    label, tx, ty = POSITIONS[current_pos_idx]
    ax.set_title(f"Punch here → {label}\n({tx}cm, {ty}cm)", 
                 fontsize=13, fontweight='bold', color='#FF6B35')
    plt.tight_layout()
    plt.savefig(f"data/target_P{current_pos_idx+1}.png", dpi=80)
    plt.show()
    plt.close()


def collect(port=PORT):
    os.makedirs("data", exist_ok=True)

    print(f"\nConnecting to {port}...")
    try:
        ser = serial.Serial(port, BAUD, timeout=2)
    except serial.SerialException as e:
        print(f"ERROR: {e}")
        print("Check port name. On Mac/Linux: ls /dev/tty*")
        print("On Windows: check Device Manager for COM port")
        return

    time.sleep(2.5)  # wait for ESP32 boot

    # Flush boot messages
    while ser.in_waiting:
        ser.readline()

    print("Connected.\n")

    rows = []
    total_punches = len(POSITIONS) * PUNCHES_PER_POS

    for pos_idx, (pos_label, x, y) in enumerate(POSITIONS):

        print("=" * 50)
        print(f"POSITION {pos_idx+1}/4 — {pos_label}")
        print(f"Coordinates: X={x}cm, Y={y}cm")
        print(f"Punches needed: {PUNCHES_PER_POS}")
        print("=" * 50)

        # Show visual guide
        try:
            show_grid(pos_idx)
        except Exception:
            pass  # skip if matplotlib not available

        input(f"\nPosition yourself at {pos_label}. Press ENTER when ready...")

        # Send position command to ESP32
        cmd = f"SET_POS {x} {y}\n"
        ser.write(cmd.encode())
        time.sleep(0.2)

        # Drain any response
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"  ESP32: {line}")

        print(f"\nPUNCH! Punch {PUNCHES_PER_POS} times at {pos_label}")
        print("(Waiting for data...)\n")

        punches_received = 0
        while punches_received < PUNCHES_PER_POS:
            try:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
            except Exception:
                continue

            if not line:
                continue

            # Data line starts with EVENT
            if line.startswith("EVENT,"):
                parts = line.split(",")
                if len(parts) >= 12:
                    row = {
                        "s1_peak":  int(parts[1]),
                        "s2_peak":  int(parts[2]),
                        "s3_peak":  int(parts[3]),
                        "s4_peak":  int(parts[4]),
                        "s1_norm":  float(parts[5]),
                        "s2_norm":  float(parts[6]),
                        "s3_norm":  float(parts[7]),
                        "s4_norm":  float(parts[8]),
                        "true_x":   float(parts[9]),
                        "true_y":   float(parts[10]),
                        "punch_id": int(parts[11]),
                    }
                    rows.append(row)
                    punches_received += 1

                    collected_total = (pos_idx * PUNCHES_PER_POS) + punches_received
                    bar = "█" * punches_received + "░" * (PUNCHES_PER_POS - punches_received)
                    print(f"  [{bar}] {punches_received}/{PUNCHES_PER_POS}  "
                          f"S1={row['s1_peak']:4d} S2={row['s2_peak']:4d} "
                          f"S3={row['s3_peak']:4d} S4={row['s4_peak']:4d}  "
                          f"Total: {collected_total}/{total_punches}")

            elif "[DONE]" in line:
                print(f"\n  ✓ {pos_label} complete!")

            elif "[INFO]" not in line and line:
                print(f"  {line}")

        print()

    ser.close()

    # ── SAVE ────────────────────────────────────────────────
    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"\n{'='*50}")
    print(f"DATA COLLECTION COMPLETE")
    print(f"Total events: {len(df)}")
    print(f"Saved to: {OUTPUT_CSV}")
    print(f"{'='*50}\n")

    # ── QUICK SUMMARY ────────────────────────────────────────
    print("Summary per position:")
    print(df.groupby(["true_x","true_y"])[["s1_peak","s2_peak","s3_peak","s4_peak"]].mean().round(1))

    plot_response_heatmap(df)
    return df


def plot_response_heatmap(df):
    """Show average peak response per sensor per position."""
    fig, axes = plt.subplots(2, 2, figsize=(10, 12))
    axes = axes.flatten()

    sensors = ["s1_peak","s2_peak","s3_peak","s4_peak"]
    sensor_labels = ["S1 (top-left)","S2 (top-right)","S3 (bot-left)","S4 (bot-right)"]

    for i, (s, sl) in enumerate(zip(sensors, sensor_labels)):
        ax = axes[i]
        pivot = df.pivot_table(values=s, index="true_y", columns="true_x", aggfunc="mean")
        im = ax.imshow(pivot.values, aspect='auto', cmap='hot',
                       origin='upper', vmin=0, vmax=df[sensors].max().max())
        ax.set_title(sl, fontweight='bold')
        ax.set_xticks(range(len(pivot.columns)))
        ax.set_xticklabels([f"{v:.1f}" for v in pivot.columns])
        ax.set_yticks(range(len(pivot.index)))
        ax.set_yticklabels([f"{v:.1f}" for v in pivot.index])
        ax.set_xlabel("X (cm)")
        ax.set_ylabel("Y (cm)")
        plt.colorbar(im, ax=ax, label="Peak ADC")

    plt.suptitle("Mean Peak Response per Sensor per Position", 
                 fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig("data/response_heatmap.png", dpi=100)
    plt.show()
    print("Heatmap saved: data/response_heatmap.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default=PORT)
    args = parser.parse_args()
    df = collect(args.port)
