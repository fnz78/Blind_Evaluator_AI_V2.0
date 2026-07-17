# 6 IMPLEMENTATION

The implementation of the "Blind Evaluator AI" system is executed through a local client-server architecture designed to operate entirely offline. This structural design ensures that student personal records and academic evaluations are kept confidential on the host computer. The codebase is divided into a python-based FastAPI backend server, which manages AI inference, text processing, and database transactions, and a React frontend application, which displays the high-contrast dashboard. The deployment uses virtualised Python environments and local package dependencies to avoid system clashes and to simplify local compilation.

## 6.1 TOOLS/SCRIPT FOR IMPLEMENTATION

### 6.1.1 Core Backend and Runtime Environment

The backend services are developed using the Python programming language version 3.10 or higher. The FastAPI framework is utilised as the core server framework because it provides asynchronous endpoint routing, high execution speed, and automatic validation using Pydantic models. To serve the REST API locally, the Uvicorn Asynchronous Server Gateway Interface (ASGI) is deployed on the local loopback network. The backend environment is isolated using the standard python virtual environment module, which manages the installation of necessary library dependencies via a requirements configuration file.

### 6.1.2 Speech Processing and Audio Feedback

Speech processing is implemented through a hybrid offline pipeline. Speech-to-text transcription is handled by the Faster-Whisper library, which runs a converted version of the Whisper model to achieve fast inference on consumer-grade central processing units. The sounddevice library is used to capture audio streams directly from the microphone into numpy arrays for buffer processing. Auditory feedback is generated using the pyttsx3 library for local command-line execution, while the React web frontend calls the browser-based HTML5 SpeechSynthesis API. This ensures that spoken responses are processed immediately in the user's browser, preventing network-induced latency.

### 6.1.3 Document Parsing and Command Recognition

Document parsing and text extraction are handled by lightweight Python modules. The PyMuPDF library is implemented to extract text coordinates and structures from digital PDF answer sheets, while the python-docx package is utilised to parse Microsoft Word files. For scanned, image-only papers, the Tesseract Optical Character Recognition engine is integrated alongside the Poppler library to convert page images into machine-readable text. Voice commands are processed using the RapidFuzz library, which applies fuzzy string matching algorithms to resolve spoken phrases against twenty-nine defined system commands, correcting pronunciation or transcription errors.

### 6.1.4 Relational Persistence and Reporting Engines

Data persistence and report generation are handled through structured database and export tools. The SQLite database engine is selected for local data storage because it requires no server administration and stores records within a single database file. The backend communicates with SQLite through SQLAlchemy, which acts as the Object Relational Mapper to manage student, evaluation, session, and audit tables. Export operations are managed by Pandas and openpyxl, which format evaluation grids into accessible Excel spreadsheets. The ReportLab library compiles final grades and revaluation logs into structured PDF grade sheets that comply with accessibility standards.

### 6.1.5 Client Dashboard and Deployment Scripts

The frontend user interface is built as a component-based application using React 19, TypeScript, and Vite. TypeScript enforces compile-time type safety across the frontend views, while Vite serves as the build tool to compile the scripts. Visual styling is structured using Tailwind CSS to render responsive layouts and high-contrast tables. Environment configurations are managed by dot-env files, which store database paths and API server details. Implementation scripts, such as database creation and table validation scripts, are executed via the command line to initialise database schemas and check tables.
