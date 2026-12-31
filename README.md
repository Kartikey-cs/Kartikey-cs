<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=190&section=header&animation=twinkling&text=Kartikey%20Panwar&fontSize=52&fontColor=ffffff&fontAlignY=36&desc=Building%20things%2C%20hopefully%20%F0%9F%A4%9E&descAlignY=58&descSize=18" alt="Kartikey Panwar — Building things, hopefully" width="100%"/>
</p>

<p align="center">
  <a href="https://github.com/Kartikey-cs">
    <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=20&pause=1100&color=4FD1C5&center=true&vCenter=true&width=620&lines=Python+%E2%80%94+ML+pipelines+on+real+telemetry;XGBoost+flags+92%25+of+overheating+readings;Open+source%3A+merged+fixes+in+raylib" alt="Typing intro"/>
  </a>
</p>

<p align="center">
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl"><img src="https://img.shields.io/badge/Overheating%20ML-explore-F59E0B?style=for-the-badge&logo=python&logoColor=white" alt="Overheating classifier"/></a>
  <a href="https://github.com/Kartikey-cs?tab=repositories"><img src="https://img.shields.io/badge/Repos-browse-2c5364?style=for-the-badge&logo=github&logoColor=white" alt="Repositories"/></a>
  <img src="https://komarev.com/ghpvc/?username=Kartikey-cs&style=for-the-badge&color=203a43&label=PROFILE+VIEWS" alt="Profile views"/>
</p>

---

## Open source

Aiming to contribute to open source regularly.

<!-- OSS:START -->
**2 merged pull requests** so far:

- **[raysan5/raylib](https://github.com/raysan5/raylib)** ★36k
  - [#6554](https://github.com/raysan5/raylib/pull/6554) \[rtextures\] Fix ImageColorReplace() losing alpha again (#5009) · _open, in review_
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
  <br/><sub>also: pandas · XGBoost · LightGBM · CatBoost · Optuna · Jupyter · raylib · Make</sub>
</p>

## Projects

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
  <a href="https://leetcode.com/u/kartikey_cs/"><img src="assets/leetcode.svg" width="100%" alt="LeetCode stats for kartikey_cs: a heat image of the past year of submissions, problems solved by difficulty, streak and languages"/></a>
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
  <a href="https://leetcode.com/u/kartikey_cs/"><img src="https://img.shields.io/badge/LeetCode-kartikey__cs-FFA116?style=for-the-badge&logo=leetcode&logoColor=black" alt="LeetCode"/></a>
  <!-- Add more once you want them public, e.g.:
  <a href="https://www.linkedin.com/in/YOUR-HANDLE"><img src="https://img.shields.io/badge/LinkedIn-connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"/></a>
  -->
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:2c5364,50:203a43,100:0f2027&height=110&section=footer" alt="" width="100%"/>
</p>
