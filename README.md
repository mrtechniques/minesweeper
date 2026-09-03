# Minesweeper Collection

A collection of Minesweeper games built in Python using **Pygame**, ranging from a classic terminal-configured version to a modern, explosive, feature-packed edition.

---

## 📁 Files in this Folder

| File | Name | Description |
| :--- | :--- | :--- |
| [`mine.py`](mine.py) | **Classic Minesweeper** | Simple, customizable grid with terminal prompts, recursive flood-fill tile reveals, right-click flagging, and adjacent mine counters. |
| [`mine2.py`](mine2.py) | **Minesweeper: Explosive Edition** | Modern dark-themed UI, difficulty presets, guaranteed safe first click, screen-shake & explosion flash, win celebration confetti, chording, and hints. |

---

## 🛠️ First-Time Installation & Prerequisites

Both games require Python (version 3.8 or newer recommended) and the **Pygame** library.

### 1. Open Terminal / PowerShell
Open PowerShell or Command Prompt and navigate to directory:


### 2. Install Required Dependencies
Run the following command in your terminal:
```powershell
pip install pygame
```

---

## 🚀 How to Run

### Running Version 1: Classic Minesweeper (`mine.py`)
```powershell
python mine.py
```
* On launch, the terminal will prompt you to enter:
  * **Rows** (e.g., `10`)
  * **Columns** (e.g., `10`)
  * **Mines** (e.g., `15`)
* The Pygame window opens displaying the generated grid.

### Running Version 2: Modern "Explosive Edition" (`mine2.py`)
```powershell
python mine2.py
```
* Launches directly into a sleek start menu with difficulty buttons and custom inputs—no terminal setup needed.

---

## 🎮 Controls & Gameplay

### Common Controls
* **Left Click**: Reveal a closed cell.
* **Right Click**: Place or remove a flag (🚩) on suspected mines.
* **R Key**: Restart current game when Game Over / Won.

### Special Features in Version 2 (`mine2.py`)
* **Difficulty Presets**:
  * **Easy**: 9 × 9 grid with 10 mines.
  * **Medium**: 16 × 16 grid with 40 mines.
  * **Hard**: 16 × 30 grid with 99 mines.
  * **Custom**: Set your own row, column, and mine parameters.
* **Guaranteed Safe Start**: Mines are generated only *after* your first click, guaranteeing that the first clicked cell and its 8 surrounding neighbors are 100% safe.
* **Chording**: Left-click an already-revealed number tile whose surrounding flags match the number to automatically reveal all remaining adjacent unflagged cells.
* **Hint Button**: Click the top-right **HINT** button to reveal a guaranteed safe tile or flag a hidden mine (adds a 10-second time penalty).
* **Visual Effects**: Screen shake and red flash on mine detonation; confetti particle system on mission victory.
* **Win Streak & High Scores**: Automatically tracks best completion times per difficulty and consecutive win streaks.
