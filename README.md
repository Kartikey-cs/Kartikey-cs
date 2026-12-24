<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=190&section=header&animation=twinkling&text=Kartikey%20Panwar&fontSize=52&fontColor=ffffff&fontAlignY=36&desc=Building%20things%2C%20hopefully%20%F0%9F%A4%9E&descAlignY=58&descSize=18" alt="Kartikey Panwar — Building things, hopefully" width="100%"/>
</p>

<p align="center">
  <a href="https://github.com/Kartikey-cs">
    <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=500&size=20&pause=1100&color=4FD1C5&center=true&vCenter=true&width=620&lines=C+%2F+C%2B%2B+%E2%80%94+mazes%2C+graphs+%26+path-finding;Python+%E2%80%94+ML+pipelines+on+real+telemetry;XGBoost+flags+92%25+of+overheating+readings;BFS%2C+DFS%2C+Dijkstra%2C+A*+%E2%80%94+pick+your+fighter" alt="Typing intro"/>
  </a>
</p>

<p align="center">
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl"><img src="https://img.shields.io/badge/Overheating%20ML-explore-F59E0B?style=for-the-badge&logo=python&logoColor=white" alt="Overheating classifier"/></a>
  <a href="https://github.com/Kartikey-cs/maze"><img src="https://img.shields.io/badge/MazeQuest-play-4FD1C5?style=for-the-badge&logo=c&logoColor=white" alt="MazeQuest"/></a>
  <a href="https://github.com/Kartikey-cs?tab=repositories"><img src="https://img.shields.io/badge/Repos-browse-2c5364?style=for-the-badge&logo=github&logoColor=white" alt="Repositories"/></a>
  <img src="https://komarev.com/ghpvc/?username=Kartikey-cs&style=for-the-badge&color=203a43&label=PROFILE+VIEWS" alt="Profile views"/>
</p>

---

## About me

```c
struct Dev kartikey = { .langs  = { "C", "C++", "Python" },
                        .into   = { "graphs", "raylib", "classical ML" },
                        .status = "Building things, hopefully 🤞" };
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

<p align="center">
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl/blob/main/preprocess.py"><img src="assets/ml-pipeline.svg" width="100%" alt="Animated pipeline: GreenHub logs, session chunks, rolling features, label (temperature above 40 °C), leak guard (drop temperature), split and rebalance, six models with Optuna, inference"/></a>
</p>

<p align="center">
  <a href="https://github.com/Kartikey-cs/ai-ml-pbl/blob/main/model_selection.py"><img src="assets/ml-leaderboard.svg" width="100%" alt="F1 per model before and after Optuna tuning: XGBoost best at 0.804"/></a>
</p>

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

### MazeQuest &nbsp;·&nbsp; [repo](https://github.com/Kartikey-cs/maze)

A maze game in C and C++ (raylib). Mazes come from a DFS backtracker, live in an adjacency-list graph on hand-written queue/stack/min-heap structures, and are checked with BFS and DFS. Players get Elo-style ratings, an adaptive mode picks mazes that suit them, and you can race BFS, DFS, Dijkstra and A\* on the same maze:

<p align="center">
  <a href="https://github.com/Kartikey-cs/maze/blob/main/include/maze_solvers.hpp"><img src="assets/race-bfs.svg" width="24%" alt="BFS solving the maze: explores 153 cells, finds a 38-step path"/></a>
  <a href="https://github.com/Kartikey-cs/maze/blob/main/include/maze_solvers.hpp"><img src="assets/race-dfs.svg" width="24%" alt="DFS solving the maze: explores 135 cells, finds a 104-step path"/></a>
  <a href="https://github.com/Kartikey-cs/maze/blob/main/include/maze_solvers.hpp"><img src="assets/race-dijkstra.svg" width="24%" alt="Dijkstra solving the maze: explores 153 cells, finds a 38-step path"/></a>
  <a href="https://github.com/Kartikey-cs/maze/blob/main/include/maze_solvers.hpp"><img src="assets/race-astar.svg" width="24%" alt="A* solving the maze: explores 90 cells, finds a 38-step path"/></a>
</p>

#### Play the community maze

Everyone moves the same dot: click an arrow, press **Create** on the issue, and a bot moves it.

<p align="center">
  <img src="game/board-1.svg" alt="Community maze board" width="300"/>
</p>

<p align="center">
  <a href="https://github.com/Kartikey-cs/Kartikey-cs/issues/new?title=maze%7Cup&body=Just%20press%20%2A%2ACreate%2A%2A%20below%20and%20don%27t%20change%20the%20title.%0A%0AA%20bot%20will%20make%20the%20move%20within%20about%20a%20minute%2C%20reply%20here%20and%20close%20this%20issue.%20The%20board%20image%20can%20take%20a%20few%20minutes%20to%20refresh."><img src="https://img.shields.io/badge/%E2%96%B2-UP-4FD1C5?style=for-the-badge" alt="Move up"/></a>
  <br/>
  <a href="https://github.com/Kartikey-cs/Kartikey-cs/issues/new?title=maze%7Cleft&body=Just%20press%20%2A%2ACreate%2A%2A%20below%20and%20don%27t%20change%20the%20title.%0A%0AA%20bot%20will%20make%20the%20move%20within%20about%20a%20minute%2C%20reply%20here%20and%20close%20this%20issue.%20The%20board%20image%20can%20take%20a%20few%20minutes%20to%20refresh."><img src="https://img.shields.io/badge/%E2%97%80-LEFT-4FD1C5?style=for-the-badge" alt="Move left"/></a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/Kartikey-cs/Kartikey-cs/issues/new?title=maze%7Cright&body=Just%20press%20%2A%2ACreate%2A%2A%20below%20and%20don%27t%20change%20the%20title.%0A%0AA%20bot%20will%20make%20the%20move%20within%20about%20a%20minute%2C%20reply%20here%20and%20close%20this%20issue.%20The%20board%20image%20can%20take%20a%20few%20minutes%20to%20refresh."><img src="https://img.shields.io/badge/RIGHT-%E2%96%B6-4FD1C5?style=for-the-badge" alt="Move right"/></a>
  <br/>
  <a href="https://github.com/Kartikey-cs/Kartikey-cs/issues/new?title=maze%7Cdown&body=Just%20press%20%2A%2ACreate%2A%2A%20below%20and%20don%27t%20change%20the%20title.%0A%0AA%20bot%20will%20make%20the%20move%20within%20about%20a%20minute%2C%20reply%20here%20and%20close%20this%20issue.%20The%20board%20image%20can%20take%20a%20few%20minutes%20to%20refresh."><img src="https://img.shields.io/badge/%E2%96%BC-DOWN-4FD1C5?style=for-the-badge" alt="Move down"/></a>
</p>

<!-- MAZE:START -->
<p align="center"><sub>last: <a href="https://github.com/Kartikey-cs">@Kartikey-cs</a> left (moved) &nbsp;·&nbsp; top movers: <a href="https://github.com/Kartikey-cs">@Kartikey-cs</a> 2</sub></p>
<!-- MAZE:END -->

### raylib-test &nbsp;·&nbsp; [repo](https://github.com/Kartikey-cs/raylib-test)

My sandbox fork of [raylib](https://github.com/raysan5/raylib), the C game-programming library behind MazeQuest's graphics.

## Stats

<p align="center">
  <img height="165" src="https://github-readme-stats.vercel.app/api?username=Kartikey-cs&show_icons=true&theme=transparent&hide_border=true&title_color=4FD1C5&icon_color=4FD1C5&text_color=8b949e&count_private=true" alt="GitHub stats"/>
  <img height="165" src="https://github-readme-stats.vercel.app/api/top-langs/?username=Kartikey-cs&hide=jupyter%20notebook,makefile&layout=compact&theme=transparent&hide_border=true&title_color=4FD1C5&text_color=8b949e" alt="Top languages"/>
</p>

<p align="center">
  <a href="https://leetcode.com/u/kartikey_cs/"><img src="assets/leetcode.svg" width="100%" alt="LeetCode stats for kartikey_cs: problems solved by difficulty, languages and a year of activity"/></a>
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
