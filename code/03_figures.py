"""03_figures.py - every figure in the repository, rebuilt from the data.

Reads   data/acea_panel_monthly.csv                    (ACEA, 12 countries x 48 months)
        data/munich/munich_yearly_by_group.csv         (from 01_munich_accidents.R)
        data/munich/munich_car_pedestrian_by_light.csv
        data/munich/munich_accidents.csv
        output/tables/did_estimates.csv                (from 02_did_analysis.R, optional)
Writes  output/figures/*.png, output/tables/screening_scorecard.csv, output/tables/key_numbers.json

Run from the repository root:   python code/03_figures.py

Chart rules used throughout
  * the title states the finding, the subtitle says what is plotted
  * one colour system: Germany is always blue; comparison countries are coloured by role
  * direct labels instead of legends wherever possible; a source line under every chart
  * left-out periods are shaded, never deleted, so the reader sees what was excluded
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
DATA, FIG, TAB = ROOT / "data", ROOT / "output" / "figures", ROOT / "output" / "tables"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)

# ---- style -------------------------------------------------------------------
BLUE, BLUE_L, BLUE_XL = "#2a78d6", "#86b6ef", "#dbe8f8"
ORANGE, GREEN, AMBER, GREY = "#eb6834", "#1baf7a", "#d99400", "#9b9a96"
GREY_L, BAND, BAND_L = "#cfcec9", "#ecebe6", "#f4f3ef"
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
SURFACE = "#ffffff"
ROLE_COLOR = {"Main": ORANGE, "Robustness": GREEN, "Extended pool": AMBER, "Excluded": GREY}

fams = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in ["Segoe UI", "Inter", "Helvetica Neue", "Arial", "DejaVu Sans"] if f in fams), "sans-serif")
plt.rcParams.update({
    "font.family": FONT, "font.size": 10, "axes.edgecolor": GREY_L, "axes.linewidth": 0.8,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.labelsize": 9.5,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#ebeae6", "grid.linewidth": 0.8,
    "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "xtick.major.size": 0, "ytick.major.size": 0, "legend.frameon": False, "axes.unicode_minus": True,
})
D = pd.Timestamp
PRE, TRANS, POST, EXT = (D("2022-01-01"), D("2022-10-31")), (D("2022-11-01"), D("2023-12-31")), \
    (D("2024-01-01"), D("2024-12-31")), (D("2025-01-01"), D("2025-12-31"))
SRC_ACEA = "Source: ACEA monthly new-car registration press releases (2023, 2025 editions); own calculation."
SRC_UA = "Source: Unfallatlas, Statistische Ämter des Bundes und der Länder (2016–2025); own calculation."


def minus(x: float, fmt: str = "{:.1f}") -> str:
    """Format with a true minus sign."""
    return fmt.format(x).replace("-", "−")


def frame(fig, title, subtitle, source, top=0.83, bottom=0.11, left=0.075, right=0.97, hspace=None):
    fig.subplots_adjust(top=top, bottom=bottom, left=left, right=right, hspace=hspace)
    h = fig.get_size_inches()[1]
    fig.text(0.012, 1 - 0.30 / h, title, fontsize=15, fontweight="bold", color=INK, va="top")
    fig.text(0.012, 1 - 0.62 / h, subtitle, fontsize=10.5, color=INK2, va="top")
    fig.text(0.012, 0.14 / h, source, fontsize=8, color=MUTED, va="bottom")


def save(fig, name):
    fig.savefig(FIG / name, dpi=200)
    plt.close(fig)
    print("  wrote", name)


def phase_bands(ax, labels_at=None, fs=8.5):
    ax.axvspan(*TRANS, color=BAND, lw=0, zorder=0)
    ax.axvspan(EXT[0], EXT[1] + pd.Timedelta(days=20), color=BAND_L, lw=0, zorder=0)
    if labels_at is not None:
        for (a, b), lab in [(PRE, "PRE\nfull grant"), (TRANS, "TRANSITION\nleft out"),
                            (POST, "POST\nno grant"), (EXT, "2025\nextension")]:
            ax.text(a + (b - a) / 2, labels_at, lab, ha="center", va="top", fontsize=fs, color=INK2,
                    linespacing=1.15, fontweight="semibold")


def year_axis(ax, years=range(2022, 2027)):
    ax.set_xticks([D(f"{y}-01-01") for y in years])
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid(axis="x", visible=False)


# ---- data --------------------------------------------------------------------
raw = pd.read_csv(DATA / "acea_panel_monthly.csv")
raw["date"] = pd.to_datetime(raw["month"] + "-01")
raw["share"] = 100 * raw["bev"] / raw["total"]
W = raw.pivot(index="date", columns="country", values="share")
de, at = W["Germany"], W["Austria"]
gap = de - at
pre_m, post_m, ext_m = (gap[a:b].mean() for a, b in (PRE, POST, EXT))

ROLES = {"Austria": "Main", "Netherlands": "Robustness", "Spain": "Robustness", "Finland": "Robustness",
         "Portugal": "Robustness", "Czechia": "Robustness", "France": "Extended pool", "Italy": "Extended pool",
         "Belgium": "Extended pool", "Denmark": "Excluded", "Ireland": "Excluded"}

# ---- Figure 1: Germany, grant steps and the buying rushes ---------------------
print("Figure 1")
fig, (ax, gx) = plt.subplots(2, 1, figsize=(11, 6.6), sharex=True, gridspec_kw={"height_ratios": [3.2, 1]})
frame(fig, "Germans rushed to buy before every grant cut, then BEV demand slumped",
      "BEV share of new passenger cars in Germany, monthly (top) and the maximum purchase grant for a BEV (bottom)",
      SRC_ACEA + " Grant amounts: Bundesregierung, electrive, ÖAMTC.", hspace=0.12)
phase_bands(ax, labels_at=46.5)
ax.plot(de.index, de.values, color=BLUE, lw=2.4, zorder=3)
ax.scatter(de.index, de.values, s=16, color=BLUE, edgecolor=SURFACE, lw=0.8, zorder=4)
for i, (x, lab) in enumerate([(D("2023-01-01"), "grant cut, PHEVs out"), (D("2023-09-01"), "companies excluded"),
                              (D("2023-12-17"), "programme ends")]):
    for a in (ax, gx):
        a.axvline(x, color=INK2, lw=0.9, ls=(0, (3, 3)), zorder=2)
for d_, txt, xt, yt, ha in [("2022-12-01", "Dec 2022: 33.2%\nrush before the cut", "2022-08-20", 31, "right"),
                            ("2023-08-01", "Aug 2023: 31.7%\nrush before companies\nlose the grant", "2023-10-10", 35, "left"),
                            ("2024-01-01", "Jan 2024: 10.5%\nfirst month without a grant", "2024-03-01", 5, "left")]:
    ax.annotate(txt, (D(d_), de[D(d_)]), xytext=(D(xt), yt), ha=ha, va="center", fontsize=8.8, color=INK,
                fontweight="semibold", linespacing=1.15, zorder=7, bbox=dict(fc=BAND, ec="none", pad=1)
                if d_ == "2023-08-01" else None,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8, shrinkA=3, shrinkB=4))
ax.set_ylim(0, 48)
ax.set_ylabel("BEV share (%)")
ax.yaxis.set_major_formatter(lambda v, p: f"{v:.0f}%")
# grant strip (federal + manufacturer share, BEV below 40,000 euros net list price)
de_grant = [(D("2022-01-01"), 9000), (D("2023-01-01"), 6750), (D("2023-12-17"), 0), (D("2026-01-01"), 0)]
at_grant = [(D("2022-01-01"), 5000), (D("2025-02-07"), 0), (D("2026-01-01"), 0)]
for g_, c, lab, yoff in [(de_grant, BLUE, "Germany", 0), (at_grant, ORANGE, "Austria (private buyers)", 0)]:
    xs, ys = zip(*g_)
    gx.step(xs, ys, where="post", color=c, lw=2.2)
gx.text(D("2022-01-20"), 9000 + 500, "Germany  €9,000", color=BLUE, fontsize=8.8, fontweight="semibold", va="bottom")
gx.text(D("2023-01-20"), 6750 + 500, "€6,750", color=BLUE, fontsize=8.8, fontweight="semibold", va="bottom")
gx.text(D("2024-01-20"), 5000 + 500, "Austria  €5,000 (unchanged until Feb 2025)", color=ORANGE, fontsize=8.8,
        fontweight="semibold", va="bottom")
gx.text(D("2025-03-01"), 600, "€0", color=INK2, fontsize=8.8, va="bottom")
gx.set_ylim(-300, 12500)
gx.set_yticks([0, 5000, 10000])
gx.yaxis.set_major_formatter(lambda v, p: f"€{v/1000:.0f}k")
gx.set_ylabel("max. grant")
phase_bands(gx)
for i, x in enumerate([D("2023-01-01"), D("2023-09-01"), D("2023-12-17")], 1):
    ax.text(x, -2.2, f"{i}", ha="center", va="top", fontsize=8.5, color=SURFACE, fontweight="bold",
            bbox=dict(boxstyle="circle,pad=0.25", fc=INK2, ec="none"), zorder=6, clip_on=False)
year_axis(gx)
save(fig, "fig1_germany_grant.png")

# ---- Figure 2: Germany vs Austria -----------------------------------------------
print("Figure 2")
fig, ax = plt.subplots(figsize=(11, 5.6))
frame(fig, "Germany and Austria moved in lockstep under the grant, then Germany fell behind",
      "BEV share of new passenger cars, monthly, 2022–2025",
      SRC_ACEA)
phase_bands(ax, labels_at=39.5)
ax.plot(at.index, at.values, color=ORANGE, lw=2.2, zorder=3)
ax.plot(de.index, de.values, color=BLUE, lw=2.4, zorder=4)
ax.text(de.index[-1] + pd.Timedelta(days=22), de.iloc[-1] + 0.9, "Germany", color=BLUE, fontweight="bold", va="center")
ax.text(at.index[-1] + pd.Timedelta(days=22), at.iloc[-1] - 0.9, "Austria", color=ORANGE, fontweight="bold", va="center")
for s_, c in [(de, BLUE), (at, ORANGE)]:
    for (a, b) in (PRE, POST):
        m = s_[a:b].mean()
        ax.plot([a, b], [m, m], color=c, lw=1.2, ls=(0, (4, 2)), alpha=0.9, zorder=2)
ax.text(D("2022-01-08"), 4.0, f"Jan–Oct 2022 average\nGermany {de[PRE[0]:PRE[1]].mean():.2f}%  ·  "
        f"Austria {at[PRE[0]:PRE[1]].mean():.2f}%", fontsize=9, color=INK, va="bottom")
ax.text(D("2024-01-08"), 4.0, f"2024 average\nGermany {de[POST[0]:POST[1]].mean():.2f}%  ·  "
        f"Austria {at[POST[0]:POST[1]].mean():.2f}%", fontsize=9, color=INK, va="bottom")
ax.set_ylim(0, 40)
ax.set_xlim(D("2021-12-10"), D("2026-03-15"))
ax.yaxis.set_major_formatter(lambda v, p: f"{v:.0f}%")
year_axis(ax)
save(fig, "fig2_germany_vs_austria.png")

# ---- Figure 3: the gap = difference-in-differences, visually ----------------------
print("Figure 3")
fig, ax = plt.subplots(figsize=(11, 5.6))
frame(fig, f"Once the grant ended, Germany's BEV share fell {abs(post_m - pre_m):.1f} pp behind Austria",
      "Monthly gap in BEV share, Germany minus Austria (percentage points), with period averages",
      SRC_ACEA + " Transition months are shown but not used in the estimate.")
phase_bands(ax, labels_at=11.4)
ax.axhline(0, color=INK2, lw=0.9, zorder=1)
used = gap[(gap.index <= PRE[1]) | (gap.index >= POST[0])]
cols = np.where(gap.values < 0, BLUE, BLUE_L)
ax.bar(gap.index, gap.values, width=20, color=[BLUE_XL if TRANS[0] <= d <= TRANS[1] else c
                                               for d, c in zip(gap.index, cols)], zorder=2)
for (a, b), m, lab in [(PRE, pre_m, "pre"), (POST, post_m, "2024"), (EXT, ext_m, "2025")]:
    ax.plot([a, b], [m, m], color=INK, lw=2.4, zorder=4, solid_capstyle="butt")
    above = lab == "pre"
    ax.text(a + (b - a) / 2, m + 2.6 if above else m - 2.6, f"{lab} average  {minus(m, '{:+.2f}')}",
            ha="center", va="bottom" if above else "top", fontsize=9.5, fontweight="bold", color=INK,
            bbox=dict(fc=SURFACE, ec="none", pad=2, alpha=0.9), zorder=5)
ax.plot([PRE[1], POST[0]], [pre_m, pre_m], color=INK, lw=1, ls=(0, (2, 2)), zorder=3)
ax.plot([POST[0] - pd.Timedelta(days=12)] * 2, [pre_m - 0.15, post_m + 0.35], color=ORANGE, lw=2.4, zorder=6)
ax.scatter([POST[0] - pd.Timedelta(days=12)], [post_m + 0.25], marker="v", s=70, color=ORANGE, zorder=6)
ax.text(POST[0] - pd.Timedelta(days=30), (pre_m + post_m) / 2, f"DiD estimate\n{minus(post_m - pre_m, '{:.2f}')} pp",
        color=ORANGE, fontsize=11.5, fontweight="bold", va="center", ha="right",
        bbox=dict(fc=SURFACE, ec="none", pad=2, alpha=0.9), zorder=7)
ax.set_ylim(-12.5, 12.5)
ax.set_ylabel("Germany − Austria (pp)")
year_axis(ax)
save(fig, "fig3_gap_did.png")

# ---- Figure 4: small multiples of all candidate countries -------------------------
print("Figure 4")
order = list(ROLES)
fig, axes = plt.subplots(3, 4, figsize=(12, 8.2), sharex=True, sharey=True)
frame(fig, "Why Austria? Most candidate countries either diverged early or changed their own policy",
      "BEV share of new cars: Germany (blue) vs each candidate comparison country, 2022–2025",
      SRC_ACEA + " Gap and correlation computed for Jan–Oct 2022.", top=0.86, bottom=0.07, left=0.05, hspace=0.42)
for ax, cn in zip(axes.flat, order):
    role = ROLES[cn]
    c = ROLE_COLOR[role]
    ax.axvspan(*TRANS, color=BAND, lw=0, zorder=0)
    ax.plot(W.index, W[cn].values, color=c, lw=1.9, zorder=3)
    ax.plot(de.index, de.values, color=BLUE, lw=1.4, zorder=4, alpha=0.95)
    g = (de - W[cn])[PRE[0]:PRE[1]]
    r = de[PRE[0]:PRE[1]].corr(W[cn][PRE[0]:PRE[1]])
    ax.set_title(cn, loc="left", fontsize=11, fontweight="bold", color=INK, pad=14)
    ax.text(0, 1.015, role.upper(), transform=ax.transAxes, fontsize=7.5, color=c, fontweight="bold", va="bottom")
    gm = 0.0 if abs(g.mean()) < 0.05 else g.mean()
    ax.text(0.03, 0.96, f"gap {minus(gm, '{:+.1f}').replace('+0.0', '0.0')} pp\nr = {r:.2f}", transform=ax.transAxes, fontsize=8,
            color=INK2, va="top", linespacing=1.2)
    ax.set_ylim(0, 85)
    ax.set_yticks([0, 25, 50, 75])
    ax.yaxis.set_major_formatter(lambda v, p: f"{v:.0f}%")
    year_axis(ax, (2022, 2024))
    if cn == "Austria":
        for s in ax.spines.values():
            s.set_visible(True); s.set_color(ORANGE); s.set_linewidth(1.6)
key = axes.flat[-1]
key.axis("off")
key.plot([0.05, 0.22], [0.78, 0.78], color=BLUE, lw=2, transform=key.transAxes)
key.text(0.27, 0.78, "Germany", va="center", fontsize=9.5, transform=key.transAxes)
for i, (role, c) in enumerate(ROLE_COLOR.items()):
    y = 0.62 - i * 0.12
    key.plot([0.05, 0.22], [y, y], color=c, lw=2, transform=key.transAxes)
    key.text(0.27, y, role, va="center", fontsize=9.5, transform=key.transAxes)
key.add_patch(plt.Rectangle((0.05, 0.08), 0.17, 0.07, color=BAND, transform=key.transAxes))
key.text(0.27, 0.115, "transition (left out)", va="center", fontsize=9.5, transform=key.transAxes)
save(fig, "fig4_candidate_countries.png")

# ---- Figure 5: screening scorecard ------------------------------------------------
print("Figure 5")
rows = []
t = np.arange(10)
for cn in order:
    g = (de - W[cn])[PRE[0]:PRE[1]].values
    rows.append(dict(country=cn, role=ROLES[cn], mean_share=W[cn][PRE[0]:PRE[1]].mean(), mean_gap=g.mean(),
                     sd_gap=g.std(ddof=1), trend_gap=np.polyfit(t, g, 1)[0],
                     corr=np.corrcoef(de[PRE[0]:PRE[1]], W[cn][PRE[0]:PRE[1]])[0, 1]))
sc = pd.DataFrame(rows)
sc.round(3).to_csv(TAB / "screening_scorecard.csv", index=False)
metrics = [("mean_gap", "Level: mean gap (pp)", 0, "{:+.1f}"), ("sd_gap", "Stability: SD of gap (pp)", 0, "{:.1f}"),
           ("trend_gap", "Trend of gap (pp / month)", 0, "{:+.2f}"), ("corr", "Co-movement: correlation", 1, "{:.2f}")]
fig, axes = plt.subplots(1, 4, figsize=(12, 6.4), sharey=True)
frame(fig, "Austria is the only candidate with no level gap and no trend before the cuts",
      "Fit of each candidate country with Germany, Jan–Oct 2022 · the vertical line marks a perfect match",
      SRC_ACEA + " Gap = Germany minus the country.", top=0.80, bottom=0.15, left=0.10)
y = np.arange(len(sc))[::-1]
for ax, (col, lab, ideal, fmt) in zip(axes, metrics):
    ax.axhspan(y[0] - 0.45, y[0] + 0.45, color="#fdeee7", lw=0, zorder=0)
    ax.axvline(ideal, color=INK2, lw=1.1, zorder=1)
    for yi, (_, r) in zip(y, sc.iterrows()):
        c = ROLE_COLOR[r.role]
        ax.plot([ideal, r[col]], [yi, yi], color=c, lw=2.2, zorder=2, solid_capstyle="butt")
        ax.scatter(r[col], yi, s=55, color=c, edgecolor=SURFACE, lw=1.2, zorder=3)
        off = 1 if r[col] >= ideal else -1
        span = sc[col].abs().max()
        val = 0.0 if abs(r[col]) < 0.05 and col == "mean_gap" else r[col]
        ax.text(r[col] + off * 0.06 * span, yi, minus(val, fmt).replace("+0.0", "0.0"), va="center", ha="left" if off > 0 else "right",
                fontsize=8.5, color=INK2)
    ax.set_title(lab, loc="left", fontsize=10.5, fontweight="bold", color=INK)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    lo, hi = ax.get_xlim()
    pad = 0.18 * (hi - lo)
    ax.set_xlim(lo - pad, hi + pad)
    ax.xaxis.set_major_formatter(lambda v, p: minus(v, "{:g}"))
axes[0].set_yticks(y)
axes[0].set_yticklabels(sc.country, fontsize=10)
for tl, (_, r) in zip(axes[0].get_yticklabels(), sc.iterrows()):
    tl.set_color(ROLE_COLOR[r.role] if r.role != "Excluded" else MUTED)
    tl.set_fontweight("bold" if r.role == "Main" else "normal")
for i, (role, c) in enumerate(ROLE_COLOR.items()):
    fig.text(0.10 + i * 0.13, 0.065, "●  " + role, color=c, fontsize=10, fontweight="semibold")
save(fig, "fig5_screening_scorecard.png")

# ---- Figure 6: Munich - indexed groups and darkness share --------------------------
print("Figure 6")
yr = pd.read_csv(DATA / "munich" / "munich_yearly_by_group.csv")
base = yr[yr.year.between(2016, 2019)].groupby("group").accidents.mean()
yr["index"] = 100 * yr.accidents / yr.group.map(base)
pl = pd.read_csv(DATA / "munich" / "munich_car_pedestrian_by_light.csv")
w = pl.pivot(index="year", columns="light", values="accidents")
n = w.sum(axis=1)
k = w["twilight or darkness"]
p = k / n
z = 1.96
centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
dark_avg = 100 * k.sum() / n.sum()

fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 9.2), gridspec_kw={"height_ratios": [1.15, 1]})
frame(fig, "Munich: car-hits-pedestrian accidents are still below pre-COVID levels",
      "Side analysis · police-recorded accidents with personal injury in the City of Munich, 2016–2025 (n = 49,252)",
      SRC_UA, top=0.86, bottom=0.07, hspace=0.42)
for a in (a1, a2):
    a.axvspan(2019.5, 2021.5, color=BAND, lw=0, zorder=0)
    a.set_xticks(range(2016, 2026))
    a.grid(axis="x", visible=False)
a1.text(2020.5, 158, "COVID-19", ha="center", va="top", fontsize=8.5, color=INK2)
a1.axhline(100, color=INK2, lw=0.8)
highlight = {"Car–pedestrian": BLUE, "No car": ORANGE}
labels = []
for gname, s in yr.groupby("group"):
    s = s.sort_values("year")
    c = highlight.get(gname, GREY_L)
    lw, z_ = (2.6, 4) if gname in highlight else (1.5, 2)
    a1.plot(s.year, s["index"], color=c, lw=lw, zorder=z_)
    if gname in highlight:
        a1.scatter(s.year, s["index"], s=22, color=c, edgecolor=SURFACE, lw=0.8, zorder=5)
    labels.append([gname, s["index"].iloc[-1], c])
labels.sort(key=lambda e: e[1])
for i in range(1, len(labels)):
    labels[i][1] = max(labels[i][1], labels[i - 1][1] + 6.5)
for gname, yv, c in labels:
    a1.text(2025.2, yv, gname, color=c if c != GREY_L else MUTED, fontsize=9,
            fontweight="bold" if gname in highlight else "normal", va="center")
a1.set_xlim(2015.6, 2027.4)
a1.set_ylim(55, 162)
a1.set_ylabel("index, 2016–2019 average = 100")
a1.set_title("A   Accidents by who collided with whom, indexed", loc="left", fontsize=11, fontweight="bold", color=INK)

a2.fill_between(n.index, 100 * (centre - half), 100 * (centre + half), color=BLUE_XL, lw=0, zorder=2)
a2.plot(n.index, 100 * p, color=BLUE, lw=2.6, zorder=4)
a2.scatter(n.index, 100 * p, s=24, color=BLUE, edgecolor=SURFACE, lw=0.8, zorder=5)
a2.axhline(dark_avg, color=INK2, lw=1, ls=(0, (4, 3)), zorder=3)
a2.text(2025.2, dark_avg, f"2016–25\naverage {dark_avg:.0f}%", fontsize=8.8, color=INK2, va="center")
for x, lab in [(2019.5, "AVAS for new\nvehicle types (Jul 2019)"), (2021.5, "AVAS for all new\nEVs (Jul 2021)")]:
    a2.axvline(x, color=INK, lw=0.9, zorder=3)
    a2.text(x + 0.06, 54, lab, fontsize=8.2, color=INK2, va="top", linespacing=1.1)
for x, nn in n.items():
    a2.text(x, 17, f"n={nn}", ha="center", fontsize=7.8, color=MUTED)
a2.set_xlim(2015.6, 2027.4)
a2.set_ylim(15, 56)
a2.yaxis.set_major_formatter(lambda v, p: f"{v:.0f}%")
a2.set_ylabel("share at twilight or in darkness")
a2.set_title("B   Car hits pedestrian: share at twilight or in darkness, with 95% Wilson interval", loc="left",
             fontsize=11, fontweight="bold", color=INK)
save(fig, "fig6_munich_accidents.png")

# ---- Figure 7: Munich - from all accidents to the analysis sample ------------------
print("Figure 7")
acc = pd.read_csv(DATA / "munich" / "munich_accidents.csv", usecols=["year", "kind", "car", "light"])
acc["hit"] = (acc.kind == 6) & (acc.car == 1)
acc["dark"] = acc.light.isin([1, 2])
yrs = np.arange(2016, 2026)
allc = acc.groupby("year").size().reindex(yrs)
car = acc[acc.car == 1].groupby("year").size().reindex(yrs)
hit = acc[acc.hit].groupby("year").size().reindex(yrs)
hit_dark = acc[acc.hit & acc.dark].groupby("year").size().reindex(yrs)
fig, (a, b) = plt.subplots(2, 1, figsize=(11, 8.6), gridspec_kw={"height_ratios": [1.15, 1]})
frame(fig, f"From {len(acc):,} accidents to the {int(hit.sum()):,} where a car hit a pedestrian",
      "Side analysis sample · City of Munich, accidents with personal injury per year",
      SRC_UA + " Car hits pedestrian = accident type 6 with a car involved.", top=0.85, bottom=0.07, hspace=0.5)
for ax_ in (a, b):
    ax_.axvspan(2019.5, 2021.5, color=BAND, lw=0, zorder=0)
    ax_.set_xticks(yrs)
    ax_.set_xlim(2015.4, 2025.6)
    ax_.grid(axis="x", visible=False)
a.bar(yrs, hit, 0.64, color=BLUE, label="Car hits pedestrian", zorder=3)
a.bar(yrs, car - hit, 0.64, bottom=hit, color="#b9b8b2", label="Other accidents with a car", zorder=3)
a.bar(yrs, allc - car, 0.64, bottom=car, color="#e1e0d9", label="No car involved", zorder=3)
for x, t_ in zip(yrs, allc):
    a.text(x, t_ + 60, f"{t_:,}", ha="center", va="bottom", fontsize=8.3, color=INK2)
a.set_ylim(0, 6200)
a.yaxis.set_major_formatter(lambda v, p: f"{v:,.0f}")
a.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=9, handlelength=1.2)
a.text(2020.5, 6050, "COVID-19", ha="center", va="top", fontsize=8.5, color=INK2)
b.bar(yrs, hit - hit_dark, 0.64, color=BLUE, label="Daylight", zorder=3)
b.bar(yrs, hit_dark, 0.64, bottom=hit - hit_dark, color=BLUE_L, label="Twilight or darkness", zorder=3)
for x, t_, dk in zip(yrs, hit, hit_dark):
    b.text(x, t_ + 8, f"{t_}", ha="center", va="bottom", fontsize=8.3, color=INK2)
    b.text(x, t_ - dk / 2, f"{100 * dk / t_:.0f}%", ha="center", va="center", fontsize=8, color=INK)
b.set_ylim(0, 520)
b.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=9, handlelength=1.2)
save(fig, "fig7_munich_sample.png")

# ---- Figure 8: robustness forest plot (needs 02_did_analysis.R output) -------------
est_path = TAB / "did_estimates.csv"
if est_path.exists():
    print("Figure 8")
    est = pd.read_csv(est_path)
    est = est[est.spec != "Synthetic control (6 donors)"].reset_index(drop=True)
    gcol = {"Main": ORANGE, "Timing": BLUE, "Seasonality": BLUE, "Other comparison country": GREEN,
            "Extended pool": AMBER, "Other estimator": "#6250d6", "Placebo": GREY}
    fig, ax = plt.subplots(figsize=(11, 7.6))
    frame(fig, "Every specification points the same way, but the size depends on the comparison",
          "Preliminary difference-in-differences estimates, effect on Germany's BEV share (pp), with 95% intervals",
          "Source: ACEA; own estimation (code/02_did_analysis.R). HAC (Newey–West) intervals; synthetic DiD: placebo "
          "standard error. Preliminary — PW2 work in progress.", top=0.84, bottom=0.12, left=0.33)
    yy = np.arange(len(est))[::-1]
    ax.axvline(0, color=INK2, lw=1)
    ax.axvspan(est.ci_low[0], est.ci_high[0], color="#fdeee7", lw=0, zorder=0)
    for yi, (_, r) in zip(yy, est.iterrows()):
        c = gcol[r.group]
        if pd.notna(r.ci_low):
            ax.plot([r.ci_low, r.ci_high], [yi, yi], color=c, lw=2.2, solid_capstyle="round", zorder=2)
        ax.scatter(r.estimate, yi, s=70 if r.group == "Main" else 48, color=c, edgecolor=SURFACE, lw=1.2, zorder=3)
        ax.text(1.6, yi, minus(r.estimate, "{:.2f}"), va="center", ha="left", fontsize=9,
                color=INK, fontweight="bold" if r.group == "Main" else "normal")
    ax.set_yticks(yy)
    ax.set_yticklabels(est.spec, fontsize=9.5)
    for tl, (_, r) in zip(ax.get_yticklabels(), est.iterrows()):
        tl.set_color(gcol[r.group] if r.group not in ("Placebo",) else MUTED)
        if r.group == "Main":
            tl.set_fontweight("bold")
    prev = None
    for yi, (_, r) in zip(yy, est.iterrows()):
        if r.group != prev:
            ax.text(-0.47, yi + 0.42, r.group.upper(), transform=ax.get_yaxis_transform(), fontsize=7.5,
                    color=MUTED, fontweight="bold", va="bottom")
            prev = r.group
    ax.set_xlim(-27, 3.5)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.xaxis.set_major_formatter(lambda v, p: minus(v, "{:g}"))
    ax.set_xlabel("effect on BEV share (percentage points)")
    save(fig, "fig8_robustness.png")

# ---- Figure 0: research design at a glance --------------------------------------
print("Figure 0")
fig, ax = plt.subplots(figsize=(12, 3.9))
fig.subplots_adjust(0.02, 0.06, 0.98, 0.98)
ax.axis("off")
ax.set_xlim(0, 48)
ax.set_ylim(-2.9, 5.4)
blocks = [(0, 10, "PRE", "Jan–Oct 2022\nfull grant (€9,000)", BLUE, SURFACE),
          (10, 24, "TRANSITION — LEFT OUT", "Nov 2022 – Dec 2023\ncuts, announcements, buying rushes", BAND, INK2),
          (24, 36, "POST", "2024\nno grant at all", ORANGE, SURFACE),
          (36, 48, "EXTENSION", "2025\nreported separately", BAND_L, INK2)]
for a, b, h, sub, fc, tc in blocks:
    ax.add_patch(FancyBboxPatch((a + 0.12, 0), b - a - 0.24, 2.2, boxstyle="round,pad=0,rounding_size=0.35",
                                fc=fc, ec="none"))
    ax.text((a + b) / 2, 1.55, h, ha="center", va="center", fontsize=10.5, fontweight="bold", color=tc)
    ax.text((a + b) / 2, 0.75, sub, ha="center", va="center", fontsize=9, color=tc, linespacing=1.2)
for yv, yr_ in [(0, 2022), (12, 2023), (24, 2024), (36, 2025)]:
    ax.text(yv + 0.2, -0.45, str(yr_), fontsize=9, color=INK2, va="top")
for i, (m, lab) in enumerate([(12, "1 Jan 2023\ngrant cut, PHEVs out"), (20, "1 Sep 2023\ncompanies excluded"),
                              (23.55, "17 Dec 2023\nprogramme ends overnight")], 1):
    ax.plot([m, m], [2.35, 2.95], color=INK, lw=1)
    ax.text(m, 3.25, str(i), ha="center", va="center", fontsize=8, color=SURFACE, fontweight="bold",
            bbox=dict(boxstyle="circle,pad=0.25", fc=INK2, ec="none"))
    right = i == 3
    ax.text(m + 0.55 if right else m - 0.55, 3.25, lab, ha="left" if right else "right", va="center",
            fontsize=8.8, color=INK, linespacing=1.15)
ax.text(0.1, 4.9, "Research design at a glance", fontsize=14, fontweight="bold", color=INK, va="top")
ax.text(0.1, -1.5, r"$Y_{ct} = \alpha_c + \lambda_t + \beta\,(D_c \times Post_t) + \varepsilon_{ct}$", fontsize=14,
        color=INK, va="top")
ax.text(19.5, -1.35, "Y = BEV share of new cars (%)   ·   c = Germany, Austria   ·   t = month\n"
        "α, λ = country and month fixed effects   ·   β = effect of ending the grant",
        fontsize=9.2, color=INK2, va="top", linespacing=1.4)
fig.savefig(FIG / "fig0_design.png", dpi=200)
plt.close(fig)
print("  wrote fig0_design.png")

# ---- Banner: headline numbers for the README ---------------------------------------
print("Banner")
fig = plt.figure(figsize=(12, 4.6))
NAVY = "#0f2a4a"
fig.patch.set_facecolor(NAVY)
fig.text(0.035, 0.89, "THE EFFECTS OF ENDING EV SUBSIDIES", fontsize=10.5, color="#9cc3f2", fontweight="bold", va="top")
fig.text(0.035, 0.81, "What happened when Germany ended its €10 bn\nelectric-car grant overnight?",
         fontsize=21, color=SURFACE, fontweight="bold", va="top", linespacing=1.15)
fig.text(0.035, 0.535, "Difference-in-differences · Germany vs Austria · 12 countries × 48 months · "
         "plus 49,252 Munich road accidents", fontsize=10.5, color="#c9d6e6", va="top")
tiles = [(f"{minus(post_m - pre_m, '{:.1f}')} pp", "BEV share vs Austria\nin 2024 (DiD)"),
         (f"{de[PRE[0]:PRE[1]].mean():.2f}% vs {at[PRE[0]:PRE[1]].mean():.2f}%", "Germany vs Austria\nbefore the cuts"),
         ("−27%", "German BEV registrations\n2023 → 2024"),
         (f"{int(hit.sum()):,}", "Munich accidents where\na car hit a pedestrian")]
de_bev = raw[raw.country == "Germany"].groupby(raw.date.dt.year).bev.sum()
tiles[2] = (minus(100 * (de_bev[2024] / de_bev[2023] - 1), "{:.0f}") + "%", tiles[2][1])
for i, (big, small) in enumerate(tiles):
    x0 = 0.035 + i * 0.235
    fig.patches.append(FancyBboxPatch((x0, 0.07), 0.215, 0.33, boxstyle="round,pad=0,rounding_size=0.015",
                                      transform=fig.transFigure, fc="#183a63", ec="none"))
    fig.text(x0 + 0.017, 0.33, big, fontsize=20 if len(big) < 10 else 15.5, color="#ffb08a" if i == 0 else SURFACE,
             fontweight="bold", va="top")
    fig.text(x0 + 0.017, 0.185, small, fontsize=9.5, color="#c9d6e6", va="top", linespacing=1.2)
sx = fig.add_axes([0.70, 0.50, 0.27, 0.40])
sx.set_facecolor(NAVY)
sx.axvspan(*TRANS, color="#183a63", lw=0)
sx.plot(at.index, at.values, color=ORANGE, lw=1.8)
sx.plot(de.index, de.values, color="#6fb0ff", lw=2.0)
sx.text(de.index[-1] + pd.Timedelta(days=25), de.iloc[-1] + 1.5, "DE", color="#6fb0ff", fontsize=9, fontweight="bold",
        va="center")
sx.text(at.index[-1] + pd.Timedelta(days=25), at.iloc[-1] - 1.8, "AT", color=ORANGE, fontsize=9, fontweight="bold",
        va="center")
sx.text(D("2022-01-01"), 2, "BEV share of new cars, 2022–2025", color="#c9d6e6", fontsize=8.5, va="bottom")
sx.set_ylim(0, 35)
sx.axis("off")
fig.savefig(FIG / "banner.png", dpi=200, facecolor=NAVY)
plt.close(fig)
print("  wrote banner.png")

# ---- key numbers for the README ---------------------------------------------------
yearly = raw.assign(year=raw.date.dt.year).groupby(["country", "year"])[["bev", "total"]].sum()
yearly["share"] = 100 * yearly.bev / yearly.total
key = dict(
    de_pre_share=round(de[PRE[0]:PRE[1]].mean(), 2), at_pre_share=round(at[PRE[0]:PRE[1]].mean(), 2),
    gap_pre=round(pre_m, 2), gap_2024=round(post_m, 2), gap_2025=round(ext_m, 2),
    did_2024=round(post_m - pre_m, 2), pre_corr=round(de[PRE[0]:PRE[1]].corr(at[PRE[0]:PRE[1]]), 2),
    de_share_by_year={int(y): round(v, 1) for y, v in yearly.loc["Germany", "share"].items()},
    de_bev_by_year={int(y): int(v) for y, v in yearly.loc["Germany", "bev"].items()},
    panel_rows=len(raw), countries=raw.country.nunique(),
    munich_accidents=len(acc), munich_car_hits_ped=int(hit.sum()), munich_dark_share=round(dark_avg, 1),
)
(TAB / "key_numbers.json").write_text(json.dumps(key, indent=2))
print(json.dumps(key, indent=2))
