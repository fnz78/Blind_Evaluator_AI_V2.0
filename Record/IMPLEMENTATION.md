# 6 IMPLEMENTATION

The implementation of the "Blind Evaluator AI" system is executed through a local client-server architecture designed to operate entirely offline. This structural design ensures that student personal records and academic evaluations are kept confidential on the host computer. The codebase is divided into a python-based FastAPI backend server, which manages AI inference, text processing, and database transactions, and a React frontend application, which displays the high-contrast dashboard. The deployment uses virtualised Python environments and local package dependencies to avoid system clashes and to simplify local compilation.

## 6.1 TOOLS AND SCRIPTS FOR IMPLEMENTATION

The implementation of "Blind Evaluator AI" relies on a combination of programming languages, execution frameworks, utility scripts, real-time speech processing engines, client dashboard components, database management tools, and integrated development environments. The system tools and implementation scripts are systematically categorised below according to their functional layer, script name, purpose, and implementation details.

### 6.1.1 Frontend Presentation Tools and Scripts

The frontend user interface is built as a single-page application (SPA) focused on visual accessibility, high contrast, real-time status tracking, and seamless voice interaction. The primary frontend tools, build scripts, and core application files include:

* **Node Package Manager (npm Scripts)**: Defined within `frontend/package.json`, standard command-line scripts manage compilation, development, and static analysis:
  * `npm run dev` (`vite`): Launches the local Vite development server on port `5173` with Hot Module Replacement (HMR) to provide immediate visual feedback during interface development.
  * `npm run build` (`tsc -b && vite build`): Executes strict TypeScript type-checking (`tsc`) across all component interfaces followed by Vite production bundling to compile optimized static assets.
  * `npm run lint` (`oxlint`): Executes the Oxlint static analysis engine to inspect React components and TypeScript files for syntactical issues and code quality standards.
  * `npm run preview` (`vite preview`): Serves the compiled production bundle locally for pre-deployment verification.
* **React 19 Framework and TypeScript (`tsc`)**: Form the core presentation framework. React handles component lifecycle rendering, while TypeScript (`typescript ~6.0.2`) enforces compile-time type safety across UI props, state interfaces, and API response payloads.
* **Vite Build Tool (`vite ^8.1.1`)**: Serves as the frontend bundler and local development server, providing fast module compilation and optimized production script bundling.
* **Tailwind CSS Styling Engine (`@tailwindcss/vite ^4.3.2`)**: Provides utility-first styling to generate high-contrast visual themes, custom typography, glowing status matrix indicators, and responsive grid layouts tailored for partially blind users.
* **Core Application Frontend Scripts**:
  * `frontend/src/main.tsx`: The client application entry point that bootstraps the React application into the DOM root element.
  * `frontend/src/App.tsx`: The root component managing application routing, theme contexts, and top-level layout wrappers.
  * `frontend/src/pages/Dashboard.tsx`: Renders the main evaluation console, displaying live student details, active questions, and glowing question status matrices.
  * `frontend/src/pages/Results.tsx`: Displays computed grading results, section breakdown totals, percentage calculations, and export action triggers.
  * `frontend/src/pages/Settings.tsx`: Provides accessibility options for customizing global font scaling, TTS speech rates, and theme contrast settings.
  * `frontend/src/contexts/VoiceContext.tsx`: Implements the React Context API to manage global voice listening states, spacebar push-to-talk keypress listeners, and TTS audio playback coordination.
  * `frontend/src/services/api.ts`: Utilizes `Axios` (`axios ^1.18.1`) to execute HTTP REST requests to the FastAPI backend API endpoints.

### 6.1.2 Backend Framework, Database, and Processing Tools

The backend service layer handles business logic, database operations, document text extraction, and report compilation. The primary backend tools, dependencies, and execution scripts comprise:

* **Python 3.10+ Runtime Environment**: Serves as the core programming language environment, leveraging asynchronous processing and strong typing capabilities.
* **FastAPI Web Framework (`fastapi >=0.111.0`)**: Operates as the REST API gateway layer. It utilizes `Pydantic` (`pydantic >=2.7.0`) for request/response model validation and `python-multipart` for handling multipart audio stream uploads across sixteen dedicated API endpoints.
* **Uvicorn ASGI Server (`uvicorn >=0.30.1`)**: Acts as the Asynchronous Server Gateway Interface running on `http://localhost:8000`, routing incoming HTTP requests from the React frontend to backend controller functions.
* **Relational Database Engine & ORM (`SQLite` & `SQLAlchemy >=2.0.31`)**: Provides serverless local persistence via SQLite 3. SQLAlchemy manages ORM entity mappings, SQL queries, transaction management, and schema migrations across five core tables (`students`, `evaluations`, `sessions`, `final_results`, `revaluation_audit`).
* **Document Parsing Tools (`PyMuPDF`, `python-docx`, `Tesseract OCR`, `Poppler`)**:
  * `PyMuPDF` (`pymupdf >=1.28.0`): Extracts text, structural layouts, and metadata from digital PDF answer sheets.
  * `python-docx` (`python-docx >=1.1.2`): Parses Microsoft Word documents to extract structured question and answer blocks.
  * `Tesseract OCR` & `pdf2image`/`Poppler`: Converts scanned paper answer sheets and image-only PDF pages into machine-readable text.
* **Reporting & Export Tools (`pandas`, `openpyxl`, `reportlab`)**:
  * `pandas` (`>=2.2.2`) & `openpyxl` (`>=3.1.5`): Compiles evaluation tables and exports formatted Excel marksheets (`.xlsx`).
  * `ReportLab` (`>=5.0.0`): Compiles print-ready, accessible PDF grade certificates (`.pdf`) containing marks breakdowns and revaluation audit histories.
* **Backend Application and Utility Scripts**:
  * `backend/main.py` / `backend/app.py`: Main backend server entry points configuring FastAPI routes, CORS middleware, and application lifecycle events.
  * `backend/db/database.py` & `backend/db/models.py`: Establishes SQLite database connection engines, session factories, and SQLAlchemy table entities.
  * `backend/db/session_manager.py`: Implements crash-recovery logic by auto-saving active evaluation progress.
  * `backend/evaluation/result_engine.py`: Implements "Best of N" question selection scoring rules and grade boundary assignments.
  * `backend/evaluation/revaluation_engine.py`: Processes post-finish score adjustments, section validation, and audit logging.
  * `scripts/create_tables.py`: Database initialization script executed via command line (`python scripts/create_tables.py`) to create database tables and indexes.
  * `scripts/check_tables.py` & `scripts/check_db.py`: Database verification scripts executed to inspect schema integrity, list database tables, and audit recorded evaluation entries.

### 6.1.3 Real-Time Processing Tools and Speech Scripts

Real-time processing manages low-latency microphone audio capture, offline speech-to-text transcription, fuzzy intent matching, and verbal audio feedback. The specialized real-time processing tools and implementation scripts include:

* **Faster-Whisper Speech Recognition Engine (`faster-whisper >=1.0.3`)**: Performs offline speech-to-text (STT) inference using CTranslate2-optimized Whisper models, delivering sub-second transcription accuracy on local CPUs without requiring external cloud connectivity.
* **Sound Device Audio Capture (`sounddevice >=0.4.6` & `numpy >=1.26.4`)**: Captures real-time audio streams directly from the host microphone into NumPy array memory buffers for streaming to the STT engine.
* **RapidFuzz Intent Recognition Engine (`rapidfuzz >=3.9.4`)**: Applies fuzzy string matching and token similarity algorithms to resolve transcribed phrases against twenty-nine defined system voice intents, accommodating speaker accents and minor speech variations.
* **Dual Text-to-Speech (TTS) Pipeline (`pyttsx3` & HTML5 `SpeechSynthesis`)**:
  * `pyttsx3` (`pyttsx3 >=2.90`): Generates offline verbal auditory feedback in standalone terminal execution environments.
  * HTML5 `SpeechSynthesis` API: Executes client-side speech synthesis within the React web dashboard, providing immediate verbal confirmations directly through the browser.
* **Real-Time Engine Implementation Scripts**:
  * `backend/voice/local_voice_assistant.py`: Standalone real-time voice loop script executed via `python -m backend.voice.local_voice_assistant` to operate the assistant in pure offline console mode.
  * `backend/voice/speech_to_text.py`: Manages audio buffer ingestion and Faster-Whisper model inference calls.
  * `backend/voice/intent_engine.py` & `fuzzy_matcher.py`: Performs phrase parsing, keyword extraction, command alias resolution, and intent categorization.
  * `backend/voice/action_engine.py`: Routes decoded voice intents to system action handlers (e.g. `GIVE_MARKS`, `NEXT_QUESTION`, `REVALUATE`, `READ_ANSWER`).
  * `backend/voice/text_to_speech.py`: Synthesizes spoken response strings into audio output.

### 6.1.4 Integrated Development Environment (IDE), Build, and Configuration Tools

The software development lifecycle, code compilation, version tracking, and environment management rely on standard software engineering tools:

* **Visual Studio Code (VS Code IDE)**: Serves as the primary Integrated Development Environment for code editing, debugging, and project organization across Python backend files and React TypeScript frontend components. Configured with workspace settings (`.vscode/settings.json`) for automated code formatting and linting.
* **Antigravity AI Coding Assistant**: Functions as an agentic AI development environment developed by Google DeepMind, integrated with the primary IDE to assist with automated code refactoring, test verification, system architectural alignment, and academic documentation generation.
* **Git Version Control System**: Manages source code version tracking, branch management, commit history, and remote synchronization with GitHub (`https://github.com/fnz78/Blind_Evaluator_AI_V2.0.git`).
* **Python Virtual Environment (`venv`)**: Isolates project dependencies locally within the `venv/` directory, preventing library version conflicts with system-level Python installations. Dependencies are installed using `pip install -r requirements.txt`.
* **Environment Configuration Files (`.env`)**: Stores runtime settings, backend server URLs (`http://localhost:8000`), local database paths (`sqlite:///data/blind_evaluator.db`), and feature flags without exposing hardcoded configurations.
* **Static Analysis and Quality Tools (`Oxlint` & TypeScript Compiler)**: Enforces code quality, static type verification, and syntax validation across JavaScript/TypeScript files during development and build pipelines.

