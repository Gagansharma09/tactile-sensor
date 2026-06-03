"""
live_predict.py
===============
NIT Jalandhar Minor Project Phase-II 2025-26
Student   : Gagan Sharma (23113024)
Supervisor: Dr. Aviral Mishra

Live real-time prediction using saved Random Forest model.
Connects to ESP32, reads tap events, predicts (X, Y) location,
displays red dot on pad in Jupyter.

Usage (in Jupyter cell):
    %run live_predict.py
    or paste and run
"""

import serial
import time
import numpy as np
import joblib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from IPython.display import clear_output
import warnings
warnings.filterwarnings('ignore')

PORT     = '/dev/cu.usbserial-0001'   # Mac — change to COM5 for Windows
BAUD     = 115200
PAD_W    = 10.0
PAD_H    = 14.0
MODEL    = 'results/model_rf.pkl'

X_VALS = np.linspace(0, PAD_W, 9)
Y_VALS = np.linspace(0, PAD_H, 13)

def make_features(n1, n2, n3, n4):
    return np.array([[
        n1, n2, n3, n4,
        n1+n2+n3+n4,
        max(n1,n2,n3,n4),
        n1/(n2+1e-6),
        n3/(n4+1e-6)
    ]], dtype=np.float32)

def draw_pad(px, py, s1, s2, s3, s4, history):
    fig, axes = plt.subplots(1, 2, figsize=(13, 8),
                             gridspec_kw={'width_ratios':[1.2,1]})
    ax = axes[0]
    ax.set_xlim(-0.8, PAD_W+0.8)
    ax.set_ylim(-0.8, PAD_H+0.8)
    ax.set_aspect('equal'); ax.invert_yaxis()
    ax.add_patch(mpatches.Rectangle((0,0), PAD_W, PAD_H,
        fill=True, facecolor='#F0F4F8', edgecolor='black', lw=2.5))
    for x in X_VALS: ax.axvline(x, color='#DDDDDD', lw=0.6, ls='--')
    for y in Y_VALS: ax.axhline(y, color='#DDDDDD', lw=0.6, ls='--')
    for i, (hx, hy) in enumerate(history[-5:]):
        ax.plot(hx, hy, 'o', markersize=10, color='#2196F3', alpha=0.15+0.12*i)
    ax.plot(px, py, 'o', markersize=26, color='#FF2200',
            markeredgecolor='#880000', markeredgewidth=2.5, zorder=10)
    ax.annotate(f'({px:.1f},{py:.1f})', (px,py), ha='center', va='center',
                fontsize=8, fontweight='bold', color='white', zorder=11)
    for sx,sy,sl in [(0,0,'S1'),(PAD_W,0,'S2'),(0,PAD_H,'S3'),(PAD_W,PAD_H,'S4')]:
        ax.plot(sx, sy, 's', markersize=13, color='#222222', zorder=9)
        ax.annotate(sl,(sx,sy),xytext=(7,-7),textcoords='offset points',
                    fontsize=9,fontweight='bold',color='#222222')
    ax.set_title(f'PREDICTED LOCATION\nX = {px:.2f} cm     Y = {py:.2f} cm',
                 fontsize=13, fontweight='bold', color='#CC0000', pad=10)
    ax.set_xlabel('X — Width (cm)', fontsize=10)
    ax.set_ylabel('Y — Length (cm)', fontsize=10)

    ax2 = axes[1]; ax2.axis('off')
    ax2.text(0.5,0.97,'Sensor Peak Values',ha='center',va='top',fontsize=13,
             fontweight='bold',transform=ax2.transAxes)
    peaks=[s1,s2,s3,s4]
    s_names=['S1  top-left','S2  top-right','S3  bot-left','S4  bot-right']
    colors=['#2196F3','#FF9800','#4CAF50','#9C27B0']
    y_pos=[0.78,0.63,0.48,0.33]
    max_peak = max(peaks) if max(peaks) > 0 else 1
    for i,(name,yp,col) in enumerate(zip(s_names,y_pos,colors)):
        bg = mpatches.FancyBboxPatch((0.18,yp-0.04),0.60,0.09,
            boxstyle='round,pad=0.01',facecolor='#EEEEEE',
            edgecolor='#CCCCCC',transform=ax2.transAxes)
        ax2.add_patch(bg)
        bar_len = 0.60*peaks[i]/max_peak
        fill = mpatches.FancyBboxPatch((0.18,yp-0.04),bar_len,0.09,
            boxstyle='round,pad=0.01',facecolor=col,alpha=0.85,transform=ax2.transAxes)
        ax2.add_patch(fill)
        ax2.text(0.14,yp,name,ha='right',va='center',fontsize=9,transform=ax2.transAxes)
        ax2.text(0.80,yp,str(peaks[i]),ha='left',va='center',
                 fontsize=9,fontweight='bold',transform=ax2.transAxes)
    ax2.text(0.5,0.16,f'X = {px:.2f} cm\nY = {py:.2f} cm',
             ha='center',va='center',fontsize=14,fontweight='bold',
             transform=ax2.transAxes,
             bbox=dict(boxstyle='round,pad=0.5',facecolor='#FFEBEE',
                       edgecolor='#CC0000',linewidth=2))
    ax2.text(0.5,0.04,f'Total predictions: {len(history)}',
             ha='center',va='bottom',fontsize=10,color='#666666',transform=ax2.transAxes)
    plt.tight_layout(pad=1.5)
    plt.show(); plt.close()

# ── MAIN ────────────────────────────────────────────────────
print(f"Loading model: {MODEL}")
rf = joblib.load(MODEL)
print("Model loaded — Random Forest")
print(f"Connecting to {PORT}...")

ser = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(2.5)
while ser.in_waiting: ser.readline()
ser.write(b'START\n')
time.sleep(0.3)
while ser.in_waiting: ser.readline()

print("Ready — tap anywhere on the pad!")
print("Ctrl+C to stop\n")

history = []
try:
    while True:
        try:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
        except Exception:
            continue
        if not line.startswith('DATA,'): continue
        parts = line.split(',')
        if len(parts) < 12: continue
        try:
            s1=int(parts[1]); s2=int(parts[2])
            s3=int(parts[3]); s4=int(parts[4])
            n1=float(parts[5]); n2=float(parts[6])
            n3=float(parts[7]); n4=float(parts[8])
        except Exception:
            continue
        feat = make_features(n1, n2, n3, n4)
        pred = rf.predict(feat)[0]
        px = float(np.clip(pred[0], 0, PAD_W))
        py = float(np.clip(pred[1], 0, PAD_H))
        history.append((px, py))
        clear_output(wait=True)
        draw_pad(px, py, s1, s2, s3, s4, history)
        print(f"S1={s1:4d}  S2={s2:4d}  S3={s3:4d}  S4={s4:4d}")
        print(f"Predicted → X={px:.2f}cm  Y={py:.2f}cm")
except KeyboardInterrupt:
    print(f"\nStopped. Total predictions: {len(history)}")
finally:
    ser.close()
    print("Disconnected.")
