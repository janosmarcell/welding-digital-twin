#!/usr/bin/env python3
"""Figures of the data descriptor, computed from the released data only.
Usage: python3 paper1/paper1_figs.py <repository root> <output folder>"""
import sys, glob, os, json
import numpy as np, pandas as pd
from matplotlib.patches import FancyBboxPatch
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from style import *
from plyio import load_base

REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
EXP = f"{REPO}/datasets/welding_experiments_v1"
IMG = f"{REPO}/datasets/welding_seam_images_v1"
setup()

# ------------------------------------------------------------------ adatok
rows, segs = [], []
for f in sorted(glob.glob(f"{EXP}/g0*/*.csv")):
    g = os.path.basename(os.path.dirname(f)); sp = int(g.split("_")[1]); p = int(os.path.basename(f).split("_s")[1][:-4])
    d = pd.read_csv(f); t = d.SysTimeMsecs.values; ts = d.TorchSignal.values
    rows.append(dict(group=g, speed=sp, piece=p, idx=(p - 1) % 30 + 1, V=d.Voltage.iloc[0], I=d.Current.iloc[0], WFS=d.WireFeedSpeed.iloc[0],
                     rows=len(d), dur=(t[-1] - t[0]) / 1000))
    e = np.flatnonzero(np.diff(ts)) + 1
    if ts[0] == 1: e = np.r_[0, e]
    if len(e) % 2: e = np.r_[e, len(ts)]
    for k in range(0, len(e), 2):
        a, b = e[k], e[k + 1]; L = b - a; a2, b2 = a + int(.12 * L), b - int(.12 * L)
        xyz = d[["X", "Y", "Z"]].values[a:b]
        segs.append(dict(group=g, speed=sp, piece=p, seg=k // 2 + 1, dur=(t[b - 1] - t[a]) / 1000,
                         V_med=np.median(d.Voltage.values[a2:b2]),
                         I_med=np.median(d.Current.values[a2:b2]), WFS_med=np.median(d.WireFeedSpeed.values[a2:b2]),
                         path=float(np.linalg.norm(np.diff(xyz, axis=0), axis=1).sum()), V_set=d.Voltage.iloc[0], I_set=d.Current.iloc[0]))
P = pd.DataFrame(rows); S = pd.DataFrame(segs)
M = pd.read_csv(f"{IMG}/manifest.csv", encoding="utf-8-sig")
plys = {os.path.basename(f)[:-4]: ("mesh" if b"VCGLIB" in open(f, "rb").read(300) else "cloud") for f in glob.glob(f"{EXP}/g0*/*.ply")}
P.to_csv(f"{OUT}/_pieces.csv", index=False); S.to_csv(f"{OUT}/_seams.csv", index=False)

# ------------------------------------------------------------------ F1 adatlánc
fig, ax = plt.subplots(figsize=(W2, 3.1)); ax.set_axis_off(); ax.set_xlim(0, 100); ax.set_ylim(0, 46)


def box(x, y, w, h, title, sub, col=INK2, fc="#f4f4f2", fs=6.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.0", fc=fc, ec=col, lw=0.9))
    ax.text(x + w / 2, y + h - 1.4, title, ha="center", va="top", fontsize=7, fontweight="bold", color=INK)
    ax.text(x + w / 2, y + h - 5.0, sub, ha="center", va="top", fontsize=fs, color=INK2, linespacing=1.2)


def arrow(x0, y0, x1, y1, lab=None, dy=0.8):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, shrinkA=0, shrinkB=0))
    if lab: ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, lab, ha="center", va="bottom", fontsize=5.8, color=MUTED)


box(0.5, 35, 17, 10, "Robot", "Yaskawa AR1440\n+ MT-1-250S2D")
box(0.5, 23.5, 17, 10, "Power source", "Fronius TPS400i\n(web interface)")
box(0.5, 12, 17, 9, "Top-view camera", "per-seam panorama")
box(0.5, 0.5, 17, 10, "3D scanners", "HP SLS,\nRevopoint POP 2")
box(25, 35, 19, 10, "RobotComm", ".NET 7, HSE (UDP)\nTCP :9999 → RobotVis")
box(25, 23.5, 19, 10, "Selenium reader", "Firefox page poll:\nTorchSignal, U, I, WFS")
box(51, 25, 19, 19, "RobotVis", "Pandemonium\n(Godot fork)\nlive 3D view\nCSV log (11 columns)\ntimestamp: PC clock", col=C1, fc="#eaf2fb")
box(78, 35, 21, 10, "Process data", "150 CSV · 449 seams\n124 566 rows")
box(78, 12, 21, 9, "Top-view images", "462 panoramas")
box(78, 1, 21, 9, "3D surface", "9 meshes + 9 clouds")
arrow(17.5, 40, 25, 40, "Ethernet"); arrow(17.5, 28.5, 25, 28.5, "HTTPS")
arrow(44, 40, 51, 37); arrow(44, 28.5, 51, 31)
arrow(70, 36, 78, 40)
arrow(17.5, 16.5, 78, 16.5, "offline, after welding"); arrow(17.5, 5.5, 78, 5.5, "offline, after welding")
ax.plot([99.6, 100.6, 100.6, 99.6], [40, 40, 5.5, 5.5], color=MUTED, lw=0.7, clip_on=False)
ax.text(101.3, 22.75, "linked by\npiece ID\n+ seam no.", fontsize=5.8, color=MUTED, va="center", ha="left")
ax.set_title("Data acquisition chain and dataset modalities", pad=2)
save(fig, OUT, "P1_F1_acquisition_chain")

# ------------------------------------------------------------------ F2 paraméterterv
fig, axs = plt.subplots(1, 3, figsize=(W2, 2.0), sharex=True)
Q = P.groupby("idx")[["I", "V", "WFS"]].median().reset_index()
odd = P[(P.group == "g01_30") & (P.idx == 15)].iloc[0]
for ax, col, lab in zip(axs, ["I", "V", "WFS"], ["Set current [A]", "Set voltage [V]", "Set wire-feed speed [m/min]"]):
    ax.plot(Q.idx, Q[col], color=C1, lw=1.3, marker="o", ms=2.4)
    ax.set_ylabel(lab); ax.set_xlabel("Piece index within speed group")
    if abs(odd[col] - Q.loc[Q.idx == 15, col].iloc[0]) > 1e-6:
        plan = Q.loc[Q.idx == 15, col].iloc[0]
        ax.plot([15, 15], [plan, odd[col]], color=C2, lw=0.8, ls=":", zorder=1)
        ax.plot([15], [odd[col]], marker="o", ms=4, mfc="white", mec=C2, mew=1.2, lw=0, zorder=3)
        lo, hi = ax.get_ylim(); dy = -0.08 * (hi - lo)
        ax.annotate("g01_s15 (logged)", (15, odd[col]), (18.5, odd[col] + dy), fontsize=6.3, color=INK2, va="center",
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
for a, l in zip(axs, "abc"): panel(a, l)
fig.suptitle("Synergic parameter ramp, identical in all five travel-speed groups (30–70 cm/min) except g01_s15", x=0.01, ha="left", fontsize=8.5, fontweight="bold")
fig.tight_layout(); save(fig, OUT, "P1_F2_parameter_design")

# ------------------------------------------------------------------ F3 példa-darab
pid, g = 75, "g03_50"
d = pd.read_csv(f"{EXP}/{g}/g03_s75.csv"); t = (d.SysTimeMsecs - d.SysTimeMsecs[0]) / 1000
fig = plt.figure(figsize=(W2, 4.9)); gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 1.15], width_ratios=[1.25, 1], hspace=0.6, wspace=0.22)
axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0])]
axs[0].plot(t, d.Current, color=C1, lw=1); axs[0].set_ylabel("Current [A]")
axs[1].plot(t, d.Voltage, color=C2, lw=1); axs[1].set_ylabel("Voltage [V]")
for ax in axs:
    on = d.TorchSignal.values == 1
    ax.fill_between(t, 0, 1, where=on, transform=ax.get_xaxis_transform(), color="#e9e8e4", lw=0, zorder=0)
axs[1].set_xlabel("Time from log start [s]")
axs[0].text(0.99, 0.92, "shaded: TorchSignal = 1", transform=axs[0].transAxes, ha="right", fontsize=6.3, color=MUTED)
axp = fig.add_subplot(gs[2, 0])
z = d.Z.values; xx = d.X.values
axp.plot(t, d.X, color=INK2, lw=1); axp.set_ylabel("Robot X [mm]"); axp.set_xlabel("Time from log start [s]")
for i, ax in enumerate(axs + [axp]): panel(ax, "abc"[i])
axi = fig.add_subplot(gs[0:2, 1]); axi.set_axis_off()
ims = [np.asarray(Image.open(f"{IMG}/jpg/seam{pid}_{k}.jpg")) for k in (1, 2, 3)]
h = min(i.shape[0] for i in ims); stack = np.vstack([i[:h] for i in ims])
axi.imshow(stack); [axi.text(10, h * k + 60, f"seam {k + 1}", color="white", fontsize=6.5, fontweight="bold") for k in range(3)]
axi.set_title("Top-view panoramas", fontsize=7.5); panel(axi, "d")
ax3 = fig.add_subplot(gs[2, 1])
L, F, seams, ext = load_base(f"{EXP}/{g}/g03_s75.ply")
sel = (np.abs(L[:, 0]) < 30) & (np.abs(L[:, 1]) < 30) & (L[:, 2] > -0.5)
sc = ax3.scatter(L[sel, 0][::6], L[sel, 1][::6], c=L[sel, 2][::6], s=0.15, cmap="Blues", vmin=-0.2, vmax=2.2, rasterized=True)
ax3.set_aspect("equal"); ax3.set_xlabel("x [mm]"); ax3.set_ylabel("y [mm]"); ax3.grid(False)
cb = fig.colorbar(sc, ax=ax3, fraction=0.046, pad=0.03); cb.set_label("height [mm]", fontsize=6.5); cb.ax.tick_params(labelsize=6)
ax3.set_title("3D mesh (HP scanner), height above plate", fontsize=7.5, loc="left"); panel(ax3, "e")
fig.suptitle("Piece g03_s75 (50 cm/min, mid-ramp): process data, images and 3D surface", x=0.01, ha="left", fontsize=8.5, fontweight="bold")
save(fig, OUT, "P1_F3_example_piece")

# ------------------------------------------------------------------ F4 lefedettség
fig, ax = plt.subplots(figsize=(W2, 1.9))
groups = sorted(P.group.unique())
for gi, g in enumerate(groups):
    for i in range(1, 31):
        p = gi * 30 + i; key = f"{g[:3]}_s{p:02d}"
        y = 4 - gi
        pano = M[(M.darab_id == p) & M.varrat_sorszam.between(1, 3)].varrat_sorszam.nunique()
        ax.add_patch(plt.Rectangle((i - 0.45, y - 0.42), 0.9, 0.26, color=C1 if True else GRID, lw=0))  # CSV
        ax.add_patch(plt.Rectangle((i - 0.45, y - 0.13), 0.9, 0.26, color=C3 if pano == 3 else GRID, lw=0))
        kind = plys.get(key)
        if kind:
            ax.add_patch(plt.Rectangle((i - 0.45, y + 0.16), 0.9, 0.26, color=C2 if kind == "mesh" else "#f6b89c", lw=0))
ax.set_xlim(0.3, 30.7); ax.set_ylim(-0.6, 4.6)
ax.set_yticks(range(5)); ax.set_yticklabels([f"{s} cm/min" for s in SPEEDS[::-1]]); ax.set_xticks([1, 5, 10, 15, 20, 25, 30])
ax.set_xlabel("Piece index within speed group"); ax.grid(False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=C1, label="CSV (150/150)"), Patch(color=C3, label="3 panoramas (142/150)"), Patch(color=C2, label="3D mesh (9)"),
                   Patch(color="#f6b89c", label="3D point cloud (9)"), Patch(color=GRID, label="missing")], ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.32), fontsize=6.5)
ax.set_title("Modality coverage per piece (rows per group: CSV, panoramas, 3D)", pad=4)
save(fig, OUT, "P1_F4_coverage")

# ------------------------------------------------------------------ F5 naplófolytonosság
dts, gaps = [], []
for f in sorted(glob.glob(f"{EXP}/g0*/*.csv")):
    t = np.unique(pd.read_csv(f, usecols=["SysTimeMsecs"]).SysTimeMsecs.values); dd = np.diff(t); dts.append(dd); gaps.append((os.path.basename(f)[:-4], dd.max()))
dts = np.concatenate(dts)
fig, axs = plt.subplots(1, 2, figsize=(W2, 2.1), gridspec_kw=dict(width_ratios=[1.3, 1]))
bins = np.logspace(np.log10(max(dts.min(), 1)), np.log10(dts.max() * 1.1), 60)
axs[0].hist(dts, bins=bins, color=C1, lw=0); axs[0].set_xscale("log"); axs[0].set_yscale("log")
axs[0].axvline(np.median(dts), color=INK2, lw=0.8, ls="--"); axs[0].text(np.median(dts) / 1.6, axs[0].get_ylim()[1] * 0.3, f"median {np.median(dts):.0f} ms", ha="right", fontsize=6.5, color=INK2)
axs[0].set_xlabel("Interval between distinct log timestamps [ms]"); axs[0].set_ylabel("Count")
mg = np.array(sorted([g for _, g in gaps]))
axs[1].plot(np.arange(1, len(mg) + 1), mg, color=C1, marker="o", ms=2, lw=0)
axs[1].axhline(1000, color=MUTED, lw=0.7, ls=":"); axs[1].axhline(2000, color=MUTED, lw=0.7, ls=":")
axs[1].text(2, 2060, "2 s", fontsize=6.3, color=MUTED); axs[1].text(2, 1060, "1 s", fontsize=6.3, color=MUTED)
top = sorted(gaps, key=lambda x: -x[1])[:1][0]; axs[1].annotate(top[0], (len(mg), top[1]), (len(mg) - 60, top[1] - 250), fontsize=6.5, color=INK2, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
axs[1].set_xlabel("Logs, sorted"); axs[1].set_ylabel("Longest interval per log [ms]")
for a, l in zip(axs, "ab"): panel(a, l, dx=-48 if l == "b" else -34)
fig.suptitle(f"Logging continuity of the 150 runs: {(mg > 1000).sum()} logs contain a dropout > 1 s", x=0.01, ha="left", fontsize=8.5, fontweight="bold")
fig.tight_layout(); save(fig, OUT, "P1_F5_logging_continuity")

# ------------------------------------------------------------------ F6 varrat-statisztika
fig, axs = plt.subplots(1, 3, figsize=(W2, 2.2))
data = [S[S.speed == s].dur.values for s in SPEEDS]
bp = axs[0].boxplot(data, positions=range(5), widths=0.5, patch_artist=True, showfliers=True, flierprops=dict(ms=2, mec=MUTED))
for b, c in zip(bp["boxes"], SEQ): b.set_facecolor(c); b.set_edgecolor(INK2); b.set_linewidth(0.7)
for k in ("whiskers", "caps", "medians"): [l.set_color(INK2) or l.set_linewidth(0.7) for l in bp[k]]
xs = np.linspace(0, 4, 50); axs[0].plot(xs, 37 / (np.interp(xs, range(5), SPEEDS) * 10 / 60), color=C2, lw=1, ls="--", label="37 mm / v (nominal)")
axs[0].set_xticks(range(5)); axs[0].set_xticklabels(SPEEDS); axs[0].set_xlabel("Travel speed [cm/min]"); axs[0].set_ylabel("Arc-on duration [s]")
YMAX = 10.0; axs[0].set_ylim(2.5, YMAX)
for k, d in enumerate(data):  # outliers above the axis: marked at the top edge with their value
    for v in d[d > YMAX]:
        axs[0].annotate(f"{v:.1f} s", (k, YMAX), (k + 0.15, YMAX - 0.55), fontsize=6, color=INK2, ha="left", va="center",
                        arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=0.6, mutation_scale=6))
axs[0].legend(loc="lower left")
for ax, a, b, lab in [(axs[1], "I_set", "I_med", "current [A]"), (axs[2], "V_set", "V_med", "voltage [V]")]:
    ax.scatter(S[a], S[b], s=3, color=C1, alpha=0.6, lw=0)
    lo, hi = min(S[a].min(), S[b].min()), max(S[a].max(), S[b].max()); ax.plot([lo, hi], [lo, hi], color=MUTED, lw=0.7, ls=":")
    ax.set_xlabel(f"Set {lab}"); ax.set_ylabel(f"Measured median {lab}")
for a, l in zip(axs, "abc"): panel(a, l, dx=-34 if l == "a" else -46)
fig.suptitle(f"Seam-level statistics ({len(S)} arc-on segments)", x=0.01, ha="left", fontsize=8.5, fontweight="bold")
fig.tight_layout(); save(fig, OUT, "P1_F6_seam_statistics")

# ------------------------------------------------------------------ F7 leképezés-ellenőrzés
S["piece"] = S.piece.astype(int)
J0 = M[M.aram_A.notna() & (M.darab_id <= 150)]
J = J0.merge(S, left_on=["darab_id", "varrat_sorszam"], right_on=["piece", "seg"])
r0 = np.corrcoef(J.aram_A, J.I_med)[0, 1]
shifts = [-5, -2, -1, 0, 1, 2, 5]; rs = []
for k in shifts:
    K = J0.assign(p2=J0.darab_id + k).merge(S, left_on=["p2", "varrat_sorszam"], right_on=["piece", "seg"])
    rs.append(np.corrcoef(K.aram_A, K.I_med)[0, 1])
fig, axs = plt.subplots(1, 2, figsize=(W2, 2.2), gridspec_kw=dict(width_ratios=[1, 1.1]))
axs[0].scatter(J.aram_A, J.I_med, s=6, color=C1, lw=0); axs[0].plot([40, 220], [40, 220], color=MUTED, lw=0.7, ls=":")
axs[0].set_xlabel("Set current in image metadata [A]"); axs[0].set_ylabel("CSV median current [A]")
axs[0].text(0.04, 0.92, f"n = {len(J)} seams\nr = {r0:.3f}", transform=axs[0].transAxes, fontsize=7, va="top")
bars = axs[1].bar(range(len(shifts)), rs, color=[C1 if k == 0 else "#c9c8c3" for k in shifts], width=0.6)
axs[1].set_xticks(range(len(shifts))); axs[1].set_xticklabels([f"{k:+d}" if k else "0" for k in shifts]); axs[1].set_ylim(min(0, min(rs)) - 0.05, 1.05)
for i, r in enumerate(rs): axs[1].text(i, r + 0.02, f"{r:.2f}", ha="center", fontsize=6.3, color=INK2)
axs[1].set_xlabel("Piece-ID shift applied to the images"); axs[1].set_ylabel("Pearson r")
for a, l in zip(axs, "ab"): panel(a, l)
fig.suptitle("Independent check of the image–CSV identity mapping", x=0.01, ha="left", fontsize=8.5, fontweight="bold")
fig.tight_layout(); save(fig, OUT, "P1_F7_mapping_check")
json.dump(dict(r0=r0, shifts=dict(zip(map(str, shifts), rs)), n=len(J), segs=len(S), logs_gt1s=int((mg > 1000).sum()), median_dt=float(np.median(dts))), open(f"{OUT}/_numbers.json", "w"), indent=1)
print("kész")
