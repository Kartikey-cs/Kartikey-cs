"""Build the ML-spotlight visuals from the real results in Kartikey-cs/ai-ml-pbl.

Fetches the result files straight from GitHub (stdlib only), then writes:
    assets/ml-pipeline.svg      animated pipeline (a data packet travels through it)
    assets/ml-leaderboard.svg   F1 per model, growing from baseline to Optuna-tuned
    assets/ml-confusion.svg     confusion matrix of the best tuned model
    assets/ml-features.svg      how often each feature was chosen in selection runs
and refreshes the results table in README.md between the ML:TABLE markers.

    python scripts/gen_ml.py
"""
from __future__ import annotations

import csv
import io
import json
import re
import urllib.request
from pathlib import Path

RAW = "https://raw.githubusercontent.com/Kartikey-cs/ai-ml-pbl/HEAD/"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README = ROOT / "README.md"

FONT = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, monospace"
BG, BORDER, MUTED, TEXT = "#0d1117", "#30363d", "#8b949e", "#c9d1d9"
TEAL, AMBER, RED, GREY = "#4FD1C5", "#F59E0B", "#F87171", "#484f58"
SHORT = {"Logistic Regression (CPU)": "Logistic Regression", "Decision Tree (CPU)": "Decision Tree",
         "Random Forest (CPU)": "Random Forest", "XGBoost (GPU)": "XGBoost",
         "CatBoost (GPU)": "CatBoost", "LightGBM (GPU)": "LightGBM"}


def fetch(name: str) -> str:
    with urllib.request.urlopen(RAW + name, timeout=60) as r:
        return r.read().decode("utf-8")


def read_csv(name: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(fetch(name))))


def card(w: int, h: int, title: str, subtitle: str, label: str) -> list[str]:
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{label}"><title>{label}</title>',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>',
            f'<text x="24" y="34" font-family="{FONT}" font-size="18" font-weight="700" fill="{TEAL}">{title}</text>',
            f'<text x="24" y="53" font-family="{FONT}" font-size="12" fill="{MUTED}">{subtitle}</text>']


def kt(*t: float) -> str:
    return ";".join(f"{x:.4f}" for x in t)


# ------------------------------------------------------------- pipeline
STAGES = [
    ("GreenHub logs", "{devices} devices on Kaggle", "top devices by log count", TEAL),
    ("Session chunks", "split at gaps > 2 min", "keep chunks > 30 logs", TEAL),
    ("Rolling features", "15-log window: usage", "mean, charge-rate median", TEAL),
    ("Label", "overheating =", "temperature > 40 °C", TEAL),
    ("Leak guard", "drop temperature and", "past_temp_mean", AMBER),
    ("Split + rebalance", "80/20 stratified split", "train → 30% overheating", TEAL),
    ("6 models + Optuna", "LR · DT · RF · XGBoost", "CatBoost · LightGBM", TEAL),
    ("Inference", "best model, top-7 features", "CSV or manual input", TEAL),
]


def pipeline_svg(devices: int) -> str:
    bw, bh, gap, mx, top, row_gap = 190, 92, 20, 30, 74, 48
    w, h = 4 * bw + 3 * gap + 2 * mx, top + 2 * bh + row_gap + 30
    travel, hold = 9.0, 2.0
    total = travel + hold
    out = card(w, h, "How the pipeline works", "follow the data packet · amber = where we stop the label leaking into the features",
               "Animated pipeline of the overheating classifier")

    # box positions: serpentine, row 1 left→right, row 2 right→left
    boxes = []
    for i in range(8):
        row, col = divmod(i, 4)
        if row == 1:
            col = 3 - col
        boxes.append((mx + col * (bw + gap), top + row * (bh + row_gap)))
    centres = [(x + bw / 2, y + bh / 2) for x, y in boxes]

    # connectors + the packet path (drawn first so boxes hide the packet)
    d = "M" + " L".join(f"{cx:g} {cy:g}" for cx, cy in centres)
    out.append(f'<path d="{d}" stroke="{BORDER}" stroke-width="2" fill="none" stroke-dasharray="5 5">'
               f'<animate attributeName="stroke-dashoffset" values="20;0" dur="1s" repeatCount="indefinite"/></path>')
    seg = [abs(bx - ax) + abs(by - ay) for (ax, ay), (bx, by) in zip(centres, centres[1:])]
    length = sum(seg)
    arrive = [0.0]
    for s in seg:
        arrive.append(arrive[-1] + s / length * travel)
    key_t = [a / total for a in arrive] + [1.0]
    key_p = [sum(seg[:i]) / length for i in range(8)] + [1.0]
    out.append(f'<circle r="7" fill="{TEAL}"><animateMotion path="{d}" dur="{total}s" repeatCount="indefinite" '
               f'keyPoints="{kt(*key_p)}" keyTimes="{kt(*key_t)}" calcMode="linear"/></circle>')

    for i, ((x, y), (title, l1, l2, colour)) in enumerate(zip(boxes, STAGES)):
        t = arrive[i] / total
        on = min(t + 0.01, 0.97)
        out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="#161b22" stroke="{BORDER}" stroke-width="2">'
                   f'<animate attributeName="stroke" values="{BORDER};{BORDER};{colour};{colour};{BORDER}" '
                   f'keyTimes="{kt(0, t, on, 0.97, 1)}" dur="{total}s" repeatCount="indefinite"/></rect>')
        out.append(f'<circle cx="{x + 20}" cy="{y + 22}" r="11" fill="{colour}" opacity=".18"/>'
                   f'<text x="{x + 20}" y="{y + 26.5}" text-anchor="middle" font-family="{FONT}" font-size="12" '
                   f'font-weight="700" fill="{colour}">{i + 1}</text>')
        out.append(f'<text x="{x + 38}" y="{y + 27}" font-family="{FONT}" font-size="14" font-weight="700" fill="{TEXT}">{title}</text>')
        for k, line in enumerate((l1.format(devices=f"{devices:,}"), l2)):
            out.append(f'<text x="{x + 14}" y="{y + 55 + k * 18}" font-family="{FONT}" font-size="11.5" fill="{MUTED}">{line}</text>')
    out.append("</svg>")
    return "\n".join(out)


# ------------------------------------------------------------- leaderboard
def leaderboard_svg(base: dict, tuned: dict) -> str:
    models = sorted(tuned, key=lambda m: -tuned[m]["f1_score"])
    label_w, bar_x, bar_w, row_h, top = 150, 180, 560, 44, 84
    w, h = 880, top + len(models) * row_h + 46
    total = 11.0
    t1, t2, t3, t4 = 1.4 / total, 3.0 / total, 4.6 / total, 10.4 / total
    out = card(w, h, "Which model wins? (F1 score on 143k test rows)",
               "grey = default settings · teal = after Optuna tuning · F1 balances catching overheating vs. false alarms",
               "Bar chart of F1 score per model, before and after tuning")
    for frac in (0, .25, .5, .75, 1):
        x = bar_x + frac * bar_w
        out.append(f'<line x1="{x}" y1="{top - 14}" x2="{x}" y2="{top + len(models) * row_h - 10}" stroke="#21262d"/>'
                   f'<text x="{x}" y="{top + len(models) * row_h + 8}" text-anchor="middle" font-family="{MONO}" '
                   f'font-size="11" fill="{MUTED}">{frac:.2f}</text>')
    for i, m in enumerate(models):
        y = top + i * row_h
        b, t = base[m]["f1_score"], tuned[m]["f1_score"]
        bw_, tw_ = b * bar_w, t * bar_w
        best = i == 0
        out.append(f'<text x="{label_w + 10}" y="{y + 13}" text-anchor="end" font-family="{FONT}" font-size="13.5" '
                   f'font-weight="{700 if best else 400}" fill="{TEXT}">{SHORT[m]}</text>')
        out.append(f'<rect x="{bar_x}" y="{y}" width="0" height="18" rx="4" fill="{TEAL if best else "#2c8c84"}">'
                   f'<animate attributeName="width" values="0;0;{bw_:.1f};{bw_:.1f};{tw_:.1f};{tw_:.1f};0" '
                   f'keyTimes="{kt(0, 0.01, t1, t2, t3, t4, 1)}" dur="{total}s" repeatCount="indefinite"/></rect>')
        out.append(f'<rect x="{bar_x}" y="{y}" width="0" height="18" rx="4" fill="{GREY}">'
                   f'<animate attributeName="width" values="0;0;{bw_:.1f};{bw_:.1f};0" '
                   f'keyTimes="{kt(0, 0.01, t1, t4, 1)}" dur="{total}s" repeatCount="indefinite"/></rect>')
        out.append(f'<text x="{bar_x + bw_ + 8}" y="{y + 14}" font-family="{MONO}" font-size="12" fill="{MUTED}" opacity="0">'
                   f'{b:.3f}<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt(0, t1 - .02, t1, t2, t2 + .02, 1)}" '
                   f'dur="{total}s" repeatCount="indefinite"/></text>')
        delta = t - b
        out.append(f'<text x="{bar_x + tw_ + 8}" y="{y + 14}" font-family="{MONO}" font-size="12" fill="{TEXT}" opacity="0">'
                   f'{t:.3f} <tspan fill="{TEAL if delta > 0.005 else MUTED}">{"+" if delta >= 0 else ""}{delta:.3f}</tspan>'
                   f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="{kt(0, t3 - .02, t3, t4, 1)}" '
                   f'dur="{total}s" repeatCount="indefinite"/></text>')
    out.append("</svg>")
    return "\n".join(out)


# ------------------------------------------------------------- confusion
def confusion_svg(model: str, tp: int, fp: int, fn: int, tn: int) -> str:
    w, h = 430, 462
    out = card(w, h, f"Tuned {SHORT[model]}: where it's right", f"{tp + fp + fn + tn:,} unseen test rows · real class balance kept",
               f"Confusion matrix for tuned {SHORT[model]}")
    cx, cy, cs = 120, 112, 140
    out.append(f'<text x="{cx + cs}" y="{cy - 22}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{MUTED}">model predicted →</text>')
    for j, lab in enumerate(("normal", "overheating")):
        out.append(f'<text x="{cx + j * cs + cs / 2}" y="{cy - 6}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{TEXT}">{lab}</text>')
        out.append(f'<text x="{cx - 10}" y="{cy + j * cs + cs / 2 + 4}" text-anchor="end" font-family="{FONT}" font-size="12" fill="{TEXT}">{lab}</text>')
    out.append(f'<text x="22" y="{cy + cs}" font-family="{FONT}" font-size="12" fill="{MUTED}" '
               f'transform="rotate(-90 22 {cy + cs})" text-anchor="middle">actually was →</text>')
    neg, pos = tn + fp, tp + fn
    cells = [  # (row, col, count, share of its row, label, colour)
        (0, 0, tn, tn / neg, "correctly normal", "#2c8c84"),
        (0, 1, fp, fp / neg, "false alarms", AMBER),
        (1, 0, fn, fn / pos, "missed", RED),
        (1, 1, tp, tp / pos, "caught", TEAL),
    ]
    for k, (r, c, n, share, lab, colour) in enumerate(cells):
        x, y = cx + c * cs, cy + r * cs
        # Starts at 0s and ends fully visible, so a paused or unsupported animation never hides a cell.
        start = (0.4 + k * 0.35) / 2.4
        out.append(f'<g><animate attributeName="opacity" values="0;0;1" '
                   f'keyTimes="{kt(0, start, min(start + 0.2, 1))}" dur="2.4s" fill="freeze"/>'
                   f'<rect x="{x + 3}" y="{y + 3}" width="{cs - 6}" height="{cs - 6}" rx="10" fill="{colour}" '
                   f'opacity="{0.18 + 0.6 * share:.2f}"/>'
                   f'<text x="{x + cs / 2}" y="{y + 62}" text-anchor="middle" font-family="{MONO}" font-size="21" '
                   f'font-weight="700" fill="#ffffff">{n:,}</text>'
                   f'<text x="{x + cs / 2}" y="{y + 84}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#e6edf3">{lab}</text>'
                   f'<text x="{x + cs / 2}" y="{y + 102}" text-anchor="middle" font-family="{MONO}" font-size="11.5" '
                   f'fill="#e6edf3">{share:.1%} of row</text></g>')
    y0 = cy + 2 * cs + 30
    lines = [f"recall {tp / pos:.1%} · precision {tp / (tp + fp):.1%} · false-alarm rate {fp / neg:.1%}",
             f"always-'normal' baseline: {neg / (neg + pos):.1%} accuracy, 0 caught"]
    for k, line in enumerate(lines):
        out.append(f'<text x="24" y="{y0 + k * 20}" font-family="{MONO}" font-size="11.5" fill="{TEXT if k == 0 else MUTED}">{line}</text>')
    out.append("</svg>")
    return "\n".join(out)


# ------------------------------------------------------------- features
def features_svg(freq: dict[str, int], runs: int, top_k: int = 7) -> str:
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    chosen = {f for f, _ in ranked[:top_k]}
    w, h, top, row = 430, 462, 76, 19.5
    lx, bx, bw = 176, 184, 190
    out = card(w, h, "Which signals matter?", f"picks across {runs} selection runs · teal = used at inference",
               "Bar chart of feature selection frequency")
    for i, (f, n) in enumerate(ranked):
        y = top + i * row
        colour = TEAL if f in chosen else GREY
        out.append(f'<text x="{lx}" y="{y + 11}" text-anchor="end" font-family="{MONO}" font-size="11" '
                   f'fill="{TEXT if f in chosen else MUTED}">{f}</text>')
        width = n / runs * bw
        grow = kt(0, (0.2 + i * 0.06) / 2.2, (0.9 + i * 0.06) / 2.2)
        out.append(f'<rect x="{bx}" y="{y + 1}" width="{width:.1f}" height="12" rx="3" fill="{colour}">'
                   f'<animate attributeName="width" values="0;0;{width:.1f}" keyTimes="{grow}" dur="2.2s" fill="freeze"/></rect>')
        out.append(f'<text x="{bx + width + 6}" y="{y + 11}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{n}</text>')
    out.append("</svg>")
    return "\n".join(out)


# ------------------------------------------------------------- README table
def readme_table(base: dict, tuned: dict, test_rows: int, positives: int) -> str:
    models = sorted(tuned, key=lambda m: -tuned[m]["f1_score"])
    head = "| Model | F1 (default → tuned) | Precision | Recall | ROC-AUC | Accuracy |\n|:--|:--|--:|--:|--:|--:|"
    rows = []
    for m in models:
        b, t = base[m], tuned[m]
        name = f"**{SHORT[m]}**" if m == models[0] else SHORT[m]
        rows.append(f"| {name} | {b['f1_score']:.3f} → **{t['f1_score']:.3f}** | {t['precision']:.3f} | "
                    f"{t['recall']:.3f} | {t['roc_auc']:.3f} | {t['accuracy']:.3f} |")
    note = (f"<sub>Tuned scores on {test_rows:,} held-out rows ({positives:,} overheating, "
            f"{positives / test_rows:.1%}). Generated from the repo's result CSVs by "
            f"[`scripts/gen_ml.py`](scripts/gen_ml.py).</sub>")
    return "<!-- ML:TABLE:START -->\n" + head + "\n" + "\n".join(rows) + "\n\n" + note + "\n<!-- ML:TABLE:END -->"


def main() -> None:
    def metrics(name):
        return {r["model"]: {k: float(v) for k, v in r.items() if k != "model"} for r in read_csv(name)}

    base, tuned = metrics("model_comparison_results.csv"), metrics("model_comparison_results_tuned.csv")
    freq = json.loads(fetch("feature_frequency_dict.json"))
    devices = len(read_csv("device_frequecy.csv"))

    preds = read_csv("model_predictions_tuned.csv")
    best = max(tuned, key=lambda m: tuned[m]["f1_score"])
    col = f"{best}_pred"
    tp = fp = fn = tn = 0
    for r in preds:
        a, p = int(float(r["actual"])), int(float(r[col]))
        tp += a and p
        fp += (not a) and p
        fn += a and not p
        tn += not a and not p
    # cross-check against the repo's own metrics file
    assert abs(tp / (tp + fn) - tuned[best]["recall"]) < 1e-9, "recall mismatch"
    assert abs(tp / (tp + fp) - tuned[best]["precision"]) < 1e-9, "precision mismatch"

    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "ml-pipeline.svg").write_text(pipeline_svg(devices), encoding="utf-8")
    (ASSETS / "ml-leaderboard.svg").write_text(leaderboard_svg(base, tuned), encoding="utf-8")
    (ASSETS / "ml-confusion.svg").write_text(confusion_svg(best, tp, fp, fn, tn), encoding="utf-8")
    (ASSETS / "ml-features.svg").write_text(features_svg(freq, max(freq.values())), encoding="utf-8")

    text = README.read_text(encoding="utf-8")
    pattern = re.compile(r"<!-- ML:TABLE:START -->.*?<!-- ML:TABLE:END -->", re.S)
    if pattern.search(text):
        README.write_text(pattern.sub(lambda _: readme_table(base, tuned, len(preds), tp + fn), text), encoding="utf-8")
    else:
        print("README has no ML:TABLE markers; table not written")

    print(f"best={best} devices={devices} test_rows={len(preds)} TP={tp} FP={fp} FN={fn} TN={tn}")


if __name__ == "__main__":
    main()
