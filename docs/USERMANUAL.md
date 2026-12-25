# Blind Evaluator V2.0 — User Manual

Practical guide for **blind and partially blind teachers** and **sighted assistants** using Blind Evaluator V2.0 via the **Web Console** or the **Standalone CLI Voice Assistant**.

---

## 1. Getting Started

### Option A: Web Console (Recommended)

1. Start the backend server from the project root:

   ```bash
   python -m uvicorn backend.app:app --reload --host <YOUR_HOST> --port <YOUR_PORT>
   ```

2. Start the frontend console in a second terminal:

   ```bash
   cd frontend
   npm run dev
   ```

3. Open `http://localhost:<FRONTEND_PORT>` in your browser.
4. On first load, the **Welcome Banner** displays and speaks the quick-start guide.
   - Press **Spacebar** or click the dismiss button to stop the greeting and enter the dashboard.
5. Press **Spacebar** (or click the floating microphone button in the bottom-right corner) to start recording a voice command; press **Spacebar** again to stop and submit it.
   - You can also click the **keyboard icon** next to the microphone to type any command manually.

### Option B: Standalone CLI Voice Assistant (Terminal Only)

Runs offline using your computer's local microphone and speakers:

```bash
python -m backend.voice.local_voice_assistant
```

- On launch, the assistant greets you with: *"Welcome to Blind Evaluator. This is a voice-controlled evaluation system..."*
- It automatically loops and prompts *"Listening for your command"* — speak clearly when prompted (no Spacebar needed in CLI mode).
- Say **`stop`** to exit.

---

## 2. Step-by-Step Voice Evaluation Workflow

### Scan for Answer Sheets

- **Say:** `"scan files"`
- Lists all supported files (`.txt`, `.pdf`, `.docx`) found in `data/answer_sheets/` with their index numbers.

### Open a File

- **Say:** `"open file 1"` *(or any file number)* — or `"open latest file"` to open the most recently modified sheet.
- Loads student details, parses sections/questions/answers, restores any saved marks from SQLite, and auto-loads the matching subject answer key.

### Navigate Between Questions

- **Say:** `"next"` — move to the next question.
- **Say:** `"previous"` — move to the previous question.
- **Say:** `"question 5"` or `"go to question 5"` — jump directly to a specific question.
- **Say:** `"repeat"` — repeat the last spoken announcement.
- **Say:** `"where am i"` or `"current question"` — hear the current section, question number, and marks.

### Read & Check Student Answers

- **Say:** `"answer"` or `"read answer"` — hear the student's answer for the active question.
- **Say:** `"load answer key"` — manually reload the subject answer key (auto-loaded on file open).
- **Say:** `"check answer"` — compare the student's answer with the expected answer key. Reports combined similarity (`60%` keyword match + `40%` fuzzy match), matched/missing keywords, and suggested marks.
- **Say:** `"attended questions"` — list attempted vs. skipped questions.

### Assign, Add, or Reduce Marks

All mark updates require confirmation (`"yes"` or `"no"`) and are validated against section limits (Section A: max `3`, Section B: max `5`, Section C: max `10`) and Best-of-N rules (A: best `5/7`, B: best `5/7`, C: best `2/3`, total `60`):

- **Give marks:** `"give 3 marks"` → confirm with `"yes"` or cancel with `"no"`.
- **Add marks:** `"add 2 marks"` → confirm with `"yes"` or cancel with `"no"`.
- **Reduce marks:** `"reduce 1 mark"` → confirm with `"yes"` or cancel with `"no"`.
- **View marks:** `"show marks"` (current question) or `"total marks"` (overall total).

### Check Progress & Finish Evaluation

- **Say:** `"status"` — hear how many questions are graded and percentage complete.
- **Say:** `"summary"` — hear section-wise marks and Best-of-N totals.
- **Say:** `"finish evaluation"` — calculate and save the final Best-of-N score, percentage, and grade (`O`, `A`, `B`, `C`, `D`, or `F`).
- **Say:** `"show result"` — re-read the saved final result.

### Revaluate a Question & View Audit History

Works even after finishing evaluation; every change is logged in SQLite (`revaluation_audit`):

- **Say:** `"revaluate 1"` *(or question number)* → assistant reads current marks and evidence, then asks confirmation.
- **Say:** `"yes"` → **Say:** `"give 2 marks"` (or `"add"`/`"reduce"`) → confirm with `"yes"`.
- **Say:** `"no"` at any point to cancel.
- **Say:** `"show history"` — hear recorded mark changes, reasons, similarity scores, and dates.

### Export Reports

- **Say:** `"export excel"` — generates/downloads an `.xlsx` evaluation report (Web Console triggers download automatically).
- **Say:** `"export pdf"` — generates/downloads a `.pdf` result certificate.
- **Say:** `"print result"` — opens the print-ready HTML scorecard view.

### Help & Exit

- **Say:** `"help"` — reads the first command category.
- **Say:** `"more commands"` — cycles to the next category.
- **Say:** `"stop"` — stops the voice assistant.

---

## 3. Complete Voice Command Reference (34 Intents)

| Category | Commands |
| --- | --- |
| **Files (5)** | `scan files`, `open file <n>`, `open latest file`, `read file`, `close file` |
| **Navigation (4)** | `next`, `previous`, `repeat`, `question <n>` |
| **Reading & Answer Key (4)** | `answer`, `check answer`, `load answer key`, `attended questions` |
| **Marks (5)** | `give <n> marks`, `add <n> marks`, `reduce <n> marks`, `show marks`, `total marks` |
| **Evaluation Status (4)** | `where am i`, `current question`, `status`, `summary` |
| **Results (2)** | `finish evaluation`, `show result` |
| **Revaluation (2)** | `revaluate <n>`, `show history` |
| **Exports (3)** | `export excel`, `export pdf`, `print result` |
| **System & Confirm (5)** | `help`, `more commands`, `yes`, `no`, `stop` |

---

## 4. Web Console Guide (For Sighted Assistants)

### Main Views (Switched Automatically by Voice or Controls)

| View | Purpose |
| --- | --- |
| **File Browser** | Lists discovered `.pdf`, `.docx`, and `.txt` answer sheets with file-type thumbnails |
| **Workspace** | Active question, student answer, marking controls, and navigation |
| **Check Answer** | Side-by-side expected vs. student answer, similarity %, matched/missing keywords, and suggested marks |
| **Summary** | Color-coded question matrix, section breakdown, and attended/skipped tracking |
| **Result** | Final Best-of-N totals, grade badge, and **Excel / PDF / Print** export buttons |
| **Revaluation** | Update marks with a written reason and inspect the full audit trail |

### Keyboard Shortcuts

*(Active whenever focus is not inside a text input/textarea and no Ctrl/Alt/Meta modifier is held.)*

| Key | Action |
| --- | --- |
| `Space` | Start / stop microphone recording (or dismiss Welcome Banner on load) |
| `ArrowRight` | Next question |
| `ArrowLeft` | Previous question |
| `C` | Check answer against answer key |
| `0`–`9` *(or Numpad)* | Assign `0`–`9` marks to current question |
| `T` | Assign `10` marks to current question |
| `H` | Announce keyboard shortcut help |

### Accessibility Controls (Settings Menu in Dashboard)

All preferences are saved automatically in browser `localStorage`:

- **Light / Dark Theme**: Warm greige light mode and warm charcoal dark mode.
- **Large Font Mode**: Scales text up across the interface.
- **Zoom Toggle**: Cycles `100%` → `115%` → `130%`.
- **Eye Protection Mode**: Soft warm amber screen filter.
- **Magnifier Glass**: Scales and previews hovered elements and labels.
- **Read Aloud on Hover/Focus**: Speaks button, link, and input labels via browser speech synthesis.
- **Speech Volume & Speed**: Applied to speech playback.

---

## 5. Troubleshooting

### Microphone Not Working (Web Console)

- Confirm your browser has microphone permission enabled.
- On deployed web apps, ensure the site uses **HTTPS** (browsers block microphone access over plain HTTP except on `localhost`).
- Use the **keyboard icon** in the bottom-right corner to run typed commands as a fallback.

### Microphone Not Detected (CLI Mode)

- List audio input devices:

  ```bash
  python -c "import sounddevice; print(sounddevice.query_devices())"
  ```

- Update `MICROPHONE_DEVICE_INDEX` in `backend/voice/speech_to_text.py` to match your active microphone.

### No Sound / Speech Output

- **Locally**: Ensure your desktop speakers are unmuted (`pyttsx3` plays on the backend machine).
- **Remotely**: The frontend automatically falls back to browser **Web Speech API (`window.speechSynthesis`)**; check that the browser tab is not muted.

### Commands Not Recognized

- Speak clearly with minimal background noise.
- If a word is consistently misheard, check the word-boundary fixes in `backend/voice/command_normalizer.py` or aliases in `backend/voice/command_aliases.py`.

### Database Errors

- Ensure `data/` exists and initialize missing tables with:

  ```bash
  python -m backend.db.init_db
  ```

---

## 6. Support

For issues or feedback:

- **Email**: farhannazimfnz@gmail.com
- **Repository**: https://github.com/fnz78/Blind_Evaluator_V2.0
