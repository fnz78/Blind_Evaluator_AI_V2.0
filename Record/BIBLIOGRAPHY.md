# 10 BIBLIOGRAPHY

The research, architectural design, and implementation of the "Blind Evaluator AI" system are based on a range of technical documentation, academic papers, and software library references. This bibliography compiles the primary sources, including large language models, backend frameworks, offline speech engines, database systems, and document processing libraries. All references are presented consistently in accordance with the American Psychological Association (APA) 7th Edition style guidelines, categorised by their technical domains.

## 10.1 ARTIFICIAL INTELLIGENCE MODEL AND DEVELOPER ASSISTANCE REFERENCES

Google DeepMind. (2024). *Antigravity AI coding assistant* [Computer software]. Mountain View, CA: Google LLC.
This model was utilised as the primary pair-programming agent for code generation, interface styling, unit test construction, and system design verification throughout the implementation lifecycle of the project, ensuring adherence to modern engineering patterns.

OpenAI. (2024). *ChatGPT (GPT-4o)* [Large language model]. https://chat.openai.com
The system was referenced for generating initial concept definitions, designing command structures, and conducting comparative analysis on voice-first accessibility patterns to support visually impaired individuals.

DeepSeek. (2025). *DeepSeek-R1 reasoning model* [Large language model]. https://www.deepseek.com
This reasoning model was consulted to optimise complex SQL queries, debug SQLite foreign key constraints, and refine the Best of N calculation algorithm to guarantee structural integrity across tables.

## 10.2 SPEECH RECOGNITION AND AUDIO PROCESSES REFERENCES

Guillaume, J. (2023). *Faster-whisper speech recognition model* (Version 1.0) [Computer software]. GitHub. https://github.com/SYSTRAN/faster-whisper
This implementation was selected to upgrade the speech-to-text pipeline, providing offline transcription capabilities that operate entirely locally.

Geier, M. (2022). *Sounddevice: Play and record sound with Python* (Version 0.4.6) [Computer software]. PyPI. https://pypi.org/project/sounddevice/
This library was utilised to capture microphone input streams and buffer audio frames into numerical arrays for subsequent automatic speech recognition.

World Wide Web Consortium. (2018). *HTML5 speech synthesis API specification*. W3C. https://www.w3.org/TR/speech-api/
The browser-based text-to-speech synthesis API was referenced to implement auditory feedback on the React web dashboard, matching animations to playback duration.

## 10.3 SOFTWARE ENGINE AND RELATIONAL DATABASE REFERENCES

Ramírez, S. (2018). *FastAPI web framework* (Version 0.111) [Computer software]. GitHub. https://github.com/tiangolo/fastapi
This asynchronous backend framework was utilised to build the sixteen REST API endpoints and manage data communication loops between client and database layers.

Hipp, D. R. (2000). *SQLite database engine* [Computer software]. Hwaci. https://www.sqlite.org
This serverless, file-based relational database was implemented to persist student records, evaluations, session recovery states, and audit trails on the local machine.

Bayer, M. (2005). *SQLAlchemy object relational mapper* (Version 2.0) [Computer software]. PyPI. https://pypi.org/project/SQLAlchemy/
This mapping tool was utilised to decouple SQL query logic from the FastAPI service routes and enforce relational schemas across the SQLite database.

## 10.4 DOCUMENT EXTRACTION AND EXPORT COMPILATION REFERENCES

McKie, J. (2019). *PyMuPDF document parser (fitz)* (Version 1.24) [Computer software]. GitHub. https://github.com/pymupdf/PyMuPDF
This document rendering tool was utilised to extract text structures and page coordinates from digital PDF answer sheets during file discovery.

Canny, S. (2013). *Python-docx Microsoft Word parser* (Version 1.1) [Computer software]. PyPI. https://pypi.org/project/python-docx/
This processing engine was utilised to parse DOCX files and extract text paragraphs for grading during the evaluation process.

ReportLab Europe Ltd. (2024). *ReportLab PDF generation library* [Computer software]. ReportLab. https://www.reportlab.com
This library was utilised to compile academic grades and revaluation logs into structured, screen-reader compliant PDF reports that maintain layout formatting.

McKinney, W. (2010). Data structures for statistical computing in Python. In *Proceedings of the 9th Python in Science Conference* (pp. 51–56). https://doi.org/10.25080/Majora-92bf584d-00a
This library was utilised to aggregate marks data and structure Excel files using the openpyxl engine for administrative reporting.
