



import os
import glob

# Check all possible save locations
paths = [
    '/Users/gagansharma/data/phase2_piezoelectric/',
    '/Users/gagansharma/data/',
    os.path.expanduser('~') + '/data/',
]

for path in paths:
    if os.path.exists(path):
        print(f"\nFound directory: {path}")
        for root, dirs, files in os.walk(path):
            for f in files:
                if f.endswith('.csv'):
                    full = os.path.join(root, f)
                    size = os.path.getsize(full)
                    print(f"  {full} — {size/1024:.1f} KB")
# ============================================================
# CELL 1 — CONFIGURATION (run once)
# ============================================================
 
import serial
import time
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os
import glob
import warnings
warnings.filterwarnings('ignore')
from IPython.display import clear_output
 
PORT         = '/dev/cu.usbserial-0001'
BAUD         = 115200
PAD_W        = 15.0
PAD_H        = 15.0
GRID_COLS    = 16
GRID_ROWS    = 16
TOTAL_PTS    = GRID_COLS * GRID_ROWS   # 256
TOTAL_SWEEPS = 5
SHEET_NAME   = 'exp1_2x2_15x15cm'
SAVE_DIR     = f'/Users/gagansharma/data/phase2/{SHEET_NAME}'
os.makedirs(SAVE_DIR, exist_ok=True)
 
X_STEP = PAD_W / (GRID_COLS - 1)
Y_STEP = PAD_H / (GRID_ROWS - 1)
 
# Pre-compute all grid positions in order
GRID_POSITIONS = []
y = 0.0
for row in range(GRID_ROWS):
    x = 0.0
    for col in range(GRID_COLS):
        GRID_POSITIONS.append((round(x, 2), round(y, 2)))
        x += X_STEP
    y += Y_STEP
 
print("=" * 55)
print("  TACTILE COLLECTION — FIXED VERSION")
print("=" * 55)
print(f"  Port     : {PORT}")
print(f"  Grid     : {GRID_COLS}x{GRID_ROWS} = {TOTAL_PTS} points")
print(f"  Spacing  : {X_STEP*10:.0f}mm")
print(f"  Pad      : {PAD_W}x{PAD_H}cm")
print(f"  Sweeps   : {TOTAL_SWEEPS}")
print(f"  Save dir : {SAVE_DIR}")
print(f"  Auto-save: every tap")
print("=" * 55)
print("\nRun Cell 2 to connect.")
 
 
# ============================================================
# CELL 2 — CONNECT (run once)
# ============================================================
 
print(f"Connecting to {PORT}...")
try:
    ser = serial.Serial(PORT, BAUD, timeout=2)
    time.sleep(2.5)
except Exception as e:
    print(f"ERROR: {e}")
    print("Close Serial Monitor if open")
    raise
 
# Drain startup
deadline = time.time() + 6
while time.time() < deadline:
    if ser.in_waiting:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line:
            print(f"  {line}")
        if '[WAIT]' in line:
            break
    time.sleep(0.05)
 
print("\nSending CAL...")
ser.write(b'CAL\n')
time.sleep(4)
while ser.in_waiting:
    line = ser.readline().decode('utf-8', errors='ignore').strip()
    if line:
        print(f"  {line}")
 
print("\nConnected. Run Cell 3.")
 
 
# ============================================================



# ============================================================
# CELL 3 — RUN ONE SWEEP (run 5 times)
# ============================================================

existing  = sorted(glob.glob(f'{SAVE_DIR}/sweep_*.csv'))
complete  = [f for f in existing if 'autosave' not in f]
sweep_num = len(complete) + 1

# GRID — 15x15, 10mm spacing, starts at 0
GRID_POSITIONS = []
for row in range(15):
    for col in range(15):
        x = round(col * 1.0, 2)
        y = round(row * 1.0, 2)
        GRID_POSITIONS.append((x, y))

TOTAL_PTS = len(GRID_POSITIONS)  # 225

print(f"Grid: 15x15 = {TOTAL_PTS} points")
print(f"X: {GRID_POSITIONS[0][0]} to {GRID_POSITIONS[-1][0]} cm")
print(f"Y: {GRID_POSITIONS[0][1]} to {GRID_POSITIONS[-1][1]} cm")
print(f"First: {GRID_POSITIONS[0]}  Last: {GRID_POSITIONS[-1]}")

if sweep_num > TOTAL_SWEEPS:
    print(f"All {TOTAL_SWEEPS} sweeps done. Run Cell 4.")
else:
    autosave_path = f'{SAVE_DIR}/sweep_{sweep_num}_autosave.csv'
    records  = []
    pts_done = 0

    if os.path.exists(autosave_path):
        df_resume = pd.read_csv(autosave_path)
        records   = df_resume.to_dict('records')
        pts_done  = len(records)
        print(f"RESUMING from point {pts_done}")
    else:
        print(f"Starting Sweep {sweep_num} of {TOTAL_SWEEPS}")

    print(f"Points remaining: {TOTAL_PTS - pts_done}")
    print("Starting in 3 seconds...")
    time.sleep(3)

    ser.write(b'START\n')
    time.sleep(0.5)
    while ser.in_waiting:
        ser.readline()

    last_vals = [0, 0, 0, 0]
    ADC_MAX   = 4095.0
    VREF      = 3.3

    def adc_to_v(val):
        return round((val / ADC_MAX) * VREF, 4)

    def draw_pad(current_idx, done, total, recs, swp, lv):
        if current_idx < len(GRID_POSITIONS):
            cx, cy = GRID_POSITIONS[current_idx]
        else:
            cx, cy = GRID_POSITIONS[-1]

        fig, axes = plt.subplots(1, 2, figsize=(14, 7),
            gridspec_kw={'width_ratios': [1.2, 1]})

        ax = axes[0]
        ax.set_xlim(-1.5, PAD_W + 1.5)
        ax.set_ylim(-1.5, PAD_H + 1.5)
        ax.set_aspect('equal')
        ax.invert_yaxis()
        ax.add_patch(mpatches.Rectangle(
            (0, 0), PAD_W, PAD_H,
            fill=True, facecolor='#F8FAFC',
            edgecolor='#0D1B4B', linewidth=2.5))

        for gx, gy in GRID_POSITIONS:
            ax.plot(gx, gy, 'o', markersize=4,
                color='#CBD5E1', zorder=2)

        completed = set()
        for r in recs:
            completed.add((r['x_cm'], r['y_cm']))
        for gx, gy in completed:
            ax.plot(gx, gy, 'o', markersize=7,
                color='#22C55E', alpha=0.9, zorder=3)

        ax.plot(cx, cy, '*', markersize=30,
            color='#EF4444', zorder=8,
            markeredgecolor='#991B1B',
            markeredgewidth=1.5)
        ax.annotate(
            f'  TAP HERE\n  ({cx:.1f}, {cy:.1f})',
            (cx, cy), xytext=(12, -20),
            textcoords='offset points',
            fontsize=10, fontweight='bold',
            color='#EF4444')

        for sx, sy, sl in [
            (0, 0, 'S1'), (PAD_W, 0, 'S2'),
            (0, PAD_H, 'S3'), (PAD_W, PAD_H, 'S4')
        ]:
            ax.plot(sx, sy, 's', markersize=14,
                color='#0D1B4B', zorder=7)
            ax.annotate(sl, (sx, sy),
                xytext=(6, -6),
                textcoords='offset points',
                fontsize=9, fontweight='bold',
                color='white')

        ax.set_title(
            f'SWEEP {swp}/{TOTAL_SWEEPS}  '
            f'Point {done+1} of {total}',
            fontsize=13, fontweight='bold',
            color='#0D1B4B')
        ax.set_xlabel('X (cm)', fontsize=11)
        ax.set_ylabel('Y (cm)', fontsize=11)
        ax.grid(alpha=0.1)

        ax2 = axes[1]
        ax2.axis('off')
        pct = done / total * 100

        ax2.text(0.5, 0.96,
            f'SWEEP {swp} / {TOTAL_SWEEPS}',
            ha='center', fontsize=14,
            fontweight='bold', color='#0D1B4B',
            transform=ax2.transAxes)
        ax2.text(0.5, 0.81, f'{done}',
            ha='center', fontsize=52,
            fontweight='bold', color='#0A7EA4',
            transform=ax2.transAxes)
        ax2.text(0.5, 0.70,
            f'of {total} — {pct:.0f}%',
            ha='center', fontsize=12,
            color='#64748B',
            transform=ax2.transAxes)

        ax2.add_patch(mpatches.FancyBboxPatch(
            (0.1, 0.62), 0.8, 0.04,
            boxstyle='round,pad=0.01',
            facecolor='#E2E8F0', edgecolor='none',
            transform=ax2.transAxes))
        fill_w = max(0.005, 0.8 * (done / total))
        ax2.add_patch(mpatches.FancyBboxPatch(
            (0.1, 0.62), fill_w, 0.04,
            boxstyle='round,pad=0.01',
            facecolor='#0A7EA4', edgecolor='none',
            transform=ax2.transAxes))

        ax2.text(0.5, 0.54,
            f'TAP AT: ({cx:.1f}, {cy:.1f}) cm',
            ha='center', fontsize=12,
            fontweight='bold', color='#EF4444',
            transform=ax2.transAxes,
            bbox=dict(boxstyle='round,pad=0.4',
                facecolor='#FEF2F2',
                edgecolor='#EF4444', linewidth=1.5))

        ax2.text(0.5, 0.46,
            'Last tap — ADC  |  Voltage',
            ha='center', fontsize=10,
            fontweight='bold', color='#0D1B4B',
            transform=ax2.transAxes)

        colors = ['#2196F3','#FF9800','#4CAF50','#9C27B0']
        labels = ['S1','S2','S3','S4']
        ypos   = [0.38, 0.29, 0.20, 0.11]
        mx     = max(lv) if max(lv) > 0 else 1

        for i, (lb, yp, col) in enumerate(
                zip(labels, ypos, colors)):
            v  = lv[i]
            vv = adc_to_v(v)
            bw = 0.55 * (v / mx)
            ax2.add_patch(mpatches.FancyBboxPatch(
                (0.15, yp-0.03), 0.55, 0.065,
                boxstyle='round,pad=0.01',
                facecolor='#F1F5F9', edgecolor='#CBD5E1',
                transform=ax2.transAxes))
            if bw > 0.005:
                ax2.add_patch(mpatches.FancyBboxPatch(
                    (0.15, yp-0.03), bw, 0.065,
                    boxstyle='round,pad=0.01',
                    facecolor=col, alpha=0.8,
                    edgecolor='none',
                    transform=ax2.transAxes))
            ax2.text(0.13, yp+0.003, lb,
                ha='right', va='center',
                fontsize=9, fontweight='bold', color=col,
                transform=ax2.transAxes)
            ax2.text(0.71, yp+0.003, f'{v:5d}',
                ha='left', va='center',
                fontsize=9, fontweight='bold', color=col,
                transform=ax2.transAxes)
            ax2.text(0.87, yp+0.003, f'{vv:.3f}V',
                ha='left', va='center',
                fontsize=9, color='#374151',
                transform=ax2.transAxes)

        plt.tight_layout(pad=2.0)
        plt.show()
        plt.close()

    try:
        while pts_done < TOTAL_PTS:
            current_idx = pts_done
            clear_output(wait=True)
            draw_pad(current_idx, pts_done,
                     TOTAL_PTS, records,
                     sweep_num, last_vals)

            timeout_start = time.time()
            got_data      = False

            while not got_data:
                if time.time() - timeout_start > 25:
                    cx, cy = GRID_POSITIONS[current_idx]
                    print(f"  Waiting at ({cx:.1f},{cy:.1f})")
                    print("  Tap FIRMLY with pen tip")
                    timeout_start = time.time()

                if not ser.in_waiting:
                    time.sleep(0.03)
                    continue

                try:
                    line = ser.readline().decode(
                        'utf-8', errors='ignore').strip()
                except:
                    continue

                if not line.startswith('DATA,'):
                    continue

                parts = line.split(',')
                if len(parts) < 11:
                    continue

                try:
                    s1 = int(parts[1])
                    s2 = int(parts[2])
                    s3 = int(parts[3])
                    s4 = int(parts[4])
                    n1 = float(parts[5])
                    n2 = float(parts[6])
                    n3 = float(parts[7])
                    n4 = float(parts[8])
                    tx, ty = GRID_POSITIONS[pts_done]
                except:
                    continue

                if max(s1, s2, s3, s4) < 15:
                    print(f"  [NOISE] max={max(s1,s2,s3,s4)} — tap harder")
                    continue

                last_vals = [s1, s2, s3, s4]
                v1 = adc_to_v(s1); v2 = adc_to_v(s2)
                v3 = adc_to_v(s3); v4 = adc_to_v(s4)

                records.append({
                    's1':s1,'s2':s2,'s3':s3,'s4':s4,
                    'v1':v1,'v2':v2,'v3':v3,'v4':v4,
                    'n1':n1,'n2':n2,'n3':n3,'n4':n4,
                    'x_cm':tx,'y_cm':ty,
                    'sweep':sweep_num,
                    'point_num':pts_done+1
                })

                pts_done += 1
                got_data  = True

                # AUTO-SAVE EVERY TAP
                pd.DataFrame(records).to_csv(
                    autosave_path, index=False)

                print(f"  [{pts_done:3d}/{TOTAL_PTS}] "
                      f"({tx:.1f},{ty:.1f}) "
                      f"S1={s1} S2={s2} S3={s3} S4={s4} "
                      f"max={max(s1,s2,s3,s4)}")

    except KeyboardInterrupt:
        print(f"\nStopped at {pts_done}. Saved to autosave.")

    df_sweep = pd.DataFrame(records)
    sweep_path = f'{SAVE_DIR}/sweep_{sweep_num}.csv'
    df_sweep.to_csv(sweep_path, index=False)

    if os.path.exists(autosave_path):
        os.remove(autosave_path)

    print(f"\n{'='*50}")
    print(f"  SWEEP {sweep_num} COMPLETE")
    print(f"  Points : {pts_done} / {TOTAL_PTS}")
    print(f"  File   : {sweep_path}")
    print(f"{'='*50}")

    if sweep_num < TOTAL_SWEEPS:
        print(f"Run Cell 3 again for Sweep {sweep_num+1}")
    else:
        print("All sweeps done. Run Cell 4.")
