# 📄 PHASE 12: DOCUMENTATION & EXPORT SYSTEM

## 📋 Purpose of Phase 12
Visually impaired teachers need a way to generate and export structured results that can be easily shared with students, school administrations, or kept for institutional archives. Sighted assistants also require clean, printable physical scorecards.
Phase 12 implements backend report generation for Excel, PDF, and print-ready HTML formats, maps voice control intents, and details how blind teachers can access and read these generated outputs.

## 🎯 What Was Built
### Export Formats

| Format | Library Used | Endpoint | Voice Command | Purpose |
| ------ | ------------ | -------- | ------------- | ------- |
| **Excel Spreadsheet** | `pandas` + `openpyxl` | `GET /api/export/excel/{register}` | `export excel` | Detailed gradebook containing student scores, section totals, and revaluation history. |
| **PDF Certificate** | `reportlab` | `GET /api/export/pdf/{register}` | `export pdf` | Professional, print-ready grade certificate with security/audit details. |
| **HTML Print Preview** | FastAPI `HTMLResponse` | `GET /api/export/html/{register}` | `print result` | Semantic web document that prompts the browser print dialog. |

---

## ♿ Accessibility Guidelines: How Blind Teachers Read the Exports

Visually impaired teachers navigate these documents using screen readers (such as **NVDA**, **JAWS**, or **VoiceOver**). Each format is engineered to optimize screen-reader compatibility:

### 1. Navigating and Reading Excel Spreadsheets (`.xlsx`)
Modern screen readers offer native grid and table navigation inside Microsoft Excel, Google Sheets, or LibreOffice Calc.
*   **Grid Structure**: The report uses a vertical layout with clear row/column boundaries. Column headers (e.g., *Question No*, *Section*, *Marks Assigned*) are located at row 1 of each block.
*   **Reading Cells**:
    *   Teachers use standard arrow keys to move cell-by-cell. The screen reader automatically reads the column header and row identifier alongside the cell value (e.g., *"Question No: B1, Marks: 5"*).
    *   **Jump Blocks**: Using `Ctrl + Arrow Keys`, a teacher can jump between tables (e.g., from the Student Profile section to the Question Breakdown, and then down to the Revaluation History log).
*   **Text Aloud**: Using built-in features like *Narrator* or screen reader plugins, cell formulas are translated to speech, ensuring the teacher understands how the final best-of-N score was calculated.

### 2. Reading PDF Certificates (`.pdf`)
*   **Selectable Text Layer**: The PDF is generated using ReportLab layout flows, creating true digital text rather than a scanned image. This ensures screen readers can hook directly into the text stream.
*   **Sequential Document Flow**: Content is generated in a single linear narrative story. Visually impaired teachers read the document sequentially using the **Down Arrow key**.
*   **Heading Structure**: Section titles (e.g., "Student Evaluation Certificate", "Scorecard Summary") are styled as primary headings, enabling teachers to jump directly to sections using their screen reader's heading shortcut key (usually the `H` key).

### 3. Reading HTML Print Pages
HTML is the most accessible medium for screen readers due to strict semantic markup:
*   **Semantic Table Elements**: Built using native `<table>`, `<thead>`, `<tbody>`, `<th>`, and `<td>` tags.
*   **Table Shortcuts**:
    *   **NVDA / JAWS table navigation**: Press `T` to jump directly to the marks table.
    *   Press `Ctrl + Alt + Arrow Keys` to walk cell-by-cell. The screen reader announces the header column index automatically.
*   **Print Dialog Trigger**: The page includes an immediate javascript trigger `window.print()` upon rendering, prompting standard browser accessibility cues for physical printing.

---

## 🎤 Voice Command Mapping

The action engine and voice intents map the following triggers to their corresponding backend URLs:

*   **"export excel" / "save excel"**
    *   *Intent*: `export_excel`
    *   *Action*: Retrieves current student context, checks active evaluations, and returns:
        `"Excel report generated. Download from /api/export/excel/{register}"`
*   **"export pdf" / "save pdf"**
    *   *Intent*: `export_pdf`
    *   *Action*: Generates a PDF scorecard certificate and returns:
        `"PDF report generated. Download from /api/export/pdf/{register}"`
*   **"print result" / "print scorecard"**
    *   *Intent*: `print_result`
    *   *Action*: Opens the printable browser page and returns:
        `"Print page opened. Print from /api/export/html/{register}"`

---

## 🔧 Backend Implementation Details

### Router Configuration: `backend/api/export_routes.py`
This module defines the REST export routes, pulls student data from `db_service.py`, computes the Best-of-N parameters, and formats the output streams using `openpyxl` (for Excel) and `reportlab.platypus` (for PDF).
The router is mounted in `backend/app.py` under the `/api` prefix:
```python
from backend.api.export_routes import router as export_router
app.include_router(export_router, prefix="/api")
```

### Dependencies
The following dependencies have been appended to `requirements.txt`:
*   `pandas` (Version 3.0.3)
*   `openpyxl` (Version 3.1.5)
*   `reportlab` (Version 5.0.0)

**Phase 12: 100% Complete ✅**