# 10 BIBLIOGRAPHY

The research, architectural design, and implementation of the "Blind Evaluator AI" system are based on a range of technical documentation, academic papers, and software library references. This bibliography compiles the primary sources, including large language models, backend frameworks, offline speech engines, database systems, document processing tools, and front-end user interface libraries. All references are presented consistently in accordance with the American Psychological Association (APA) 7th Edition style guidelines, categorised by their technical domains.

## 10.1 ARTIFICIAL INTELLIGENCE MODEL AND DEVELOPER ASSISTANCE REFERENCES

Google DeepMind. (2024). *Antigravity AI coding assistant* [Computer software]. Google LLC. https://deepmind.google  
This model was utilised as the primary pair-programming agent for code generation, interface styling, unit test construction, and system design verification throughout the implementation lifecycle of the project, ensuring adherence to modern engineering patterns.

OpenAI. (2024). *ChatGPT (GPT-4o)* [Large language model]. https://chat.openai.com  
The system was referenced for generating initial concept definitions, designing command structures, and conducting comparative analysis on voice-first accessibility patterns to support visually impaired individuals.

DeepSeek. (2025). *DeepSeek-R1 reasoning model* [Large language model]. https://www.deepseek.com  
This reasoning model was consulted to optimise complex SQL queries, debug SQLite foreign key constraints, and refine the Best of N calculation algorithm to guarantee structural integrity across tables.

Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C., & Sutskever, I. (2022). *Robust speech recognition via large-scale weak supervision* [Technical report]. OpenAI. https://arxiv.org/abs/2212.04356  
The foundational Whisper neural network architecture paper provided the core sequence-to-sequence transformer model weights and design principles for offline automatic speech recognition within the grading workflow.

## 10.2 SPEECH RECOGNITION AND AUDIO PROCESSES REFERENCES

Guillaume, J. (2023). *Faster-whisper speech recognition model* (Version 1.0) [Computer software]. GitHub. https://github.com/SYSTRAN/faster-whisper  
This implementation was selected to upgrade the speech-to-text pipeline, providing offline transcription capabilities powered by CTranslate2 that operate entirely locally with low memory overhead.

Kumar, N. (2020). *Pyttsx3 text-to-speech conversion library* (Version 2.90) [Computer software]. PyPI. https://pypi.org/project/pyttsx3/  
This offline text-to-speech engine was integrated into the Python backend service to deliver local audio feedback, status announcements, and confirmation prompts without requiring active internet connectivity.

Geier, M. (2022). *Sounddevice: Play and record sound with Python* (Version 0.4.6) [Computer software]. PyPI. https://pypi.org/project/sounddevice/  
This library was utilised to capture microphone input streams and buffer audio frames into numerical arrays for subsequent automatic speech recognition.

World Wide Web Consortium. (2018). *HTML5 speech synthesis API specification*. W3C. https://www.w3.org/TR/speech-api/  
The browser-based text-to-speech synthesis API was referenced to implement auditory feedback on the React web dashboard, matching animations to playback duration.

## 10.3 BACKEND FRAMEWORK AND DATABASE MANAGEMENT REFERENCES

Ramírez, S. (2018). *FastAPI web framework* (Version 0.111) [Computer software]. GitHub. https://github.com/tiangolo/fastapi  
This asynchronous backend framework was utilised to build the sixteen REST API endpoints and manage data communication loops between client and database layers.

Christie, T., & Encode Contributors. (2020). *Uvicorn: The lightning-fast ASGI server* (Version 0.30) [Computer software]. PyPI. https://pypi.org/project/uvicorn/  
Uvicorn was selected as the Asynchronous Server Gateway Interface (ASGI) web server implementation to run the FastAPI application with high concurrency and low latency.

Colvin, S. (2021). *Pydantic: Data validation using Python type hints* (Version 2.7) [Computer software]. PyPI. https://pypi.org/project/pydantic/  
Pydantic was employed across API request and response bodies to enforce strict data validation, schema serialization, and automatic error reporting.

Svetlov, A., & Python-Multipart Contributors. (2019). *Python-multipart form parser* (Version 0.0.7) [Computer software]. PyPI. https://pypi.org/project/python-multipart/  
This streaming multipart parser library was used by FastAPI to handle binary file uploads, including PDF and DOCX answer sheets, via HTTP POST endpoints.

Hipp, D. R. (2000). *SQLite database engine* [Computer software]. Hwaci. https://www.sqlite.org  
This serverless, file-based relational database was implemented to persist student records, evaluations, session recovery states, and audit trails on the local machine.

Bayer, M. (2005). *SQLAlchemy object relational mapper* (Version 2.0) [Computer software]. PyPI. https://pypi.org/project/SQLAlchemy/  
This mapping tool was utilised to decouple SQL query logic from the FastAPI service routes and enforce relational schemas across the SQLite database.

## 10.4 DOCUMENT EXTRACTION AND EXPORT COMPILATION REFERENCES

McKie, J. (2019). *PyMuPDF document parser (fitz)* (Version 1.28) [Computer software]. GitHub. https://github.com/pymupdf/PyMuPDF  
This document rendering tool was utilised to extract text structures and page coordinates from digital PDF answer sheets during file discovery.

Canny, S. (2013). *Python-docx Microsoft Word parser* (Version 1.1) [Computer software]. PyPI. https://pypi.org/project/python-docx/  
This processing engine was utilised to parse DOCX files and extract text paragraphs for grading during the evaluation process.

ReportLab Europe Ltd. (2024). *ReportLab PDF generation library* (Version 5.0) [Computer software]. ReportLab. https://www.reportlab.com  
This library was utilised to compile academic grades and revaluation logs into structured, screen-reader compliant PDF reports that maintain layout formatting.

McKinney, W. (2010). Data structures for statistical computing in Python. In *Proceedings of the 9th Python in Science Conference* (pp. 51–56). https://doi.org/10.25080/Majora-92bf584d-00a  
This data manipulation library (Pandas) was utilised to aggregate marks data, format evaluation logs, and structure exported analytical summaries.

Gazoni, E., & Clark, C. (2010). *Openpyxl: A Python library to read/write Excel files* (Version 3.1) [Computer software]. PyPI. https://pypi.org/project/openpyxl/  
Openpyxl was configured as the underlying write engine for Pandas to generate native Microsoft Excel spreadsheets containing final student grade distributions.

Bachmann, M. (2020). *RapidFuzz: Fast fuzzy string matching in Python* (Version 3.9) [Computer software]. PyPI. https://pypi.org/project/rapidfuzz/  
RapidFuzz was implemented within the voice intent parsing module to execute Levenshtein distance calculations for phonetic voice command matching.

Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., ... & Oliphant, T. E. (2020). Array programming with NumPy. *Nature*, 585(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2  
NumPy was used for efficient array buffering, audio signal normalization, and floating-point sound amplitude data processing prior to ASR inference.

## 10.5 FRONTEND FRAMEWORK AND USER INTERFACE LIBRARIES REFERENCES

Meta Open Source. (2024). *React JavaScript library* (Version 19.0) [Computer software]. Meta Platforms, Inc. https://react.dev  
React served as the core component-based user interface framework for constructing the accessible, reactive web front-end application.

You, E., & Vite Core Team. (2024). *Vite frontend build tool* (Version 8.0) [Computer software]. GitHub. https://vite.dev  
Vite was used as the fast module bundler and development server, offering Hot Module Replacement (HMR) to accelerate UI component development.

Microsoft Corporation. (2024). *TypeScript language specification* (Version 6.0) [Computer software]. Microsoft. https://www.typescriptlang.org  
TypeScript provided static type checking across the React codebase, mitigating runtime errors in state management and API payload handling.

Tailwind Labs. (2024). *Tailwind CSS framework* (Version 4.0) [Computer software]. Tailwind Labs Inc. https://tailwindcss.com  
Tailwind CSS was adopted as the utility-first styling engine to create high-contrast, accessible, and responsive visual interfaces for partial vision support.

Framer. (2024). *Framer Motion animation library* (Version 12.0) [Computer software]. GitHub. https://www.framer.com/motion/  
Framer Motion was employed to build smooth, hardware-accelerated UI transitions, dynamic audio wave HUD indicators, and visual toast notifications.

Poimandres. (2024). *Zustand state management* (Version 5.0) [Computer software]. GitHub. https://github.com/pmndrs/zustand  
Zustand was utilized for minimal, lightweight global state management to maintain current session state, voice system status, and evaluation progress across component trees.

Axios Contributors. (2024). *Axios promise-based HTTP client* (Version 1.18) [Computer software]. PyPI / npm. https://axios-http.com  
Axios was configured as the primary HTTP client to execute RESTful asynchronous requests between the React dashboard and FastAPI backend services.

Linsley, T., & TanStack Team. (2024). *TanStack Query (React Query)* (Version 5.101) [Computer software]. TanStack. https://tanstack.com/query  
React Query was integrated for backend server-state synchronization, request caching, and automated re-fetching of student grading queues.

Lucide Contributors. (2024). *Lucide icons for React* (Version 1.23) [Computer software]. GitHub. https://lucide.dev  
Lucide React provided high-legibility, accessible iconography optimized for screen reader readability and clear visual hierarchy.

Pérez, B., & React Hook Form Team. (2024). *React Hook Form* (Version 7.81) [Computer software]. GitHub. https://react-hook-form.com  
React Hook Form was deployed to manage complex, multi-field form validations and submission states with minimal re-renders.

Remix Software & Shopify. (2024). *React Router DOM* (Version 7.18) [Computer software]. GitHub. https://reactrouter.com  
React Router DOM was used to manage client-side navigation paths and deep-linking across the dashboard routes without full page reloads.

Oxc Team. (2024). *Oxlint JavaScript/TypeScript linter* (Version 1.71) [Computer software]. GitHub. https://oxc.rs  
Oxlint was configured as an ultra-fast static code linter to enforce code quality and syntax rules across the frontend React codebase.
