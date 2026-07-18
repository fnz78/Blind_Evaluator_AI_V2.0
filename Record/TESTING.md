# 5 TESTING

The testing phase of the "Blind Evaluator AI" system is structured to verify functional accuracy, offline security, and accessibility compliance across all system components. Given that the platform is specifically designed to enable visually impaired educators to assess student examinations autonomously, the testing strategy focuses on validating hands-free voice control, text extraction pipelines, evaluation calculation rules, and database reliability. A comprehensive suite of automated and semi-automated test scripts is maintained within the `tests/` directory of the repository to execute verification at multiple operational levels. This ensures that individual modules function accurately in isolation, inter-module communication remains consistent, and the end-to-end user experience provides low latency and clear spoken feedback.

## 5.1 UNIT TESTING

Unit testing isolates and validates individual modules, functions, and algorithmic components to ensure correctness before integration into the larger pipeline. Specific unit testing procedures across core system modules include:

* **Voice Infrastructure and Intent Recognition Module (`backend/voice`)**: Tested using `tests/test_voice.py`, `tests/test_intents.py`, `tests/test_number_extraction.py`, `tests/test_mic.py`, and `tests/test_tts.py`. Testing verifies microphone audio stream ingestion into NumPy memory buffers (`test_mic.py`), offline speech-to-text transcription using Faster-Whisper models (`test_voice.py`), fuzzy intent matching against twenty-nine recognized voice commands using RapidFuzz string distance algorithms (`test_intents.py`), integer extraction from spoken number strings (`test_number_extraction.py`), and offline TTS audio rendering loops using `pyttsx3` (`test_tts.py`).
* **Document Parser and OCR Module (`backend/parser` and `backend/ocr`)**: Tested using `tests/test_question_parser.py`, `tests/test_pdf_reader.py`, `tests/test_docx_reader.py`, `tests/test_pdf.py`, `tests/test_tesseract.py`, and `tests/test_poppler.py`. Testing validates regex-based student detail extraction, section segmentation (A, B, C), individual question and answer block isolation, and Optical Character Recognition (OCR) accuracy on scanned paper sheets using PyMuPDF, python-docx, pdf2image, Poppler, and Tesseract OCR.
* **File Discovery Engine Module (`backend/file_engine`)**: Tested using `tests/test_file_discovery.py`. Testing verifies directory scanning logic for supported formats (`.txt`, `.pdf`, `.docx`), file indexing, sorting by last-modified timestamps, and active numeric index mapping (e.g. mapping "file 1" to an absolute file path).
* **Marks Evaluation Engine Module (`backend/evaluation`)**: Tested using `tests/test_phase8.py`, `tests/test_phase9.py`, and `tests/test_phase10.py`. Testing validates "Best of N" selection rules, section mark ceilings (Section A maximum 3 marks, Section B maximum 5 marks, Section C maximum 10 marks), percentage scaling, letter grade boundary assignments (O, A, B, C, D, F), and text similarity scoring against subject answer keys using RapidFuzz.
* **Relational Persistence Module (`backend/db`)**: Tested using `tests/test_db_connection.py`, `tests/test_insert.py`, `tests/test_tables.py`, and `tests/test_phase5a.py`. Testing verifies SQLite database connection initialization, SQLAlchemy ORM entity instantiation, CRUD transactions across five schema tables (`students`, `evaluations`, `sessions`, `final_results`, `revaluation_audit`), and foreign key constraint enforcement.

## 5.2 INTEGRATION TESTING

Integration testing evaluates interaction boundaries between distinct system layers, verifying data communication, stateless API gateway reliability, and database state synchronisation:

* **REST API Gateway and Endpoint Routing Module (`backend/api` and `backend/routes`)**: Tested using `tests/test_api.py` via FastAPI's `TestClient` framework. Testing simulates complete HTTP request/response workflows without launching a live network server, validating all sixteen API endpoints (`/api/files`, `/api/files/open`, `/api/session`, `/api/evaluation/marks`, `/api/revaluation/update`, `/api/result/calculate`, `/api/export/excel`, `/api/export/pdf`). The suite verifies correct HTTP status codes (200 OK, 400 Bad Request, 404 Not Found) and JSON response payloads.
* **Evaluation Engine and Database Persistence Coupling (`backend/evaluation` <-> `backend/db`)**: Tested using `tests/test_phase10_final.py` and `tests/test_api.py`. Testing verifies that marks assigned during voice interactions successfully update `evaluations` database records, trigger progress session auto-saving in `sessions`, and automatically append immutable modification logs into `revaluation_audit`.
* **Frontend-Backend Interface Synchronisation (`frontend/src` <-> `backend/api`)**: Evaluates `frontend/src/services/api.ts` REST request pipelines. Testing ensures that client user interface triggers (such as spacebar push-to-talk microphone activation, marks entries, revaluation requests, and document export downloads) transmit validated JSON payloads to FastAPI routes and correctly update the high-contrast React dashboard state.

## 5.3 SYSTEM TESTING

System testing evaluates the application as a unified, end-to-end operational system, ensuring that voice input, business logic, persistence, and auditory feedback components coordinate seamlessly under real-world conditions:

* **Offline Voice-to-Speech Closed Loop**: Tested using `tests/test_voice_loop.py` and `tests/test_audio_after_mic.py`. Testing validates the end-to-end interaction loop: user holds spacebar hotkey -> `sounddevice` captures microphone audio -> `Faster-Whisper` transcribes speech offline -> `intent_engine` decodes intent -> `action_engine` executes evaluation state changes -> `SQLAlchemy` writes to `SQLite` -> HTML5 `SpeechSynthesis` speaks verbal confirmation back to the user.
* **Tactile Keypress and Visual-Audio Synchronisation**: Validates spacebar keypress interception (`VoiceContext.tsx`), recording state transitions, visual microphone wave animations, and TTS speech playback duration alignment. This ensures visual cues remain synchronized with spoken responses, preventing overlapping speech events or user confusion.
* **Offline Security and Crash Recovery Constraints**: Validates that the entire system operates without active internet connections, verifying zero external HTTP traffic. Crash recovery testing simulates server restarts during active evaluations, verifying that `backend/db/session_manager.py` restores active question indexes and cumulative score states from SQLite.

## 5.4 ALPHA TESTING

Alpha testing was conducted internally by developers using specialized scenario scripts (`tests/test_phase8.py`, `tests/test_phase10.py`) to simulate diverse evaluation edge cases on mock student answer sheets:

* **Evaluation Edge Case Simulation**: Tested edge cases including perfect score sheets (100% total), partial submissions, completely unattended papers (0 marks), omitted questions, boundary cases (e.g. section maximum overflow attempts), and invalid revaluation attempts.
* **Grading Rule and Best of N Verification**: Verified that Section A (Best 5 of 7), Section B (Best 5 of 7), and Section C (Best 2 of 3) scoring rules correctly calculate total scores out of 60, scale percentages, map letter grades (O, A, B, C, D, F), block invalid mark allocations exceeding section maximums, and record revaluation audit entries.

## 5.5 BETA TESTING

Beta testing involved deploying the application in simulated user environments to evaluate accessibility, voice interaction responsiveness, screen reader compatibility, and operational autonomy for visually impaired educators:

* **Voice Usability and Persona Testing**: Evaluated real-world user personas operating the application solely through twenty-nine voice commands and tactile spacebar hotkeys without visual display assistance. Testing assessed Faster-Whisper accent tolerance, TTS pronunciation clarity, command alias recognition, and voice guide help navigation.
* **Accessible Document and Report Verification**: Tested generated Excel spreadsheets (`pandas`/`openpyxl`) and PDF grade certificates (`ReportLab`) using screen readers (NVDA, JAWS) to verify structural accessibility compliance (proper heading tags, table cell relationships, alt texts, and clear layout order).

