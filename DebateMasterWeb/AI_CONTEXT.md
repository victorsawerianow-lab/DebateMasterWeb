# DebateMaster Web - AI Context & Handoff Document

Welcome, AI Assistant! If you are reading this, your task is to continue the development of DebateMaster Web. This document contains everything you need to know about the project\'s architecture, stack, database, and what has been built so far.

## 1. Project Goal & Cognitive Blueprint

**DebateMaster Web** is the ultimate suite for competitive debate training (focused heavily on the British Parliamentary / WUDC format). It helps debaters prepare cases, execute speeches, track their flow during a round, generate random motions, and analyze their performance over time.

***CRITICAL CONTEXT FOR AIs***: Before continuing development, you MUST read the `soul_file_v2.md` located in the project root. This file contains the "Cognitive App Blueprint" which outlines the strict architectural and pedagogical constraints for the platform. This includes:

- The non-transitive pairwise matrices.
- The 0-1 Plausibility Slider spectrum (mitigation vs destruction).
- The Matter Bank incentive mapping.
- The OIV AI persona directives.

## 2. Tech Stack

- **Backend framework**: Python 3 / Flask
- **Database**: SQLite (`instance/debate_master.db`) managed via Flask-SQLAlchemy
- **Frontend**: HTML5, Vanilla JavaScript, Tailwind CSS (via CDN)
- **Icons**: FontAwesome 6 (via CDN)
- **Extra tools**: HTMX & Chart.js loaded but lightly used. Heavy reliance on standard browser APIs (LocalStorage, Native HTML5 Drag and Drop).

## 3. Database Schema (`models.py`)

- `Motion`: Stores debate motions (columns: text, category, difficulty, year, info_slide, language, competition). *Note: The `competition` column was recently added via a manual SQLite ALTER TABLE command to fix an OperationalError.*
- `DebateRound`: For analytics. Tracks date, motion, position (OG/OO/CG/CO), role, result, speaker_points, problems, and general notes.
- `JudgingSession`: For tracking rounds the user has judged.
- `ProblemTag`: Tags used to categorize feedback on rounds (Style, Content, Strategy, Teamwork).

## 4. Completed Features (Core Modules)

### A. Prep Room (`/prep`)

A smart 15-minute preparation interface. It features a gated 4-phase workflow (Scope -> Targets -> Strategy -> Build) allowing debaters to characterize the debate and build arguments. When finished, it exports data to `localStorage` under the key `debatePrepData` and navigates the user to the Speech Canvas.

### B. Speech Canvas (`/speech/<role>`)

A highly specialized WUDC template view that changes layout dynamically based on the requested `role` variable.

- **PM / LO (Opening Firsts)**: Setup UI, Constructive Canvas, Pre-emption blocks.
- **DPM / DLO (Deputies)**: Worldview, Tiered Rebuttal checklists, Rebuilding Canvas, Final Weigh-Up.
- **MG / MO (Members)**: Opening tracker (anti-knifing), Extension Setup dropdowns, Linear flow canvas.
- **GW / OW (Whips)**: Features an **Active System Filter (Custom NLP warning)** written in JS that debounces user input and turns textarea text red if it detects danger phrasing like "fundamentally new", warning the Whip against WUDC rule violations.

### C. Digital Flow (`/flow`)

An interactive, 4-column (OG, OO, CG, CO) Kanban-style digital flow sheet.

- **Card-Based Tracking**: Users add text blocks ("cards" that act like post-its) that auto-expand.
- **Hotkeys**: Pressing `<Alt>` + `1-4` instantly drops a new card in the corresponding team\'s column.
- **Drag & Drop**: Native HTML5 draggable interface to move cards around.
- **Color Palettes**: Cards can be marked as Default (White), Winning (Green), Clash (Yellow), or Dropped (Red strikethrough).
- **Weighing Bucket**: A dropzone at the bottom. Dropping a winning card into the bucket *duplicates* it there, allowing debaters to isolate their strongest points for final comparisons.

### D. Motion Randomizer (`/motions`)

Allows filtering of motions by category, difficulty, and competition. Uses HTMX/Vanilla JS to query `/motions/generate` dynamically.

### E. Judge Mode (`/judge`)

A digital ballot, flowchart, and verbal adjudication builder featuring Plausibility Sliders and a 4x4 Pairwise Matrix as outlined in the soul blueprint.

### F. Master Analyzer Dashboard (`/dashboard`)

Aggregating data from `DebateRound` to show win rates, average speaker points, and chart frequent `ProblemTag` occurrences.

### G. Feed Inputer (`/feedback` / `/rounds`)

A form to log new `DebateRound` and `JudgingSession` objects into the database.

### H. Matter Bank (`/matter`)

A specific repository for logging strategic actor incentives, structurally rejecting pure historical fact memorization.

## 5. Verification & Completion Status

All core features outlined in the `soul_file_v2.md` blueprint have been implemented and strictly verified via an autonomous End-to-End WUDC Simulation test.

- The Prep Room state machine correctly gates debaters.
- The Whips speech canvas actively uses NLP regex to warn about WUDC rule violations (fundamentally new points).
- The Digital Flow drag-and-drop mechanics and localized Weighing Bucket operate cleanly.
- The 4x4 Pairwise Matrix mathematically adjudicates isolated clashes based on 0-1 plausibility ranges on the dashboard.
- The UI features Human-Scale optimizations: textareas auto-expand and start at massive minimum heights (e.g. 400px+) to accommodate tournament-volume speech notes without interior scrollbars.

**Status:** The core architectural map is 100% complete. Future work should branch into cloud database migration (e.g., PostgreSQL), user authentication, or real-time WebSockets.

## 6. Development Notes

- **App Factory Pattern**: `app.py` uses `create_app()` instead of a global `app` variable. Tests must import `create_app()`.
- **CSS**: We are overriding Tailwind defaults occasionally with vanilla `<style>` tags in templates (e.g., custom scrollbars, animations).
- **No Build Step**: JS and CSS are inline or CDN. No npm/webpack necessary for this workflow.

*Read this file fully before starting a new task to ensure continuity!*
