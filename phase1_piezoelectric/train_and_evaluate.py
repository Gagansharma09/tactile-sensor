"""
train_and_evaluate.py
=====================
NIT Jalandhar Minor Project Phase-II 2025-26
Student   : Gagan Sharma (23113024)
Supervisor: Dr. Aviral Mishra

Trains Random Forest and XGBoost on collected piezoelectric
sensor data and saves models + full evaluation report.

Usage:
    python train_and_evaluate.py
    python train_and_evaluate.py --csv data/piezo_electric_4sensor_data.csv
"""

import os
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import joblib
import warnings
warnings.filterwarnings('ignore')

from sklearn.ensemble import RandomForestRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import xgboost as xgb

# ── CONFIG ──────────────────────────────────────────────────
PAD_W = 10.0
PAD_H = 14.0

def make_features(df):
    n1=df['n1'].values; n2=df['n2'].values
    n3=df['n3'].values; n4=df['n4'].values
    return np.column_stack([
        n1, n2, n3, n4,
        n1+n2+n3+n4,
        np.max(np.column_stack([n1,n2,n3,n4]), axis=1),
        n1/(n2+1e-6),
        n3/(n4+1e-6)
    ]).astype(np.float32)

def print_metrics(name, pred, truth):
    err = np.sqrt(np.sum((pred-truth)**2, axis=1))
    rmse_x = np.sqrt(mean_squared_error(truth[:,0], pred[:,0]))
    rmse_y = np.sqrt(mean_squared_error(truth[:,1], pred[:,1]))
    print(f"\n{'─'*52}")
    print(f"  {name}")
    print(f"{'─'*52}")
    print(f"  RMSE X          : {rmse_x*10:.2f} mm")
    print(f"  RMSE Y          : {rmse_y*10:.2f} mm")
    print(f"  Mean error      : {err.mean()*10:.2f} mm")
    print(f"  Median error    : {np.median(err)*10:.2f} mm")
    print(f"  Max error       : {err.max()*10:.2f} mm")
    print(f"  Std deviation   : {err.std()*10:.2f} mm")
    print(f"  90th percentile : {np.percentile(err,90)*10:.2f} mm")
    print(f"  95th percentile : {np.percentile(err,95)*10:.2f} mm")
    print(f"  % under 0.5cm   : {(err<0.5).mean()*100:.1f}%")
    print(f"  % under 1.0cm   : {(err<1.0).mean()*100:.1f}%")
    print(f"  % under 2.0cm   : {(err<2.0).mean()*100:.1f}%")
    print(f"  % under 3.0cm   : {(err<3.0).mean()*100:.1f}%")
    return err

def plot_results(name, pred, truth, err, out_dir):
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.suptitle(f'{name} — Localization Results', fontsize=13, fontweight='bold')

    ax = axes[0]
    ax.scatter(truth[:,0], pred[:,0], alpha=0.5, s=18, color='#2196F3', label='X')
    ax.scatter(truth[:,1], pred[:,1], alpha=0.5, s=18, color='#FF9800', marker='^', label='Y')
    lo = min(truth.min(), pred.min()) - 0.3
    hi = max(truth.max(), pred.max()) + 0.3
    ax.plot([lo,hi],[lo,hi],'r--',lw=1.5,label='Perfect')
    ax.set_xlabel('True (cm)'); ax.set_ylabel('Predicted (cm)')
    ax.set_title('True vs Predicted'); ax.legend(); ax.grid(alpha=0.3)

    ax = axes[1]
    sc = ax.scatter(truth[:,0], truth[:,1], c=err,
                    cmap='RdYlGn_r', s=55, vmin=0, vmax=np.percentile(err,95))
    ax.invert_yaxis()
    plt.colorbar(sc, ax=ax, label='Error (cm)')
    ax.add_patch(mpatches.Rectangle((0,0), PAD_W, PAD_H,
                 fill=False, edgecolor='black', lw=2))
    for sx,sy,sl in [(0,0,'S1'),(PAD_W,0,'S2'),(0,PAD_H,'S3'),(PAD_W,PAD_H,'S4')]:
        ax.plot(sx,sy,'ks',markersize=10)
        ax.annotate(sl,(sx,sy),xytext=(5,-5),textcoords='offset points',fontsize=9,fontweight='bold')
    ax.set_title('Error Map'); ax.set_xlabel('X (cm)'); ax.set_ylabel('Y (cm)')

    ax = axes[2]
    ax.hist(err, bins=30, color='#4CAF50', edgecolor='black', alpha=0.85)
    ax.axvline(err.mean(), color='red', lw=2, label=f'Mean={err.mean()*10:.1f}mm')
    ax.axvline(np.median(err), color='blue', lw=2, ls='--',
               label=f'Median={np.median(err)*10:.1f}mm')
    ax.axvline(np.percentile(err,90), color='orange', lw=2, ls=':',
               label=f'P90={np.percentile(err,90)*10:.1f}mm')
    ax.set_xlabel('Error (cm)'); ax.set_ylabel('Count')
    ax.set_title('Error Distribution'); ax.legend()

    plt.tight_layout()
    fname = os.path.join(out_dir, f'result_{name.replace(" ","_")}.png')
    plt.savefig(fname, dpi=120, bbox_inches='tight')
    plt.close()
    print(f"  Saved: {fname}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', default='data/piezo_electric_4sensor_data.csv')
    parser.add_argument('--out', default='results')
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    print(f"Loading: {args.csv}")
    df = pd.read_csv(args.csv)
    print(f"Rows: {len(df)}  |  Unique positions: {df.groupby(['x_cm','y_cm']).ngroups}")

    X = make_features(df)
    y = df[['x_cm','y_cm']].values.astype(np.float32)
    X_tr, X_val, y_tr, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"Train: {len(X_tr)}  |  Val: {len(X_val)}")

    # ── RANDOM FOREST ────────────────────────────────────────
    print("\nTraining Random Forest...")
    rf = MultiOutputRegressor(
        RandomForestRegressor(n_estimators=300, max_depth=20, n_jobs=-1, random_state=42))
    rf.fit(X_tr, y_tr)
    rf_pred = rf.predict(X_val)
    rf_err  = print_metrics('Random Forest', rf_pred, y_val)
    joblib.dump(rf, os.path.join(args.out, 'model_rf.pkl'))
    plot_results('Random Forest', rf_pred, y_val, rf_err, args.out)

    # ── XGBOOST ──────────────────────────────────────────────
    print("\nTraining XGBoost...")
    xgb_x  = xgb.XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.05,
                                n_jobs=-1, random_state=42, verbosity=0)
    xgb_ym = xgb.XGBRegressor(n_estimators=400, max_depth=6, learning_rate=0.05,
                                n_jobs=-1, random_state=42, verbosity=0)
    xgb_x.fit(X_tr, y_tr[:,0])
    xgb_ym.fit(X_tr, y_tr[:,1])
    xgb_pred = np.column_stack([xgb_x.predict(X_val), xgb_ym.predict(X_val)])
    xgb_err  = print_metrics('XGBoost', xgb_pred, y_val)
    joblib.dump((xgb_x, xgb_ym), os.path.join(args.out, 'model_xgb.pkl'))
    plot_results('XGBoost', xgb_pred, y_val, xgb_err, args.out)

    # ── FEATURE IMPORTANCE ───────────────────────────────────
    fi_x = rf.estimators_[0].feature_importances_
    fi_y = rf.estimators_[1].feature_importances_
    names = ['n1','n2','n3','n4','sum','max','ratio_12','ratio_34']
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    colors = ['#2196F3','#FF9800','#4CAF50','#9C27B0','#F44336','#00BCD4','#FF5722','#607D8B']
    for ax, imp, label in [(axes[0],fi_x,'X prediction'),(axes[1],fi_y,'Y prediction')]:
        bars = ax.bar(names, imp, color=colors, edgecolor='black', alpha=0.85)
        ax.set_title(f'Feature Importance — {label}', fontweight='bold')
        ax.set_ylabel('Importance'); ax.grid(axis='y', alpha=0.3)
        for bar, val in zip(bars, imp):
            ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.005,
                    f'{val:.3f}', ha='center', va='bottom', fontsize=8)
    plt.tight_layout()
    fi_path = os.path.join(args.out, 'feature_importance.png')
    plt.savefig(fi_path, dpi=120, bbox_inches='tight')
    plt.close()
    print(f"\n  Feature importance saved: {fi_path}")

    # ── SUMMARY ──────────────────────────────────────────────
    print(f"\n{'='*52}")
    print(f"  SUMMARY")
    print(f"{'='*52}")
    print(f"  {'Metric':<25} {'RF':>10} {'XGBoost':>10}")
    print(f"{'─'*52}")
    metrics = [
        ('RMSE X (mm)',
         f"{np.sqrt(mean_squared_error(y_val[:,0],rf_pred[:,0]))*10:.2f}",
         f"{np.sqrt(mean_squared_error(y_val[:,0],xgb_pred[:,0]))*10:.2f}"),
        ('RMSE Y (mm)',
         f"{np.sqrt(mean_squared_error(y_val[:,1],rf_pred[:,1]))*10:.2f}",
         f"{np.sqrt(mean_squared_error(y_val[:,1],xgb_pred[:,1]))*10:.2f}"),
        ('Mean error (mm)',   f"{rf_err.mean()*10:.2f}",       f"{xgb_err.mean()*10:.2f}"),
        ('Median error (mm)', f"{np.median(rf_err)*10:.2f}",   f"{np.median(xgb_err)*10:.2f}"),
        ('% under 1cm',       f"{(rf_err<1).mean()*100:.1f}%", f"{(xgb_err<1).mean()*100:.1f}%"),
        ('% under 2cm',       f"{(rf_err<2).mean()*100:.1f}%", f"{(xgb_err<2).mean()*100:.1f}%"),
    ]
    for m in metrics:
        print(f"  {m[0]:<25} {m[1]:>10} {m[2]:>10}")
    winner = 'Random Forest' if rf_err.mean() < xgb_err.mean() else 'XGBoost'
    print(f"\n  Best model: {winner}")
    print(f"  Models saved to: {args.out}/")
    print(f"{'='*52}")

if __name__ == '__main__':
    main()
