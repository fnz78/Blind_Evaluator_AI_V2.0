# 5 TESTING

The testing phase of the "Blind Evaluator AI" system is structured to verify the functional accuracy, offline security, and accessibility compliance of the application. Given that the platform is specifically designed to enable visually impaired educators to assess student examinations autonomously, the testing strategy focuses on the verification of hands-free voice control, text extraction pipelines, and database reliability. A comprehensive suite of test files is maintained in the dedicated tests directory of the project, facilitating structured evaluation at multiple levels. This ensures that components operate correctly in isolation, database transactions remain consistent, and the system executes with low latency to prevent cognitive overload.

## 5.1 UNIT TESTING

Unit testing isolates and validates individual modules to ensure algorithmic correctness before integration. Database connectivity and operations are verified by testing SQLAlchemy engine configurations and basic insert transactions against the local SQLite database. Fuzzy command parsing is verified by passing transcribed strings to the intent engine to confirm that commands map to correct intent keys. Number extraction functions are tested with text inputs to confirm accurate parsing into integers. Other unit tests verify OCR and PDF parsing, ensuring correct text extraction from digital or scanned papers. Finally, microphone and audio feedback modules are tested to ensure speech capture and synthesis loops run without exceptions.

## 5.2 INTEGRATION TESTING

Integration testing evaluates the interactions between the React frontend, FastAPI backend, and SQLite database to ensure data communication and endpoint stability. The project utilises the FastAPI TestClient to simulate HTTP request and response sequences without a running server. The integration suite executes a complete workflow, beginning with health checks and directory scanning. It then simulates opening a paper, retrieving session states, assigning marks, and updating records via the revaluation engine. The test client verifies that every endpoint returns correct status codes and payloads, confirming database updates. This ensures frontend state changes synchronise with backend sessions and database records.

## 5.3 SYSTEM TESTING

System testing evaluates the application as a unified system, ensuring that the offline speech engine, database, frontend, and speech synthesis co-ordinate correctly. These tests execute the complete audio-to-speech loop where a user triggers the listening state, speaks a command, and receives spoken confirmation. Special focus is placed on keyboard event handlers, verifying that spacebar interception immediately triggers recording. Furthermore, spoken feedback and visual wave animations are tested to ensure they synchronise in duration. This prevents overlapping speech events that could cause user confusion or acoustic feedback. This validation ensures the offline-first design meets the accessibility standards required by visually impaired users.

## 5.4 ALPHA TESTING

Alpha testing was conducted internally during development to verify academic evaluation rules and identify edge cases. This testing utilised scripts to simulate diverse grading scenarios on mock data. Cases covered multiple profiles, including perfect scores, average scores, omitted questions, and failing performances. They verified that the engine applies Best of N criteria, aggregates marks within section ceilings, and assigns accurate letter grades. Alpha tests also verified that invalid mark changes are blocked and that successful adjustments are logged with student and question identifiers.

## 5.5 BETA TESTING

Beta testing involved deploying the application in simulated environments to evaluate accessibility and operational usability. The beta phase utilised simulated user personas to evaluate the voice-only control flow under realistic conditions. Testing assessed text-to-speech clarity, speech recognition responsiveness, and the usability of the offline voice help guide. Feedback was used to refine voice commands, ensuring the system accommodates varied speech patterns. Beta testing also confirmed that generated Excel and PDF reports comply with screen-reader accessibility standards. This confirmed that the application successfully restores professional autonomy to visually impaired educators.
