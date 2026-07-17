# 3. REQUIREMENT ANALYSIS AND SPECIFICATION

## 3.1 REQUIREMENT ANALYSIS

The requirement analysis process for the "Blind Evaluator AI" system focuses on identifying the specific functional capabilities and quality constraints necessary to enable visually impaired educators to assess student answer papers autonomously. Because the target users cannot interact with standard visual interfaces, the requirements elicitation process prioritises the translation of visual grading tasks into auditory and voice-controlled workflows. The requirements are structured into functional requirements, which detail the operations the system must perform, and non-functional requirements, which define the system's operational constraints and quality attributes.

### 3.1.1 Functional Requirements

The system must support a comprehensive set of functional capabilities to facilitate the end-to-end examination grading workflow without requiring visual inputs:

* **Voice Command and Speech Processing**: The system must process vocal commands using a local speech-to-text engine and provide spoken responses via text-to-speech synthesis. It must interpret twenty-nine distinct command intents using fuzzy string matching to accommodate minor variations in user pronunciation, speech rate, or phrasing. Audio feedback must be synchronised with visual interface indicators, such as microphone wave animations, to support partially blind users, and must prevent duplicate audio echo effects between server-side and browser-side speech triggers.
* **Document Parsing and Navigation**: The system must automatically scan the local storage directory to discover student answer sheets in PDF, DOCX, and plain text formats. It must parse the structural layout of these documents to identify individual sections, question numbers, and student answers. Users must be able to navigate non-linearly through these elements using voice commands, such as moving to next or previous questions, repeating the last read passage, or jumping directly to specific question identifiers.
* **Grading and Similarity Evaluation**: The system must allow users to assign, increment, or decrement marks for each question. It must include an answer key engine that compares student answers against standard keys, calculates similarity scores using text algorithms, and informs the teacher of the student's attempt status, distinguishing between attended and unattended questions.
* **Result Calculation**: The system must automatically compute final scores by applying structured grading criteria, such as "Best of N" question selection for different paper sections, and assign final letter grades based on configured percentage scales ranging from Outstanding to Fail.
* **Revaluation and Auditing**: Users must be able to re-evaluate marks after the final calculation has been completed. The system must record every modification in a secure database table, capturing the register number, question number, old marks, new marks, and the reason for the change, to establish a transparent audit trail that can be queried at any time.
* **Report Exporting**: The system must export completed evaluation data into structured and accessible Excel spreadsheets and PDF documents, ensuring that final reports can be shared or printed without compromising the accessibility formatting required for blind-accessible screen readers.

### 3.1.2 Non-Functional Requirements

The non-functional requirements define the quality attributes, usability standards, and security constraints required to ensure system efficacy:

* **Accessibility and Usability**: The user interface must comply with Web Content Accessibility Guidelines (WCAG) 2.1 at the AA and AAA levels. This includes high-contrast colour schemes, persistent global font-scaling, keyboard-shortcut spacebar interception for instant microphone trigger, and comprehensive screen reader attributes (ARIA labels) to ensure compatibility with third-party screen readers.
* **Data Security and Privacy**: To protect sensitive student records and academic grades, the system must operate entirely offline. All speech processing, document parsing, and database transactions must occur locally on the host machine, eliminating external cloud data transmissions and dependency on active internet connections.
* **Performance and Latency**: Spoken command recognition and text-to-speech responses must operate with low latency. The processing delay for voice recognition must not exceed one second, and the browser-based TTS synthesis must execute immediately upon call, to prevent user fatigue and maintain a natural interaction pace.
* **Reliability and Recovery**: The system must include automatic session saving to prevent data loss due to system crashes, power failures, or accidental closures. Upon restart, the application must reload the active session, restoring the database state, opened file, and current question position, allowing the teacher to resume work seamlessly.

## 3.2 EXISTING SYSTEM

Traditional academic grading systems and existing accessibility-enabled software frameworks are poorly suited for visually impaired and blind educators, presenting significant functional and architectural limitations:

* **Paper-Based Assessment Workflows**: Traditional paper grading relies on direct visual inspection. Blind teachers must employ sighted assistants to read handwritten or printed exam scripts and write down marks. This approach increases administrative costs, compromises grading autonomy, and compromises student grading privacy.
* **Graphical Electronic Grading Portals**: Modern learning management systems and digital grading platforms are designed primarily around visual paradigms. These interfaces feature dense layouts, multi-column tables, dropdown menus, and mouse-controlled annotation tools, such as dragging comments or visual grading stamps onto a document. Even when navigated with generic screen readers, these systems cause severe cognitive overload because they read out all structural code, page headers, navigation links, and menus sequentially rather than focusing directly on the student's answer text, slowing down evaluation speed significantly.
* **Generic Screen Reader Navigation**: Third-party screen readers lack context-aware navigation for academic papers. They cannot automatically distinguish between student answers, question prompts, and standard answer keys, nor can they handle complex grade calculation logic. Users cannot jump between different parts of a student's answer sheet using voice commands, meaning they must navigate hundreds of unrelated lines of code to reach a specific answer section, which increases user fatigue.
* **Security and Privacy Risks in Assistive Platforms**: Existing systems that incorporate voice commands often rely on cloud-based speech recognition services. This dependency introduces data security risks, as student submissions and grades must be sent to external servers, violating institutional privacy policies and data protection regulations. Furthermore, cloud-dependent architectures fail to operate in environments with unstable internet connections.

## 3.3 PROPOSED SYSTEM

The proposed system, "Blind Evaluator AI," is a specialised, voice-controlled, offline-first answer sheet evaluation system designed to resolve the limitations of existing frameworks and restore professional autonomy to visually impaired teachers:

* **Voice-First Interaction Modality**: The system implements twenty-nine local voice commands that cover the entire assessment workflow, including scanning directory files, opening documents, navigating questions, assigning grades, and exporting results. This design eliminates the need for mouse interaction or visual screen layout navigation.
* **Offline-First Speech Pipeline**: The system performs all speech recognition and text-to-speech synthesis locally. By utilising the Faster-Whisper speech-to-text model on the host machine, the system maintains absolute data privacy, prevents the leakage of student records to cloud platforms, and operates with sub-second response times. This local execution ensures that student examinations are never exposed to external cloud environments and that the system is fully operational in locations with limited or no internet connectivity.
* **Context-Aware Question-Answer Parsing**: Unlike general screen readers, the proposed system incorporates specialised parsers for PDF, DOCX, and TXT files that extract student answers, question numbers, and attempted questions. Visually impaired educators can non-linearly navigate submissions, compare responses against loaded keys with computed text similarity scores, and review marks.
* **Revaluation Audit and Data Persistence**: The system uses a local SQLite database to persist evaluation states, final results, and revaluation history. It features an automated revaluation engine that tracks every mark change with a reason log, old and new values, and a student registration identifier, ensuring transparency.
* **Accessibility-First Interface and Auditory Sync**: The user interface is developed with React and TypeScript, providing global font-scaling, high-contrast status grids, and keyboard shortcut listeners (such as spacebar command interception). It also uses browser-based speech synthesis synchronised with voice wave animations to ensure a seamless, non-overlapping visual and auditory experience. This synchronization matches the wave visual exactly to the speech playback, preventing dual-voice overlap and echo effects that are common in hybrid client-server setups.

## 3.4 REQUIREMENT SPECIFICATION

The requirement specification details the structural, hardware, and software environment required to deploy and run the "Blind Evaluator AI" application. Because the system is designed to perform computationally intensive tasks—such as offline automatic speech recognition and document parsing—completely locally, specific hosting and hardware configurations are required to ensure real-time responsiveness and system stability.

### 3.4.1 ENVIRONMENTAL DETAILS

The application is deployed in a local server-client architecture on the educator's computer. The FastAPI backend runs as a local service, communicating with the local SQLite database and executing the Faster-Whisper speech model on the host hardware. The frontend console runs within a modern web browser, connecting to the backend via local loopback networks (localhost). This setup ensures that all calculations, voice transcriptions, and file operations remain contained within the user's computer, maintaining privacy and enabling fully offline grading.

### HARDWARE REQUIREMENTS

To run the system without performance degradation, the host machine must meet the following hardware requirements:

* **Processor (CPU)**: Minimum of an Intel Core i5 or AMD Ryzen 5 processor (quad-core, 2.5 GHz or higher). Recommended is an Intel Core i7 or AMD Ryzen 7 processor (six-core or higher) to facilitate fast, concurrent execution of text parsing and speech-to-text transcriptions.
* **System Memory (RAM)**: Minimum of 8 GB RAM. Recommended is 16 GB RAM. The speech-to-text engine loads the Faster-Whisper model weights directly into memory, and additional memory is required to process large PDF or DOCX answer sheets.
* **Storage Space**: Minimum of 10 GB of available storage on a Solid-State Drive (SSD). This space is required to store the application code, local Python packages, database files, and the downloaded weights of the Faster-Whisper language models.
* **Audio Input/Output Devices**: A high-quality microphone (built-in, USB-wired, or external headset) is required to capture clear voice commands. A set of speakers or headphones is necessary to hear the text-to-speech audio feedback.
* **Graphics Processing Unit (GPU)**: Optional but recommended. An NVIDIA graphics card with CUDA support (e.g., NVIDIA GTX 1060 or higher with 4 GB VRAM) significantly accelerates speech recognition. If a GPU is not present, the system defaults to CPU execution, which may increase processing latency.

### SOFTWARE REQUIREMENTS

The system requires a compatible software environment to run the backend services, manage database queries, and render the frontend user interface:

* **Operating System**: Microsoft Windows 10 or 11 (64-bit), macOS 11.0 (Big Sur) or later, or Linux (Ubuntu 20.04 LTS or later).
* **Python Runtime Environment**: Python version 3.10 or 3.11. The backend library dependencies are optimized for these versions, ensuring compatibility with the speech and audio libraries.
* **Web Browser**: Google Chrome (version 100 or later), Microsoft Edge (version 100 or later), or Mozilla Firefox (version 100 or later). The browser must support HTML5 SpeechSynthesis APIs for auditory feedback.
* **Database Management System**: SQLite 3 (version 3.35 or later). This local database is serverless, requiring no separate database server installation.
* **Node.js Environment (Developer Only)**: Node.js version 18.0 or later, with the npm package manager, is required to compile and run the React frontend dashboard during local development.
* **Optical Character Recognition (OCR) Engine**: Tesseract OCR engine, along with the Poppler library, must be installed on the host system path to enable the parsing of scanned PDF documents. While native text-based PDFs are processed directly via PyMuPDF (`fitz`) for fast, resource-efficient extraction, the Tesseract and Poppler stack is configured to handle scanned (image-only) document inputs.

## 3.5 FEASIBILITY STUDY

A feasibility study is conducted to evaluate the viability of the "Blind Evaluator AI" project and to determine whether it can be successfully developed and deployed within institutional educational settings. This evaluation assesses the project across three critical dimensions: technical feasibility, economical feasibility, and operational feasibility, ensuring that the system is practical, cost-effective, and usable for the target audience.

### 3.5.1 TECHNICAL FEASIBILITY

The technical feasibility of the system is established by the availability, stability, and maturity of the selected open-source technologies:

* **Speech Processing Tools**: Local speech recognition is achieved through the Faster-Whisper model, which delivers high-accuracy transcription offline. This eliminates the need for high-bandwidth internet connections or costly cloud speech APIs, making local speech processing viable on consumer-grade hardware.
* **Backend and Core Modules**: The FastAPI framework provides a fast, modular backend that easily integrates text parsing libraries (PyMuPDF, python-docx), fuzzy string matching (RapidFuzz) for voice commands, and SQLite for lightweight relational database management via SQLAlchemy.
* **Frontend User Interface**: The React interface is built with TypeScript and Vite to render responsive layouts that support accessibility features, including global font scaling and high-contrast matrix elements. HTML5 SpeechSynthesis coordinates with the backend to deliver dual-audio synchronisation and animation matches.
* **Hardware Availability**: Since the application runs on standard personal computers with basic microphone and speaker peripherals, no specialised hardware is required, confirming that the technical requirements are well within the capabilities of typical educational environments.

### 3.5.2 ECONOMICAL FEASIBILITY

The economical feasibility study evaluates the development, deployment, and operational costs of the system against its long-term financial benefits:

* **Zero Software Licensing Costs**: The application is developed entirely using open-source programming languages, libraries, and frameworks. The use of Python, React, SQLite, and Faster-Whisper eliminates licensing fees, developer subscriptions, and recurring API maintenance costs.
* **Low Hardware and Infrastructure Requirements**: Because the system runs locally on existing school or personal computers, educational institutions do not need to invest in dedicated cloud servers, network upgrades, database hosting, or high-speed internet connections.
* **Reduction in Long-Term Operational Costs**: Currently, visually impaired teachers require sighted assistants to complete paper grading. By enabling teachers to grade autonomously, the system reduces the ongoing costs associated with hiring assistants, making the application highly cost-effective and financially viable for academic departments, yielding a high return on investment.

### 3.5.3 OPERATIONAL FEASIBILITY

The operational feasibility focuses on how effectively the system fits into the daily routines of visually impaired educators and institutional grading workflows:

* **Usability and Voice Commands**: Visually impaired teachers can control the application using twenty-nine simple spoken commands. The implementation of an automatic voice guide upon initial boot and a comprehensive help system ensures a low learning curve for users.
* **Physical Interaction Enhancements**: Accessibility features, such as spacebar interception to activate the microphone, allow users to initiate commands without navigating visual menus or finding tiny screen controls, making the system highly practical for daily use.
* **Integration into Grading Cycles**: The system supports standard document formats (PDF, DOCX, TXT) and outputs accessible grading summaries in Excel and PDF formats. This ensures that the grading output integrates seamlessly into the institution's existing academic databases.
* **System Transparency and Trust**: The revaluation engine and its corresponding SQL database audit trail log every mark adjustment with register numbers, question IDs, old marks, new marks, and reasons, maintaining grading accountability and building trust among educators, students, and administrators.
