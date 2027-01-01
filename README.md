<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=190&section=header&animation=twinkling&text=Kartikey%20Panwar&fontSize=52&fontColor=ffffff&fontAlignY=36&desc=Building%20things%2C%20hopefully%20%F0%9F%A4%9E&descAlignY=58&descSize=18" alt="Kartikey Panwar — Building things, hopefully" width="100%"/>
</p>

<p align="center">
  <a href="https://github.com/Kartikey-cs">
    <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=20&pause=1100&color=4FD1C5&center=true&vCenter=true&width=620&lines=C%2B%2B+%E2%80%94+Dwell%2C+screen+time+that+never+leaves+your+PC;Tracks+the+app+in+front%2C+never+your+keystrokes;0.28+s+of+CPU+in+43+minutes+of+tracking;No+network+code%2C+no+account%2C+no+cloud;Set+up+with+one+double-click" alt="Typing intro"/>
  </a>
</p>

<p align="center">
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl"><img src="https://img.shields.io/badge/Overheating%20ML-explore-F59E0B?style=for-the-badge&logo=python&logoColor=white" alt="Overheating classifier"/></a>
  <a href="https://github.com/Kartikey-cs/dwell"><img src="https://img.shields.io/badge/Dwell-explore-C05800?style=for-the-badge&logo=cplusplus&logoColor=white" alt="Dwell screen-time tracker"/></a>
  <a href="https://github.com/Kartikey-cs?tab=repositories"><img src="https://img.shields.io/badge/Repos-browse-2c5364?style=for-the-badge&logo=github&logoColor=white" alt="Repositories"/></a>
  <img src="https://komarev.com/ghpvc/?username=Kartikey-cs&style=for-the-badge&color=203a43&label=PROFILE+VIEWS" alt="Profile views"/>
</p>

---

## Open source

Aiming to contribute to open source regularly.

<!-- OSS:START -->
**2 merged pull requests** so far:

- **[raysan5/raylib](https://github.com/raysan5/raylib)** ★36k
  - [#6253](https://github.com/raysan5/raylib/pull/6253) \[rcore\]\[GLFW\] Fix window size not restored when leaving borderless · _merged Oct 2026_
  - [#6224](https://github.com/raysan5/raylib/pull/6224) \[rtextures\] Fix ImageDrawImageEx() blending on transparent destinations · _merged Oct 2026_
<!-- OSS:END -->

## About me

```python
kartikey = {
    "into":   ["machine learning", "data pipelines"],
    "goal":   "contribute to open source, regularly",
    "status": "Building things, hopefully 🤞",
}
```

<p align="center">
  <img src="https://skillicons.dev/icons?i=c,cpp,python,sklearn,git,github,vscode,linux&perline=8" alt="C, C++, Python, scikit-learn, Git, GitHub, VS Code, Linux"/>
  <br/><sub>also: pandas · XGBoost · LightGBM · CatBoost · Optuna · Jupyter · raylib · Make · Win32 · Direct2D · SQLite · CMake</sub>
</p>

## Projects

### Dwell &nbsp;·&nbsp; [repo](https://github.com/Kartikey-cs/dwell) &nbsp;·&nbsp; [download](https://github.com/Kartikey-cs/dwell/releases/latest)

A screen-time tracker for Windows that never leaves your computer. It records which app is in front, and with its browser extension which website, then shows your day, week, year or any range of days on one page, in a warm brown editorial theme with a darker dusk mode. Daily limits, CSV export, and setup in one double-click. Written in C++ on Win32, Direct2D and SQLite, with no frameworks.

<p align="center">
  <img src="https://img.shields.io/badge/CPU%20in%2043%20min-0.28%20s-4FD1C5?style=for-the-badge" alt="0.28 seconds of CPU in 43 minutes of tracking"/>
  <img src="https://img.shields.io/badge/tracker%20memory-2.1%20MB-4FD1C5?style=for-the-badge" alt="2.1 MB of private memory"/>
  <img src="https://img.shields.io/badge/network%20calls-0-4FD1C5?style=for-the-badge" alt="No network calls"/>
  <img src="https://img.shields.io/badge/download-1.4%20MB-2c5364?style=for-the-badge" alt="1.4 MB download"/>
</p>

<details>
<summary><b>How it works</b>: from the app in front to your week</summary>
<br/>

<p align="center">
  <a href="https://github.com/Kartikey-cs/dwell#how-it-fits-together"><img src="assets/dwell-flow.svg" width="100%" alt="Animated diagram: Windows tells Dwell-Tracker which app is in front, the tracker saves it to dwell.db, and the viewer reads it. The browser extension sends only the host name to a helper that writes it to the same file. Nothing is sent to the internet."/></a>
</p>

</details>

<details>
<summary><b>What it records</b>, and what it never does</summary>
<br/>

- **Records:** the program in front (`chrome.exe`) with its start and end time, and with the extension, the host name of the active tab (`youtube.com`).
- **Never records:** window titles, keystrokes, screenshots, full web addresses, page content, or incognito windows.
- **Never sends:** there is no networking code. Your time stays in one SQLite file in your user folder.
- **Check it yourself:** what gets recorded is decided in [`tracker.cpp`](https://github.com/Kartikey-cs/dwell/blob/main/tracker.cpp), [`background.js`](https://github.com/Kartikey-cs/dwell/blob/main/extension/background.js) and [`web.cpp`](https://github.com/Kartikey-cs/dwell/blob/main/web.cpp), each a few hundred lines.

<sub>Footprint measured on a running copy of Dwell 1.0.0. The card is drawn by [`scripts/gen_dwell.py`](scripts/gen_dwell.py).</sub>

</details>

### Smartphone Overheating Classifier &nbsp;·&nbsp; [repo](https://github.com/Kartikey-cs/ai-ml-pbl)

Predicts phone overheating from everyday telemetry (memory, battery, screen, Wi-Fi, usage) without reading the temperature sensor. Six models compared on the [GreenHub Farmer dataset](https://www.kaggle.com/datasets/hmatalonga/greenhub-farmer). Team project with Mohit Singh Bhandari and Vivek Goswami.

<p align="center">
  <img src="https://img.shields.io/badge/best%20F1-0.804-4FD1C5?style=for-the-badge" alt="Best F1 0.804"/>
  <img src="https://img.shields.io/badge/recall-92.2%25-4FD1C5?style=for-the-badge" alt="Recall 92.2%"/>
  <img src="https://img.shields.io/badge/ROC--AUC-0.986-4FD1C5?style=for-the-badge" alt="ROC-AUC 0.986"/>
  <img src="https://img.shields.io/badge/test%20rows-143k-2c5364?style=for-the-badge" alt="143k test rows"/>
</p>

<details>
<summary><b>Pipeline</b>: from raw logs to a prediction</summary>
<br/>

<p align="center">
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl/blob/main/preprocess.py"><img src="assets/ml-pipeline.svg" width="100%" alt="Animated pipeline: GreenHub logs, session chunks, rolling features, label (temperature above 40 °C), leak guard (drop temperature), split and rebalance, six models with Optuna, inference"/></a>
</p>

</details>

<details>
<summary><b>Which model wins</b>: F1 before and after tuning</summary>
<br/>

<p align="center">
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl/blob/main/model_selection.py"><img src="assets/ml-leaderboard.svg" width="100%" alt="F1 per model before and after Optuna tuning: XGBoost best at 0.804"/></a>
</p>

</details>

<details>
<summary><b>More results</b>: confusion matrix, feature selection, full table</summary>
<br/>

<p align="center">
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl/blob/main/model_predictions_tuned.csv"><img src="assets/ml-confusion.svg" width="49%" alt="Confusion matrix of tuned XGBoost: 14,182 caught, 1,194 missed, 5,735 false alarms, 122,217 correctly normal"/></a>
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl/blob/main/feature_frequency_dict.json"><img src="assets/ml-features.svg" width="49%" alt="How often each feature was selected; top 7 used for inference"/></a>
</p>


<!-- ML:TABLE:START -->
| Model | F1 (default → tuned) | Precision | Recall | ROC-AUC | Accuracy |
|:--|:--|--:|--:|--:|--:|
| **XGBoost** | 0.699 → **0.804** | 0.712 | 0.922 | 0.986 | 0.952 |
| CatBoost | 0.686 → **0.791** | 0.699 | 0.909 | 0.983 | 0.948 |
| LightGBM | 0.494 → **0.787** | 0.675 | 0.944 | 0.986 | 0.945 |
| Decision Tree | 0.583 → **0.681** | 0.537 | 0.928 | 0.968 | 0.907 |
| Random Forest | 0.594 → **0.674** | 0.529 | 0.927 | 0.972 | 0.904 |
| Logistic Regression | 0.444 → **0.444** | 0.310 | 0.785 | 0.835 | 0.789 |

<sub>Tuned scores on 143,328 held-out rows (15,376 overheating, 10.7%). Generated from the repo's result CSVs by [`scripts/gen_ml.py`](scripts/gen_ml.py).</sub>
<!-- ML:TABLE:END -->

</details>

## Stats

<p align="center">
  <a href="https://github.com/Kartikey-cs?tab=repositories"><img src="assets/github.svg" width="100%" alt="GitHub stats for Kartikey-cs: commits in the past year, pull requests, repositories, stars and share of code by language"/></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Kartikey-cs/Kartikey-cs/output/github-snake-dark.svg"/>
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Kartikey-cs/Kartikey-cs/output/github-snake.svg"/>
    <img alt="Snake eating my contribution graph" src="https://raw.githubusercontent.com/Kartikey-cs/Kartikey-cs/output/github-snake.svg"/>
  </picture>
</p>

## Reach me

<p>
  <a href="https://github.com/Kartikey-cs"><img src="https://img.shields.io/badge/GitHub-Kartikey--cs-181717?style=for-the-badge&logo=github" alt="GitHub"/></a>
  <!-- Add more once you want them public, e.g.:
  <a href="https://www.linkedin.com/in/YOUR-HANDLE"><img src="https://img.shields.io/badge/LinkedIn-connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"/></a>
  -->
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:2c5364,50:203a43,100:0f2027&height=110&section=footer" alt="" width="100%"/>
</p>
