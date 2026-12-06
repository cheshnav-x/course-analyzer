# Course Score Analyzer

A lightweight web application built with **FastAPI** and **vanilla HTML/CSS/JavaScript** to track assessment components across courses, forecast required scores on remaining weight, compute credit-weighted semester averages, and save or reload setups via JSON.

Note: Hosted on a free tier—the first load after inactivity may take up to a minute to spin up.

## Features

- **Course & Component Tracking:** Add or remove courses and individual assessment components (midterms, labs, assignments, end-exams) with custom weights, marks obtained, and maximum marks.
- **Target Score Calculator:** Set a target percentage per course to see how much percentage is needed across the remaining uncompleted weight (or whether the target is already met or out of reach).
- **Credit-Weighted Semester Average:** Aggregates weighted course scores by credit count while warning on invalid `max_marks` (`<= 0`) or component weights exceeding `100%`.
- **JSON Export & Import:** Download your course and score configuration as `course-scores.json` and load it back anytime.

## Project Structure

```text
course-analyzer/
├── main.py            # FastAPI backend and score/target calculation logic
├── static/
│   └── index.html     # Interactive single-page UI
└── .gitignore
