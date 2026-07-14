
# Blind Evaluator AI - User Manual

## 👤 For Blind Teachers

### Getting Started

1. **Start the System**

   ```bash
   python -m backend.voice.local_voice_assistant
   ```
2. **Welcome Message**

   The system will speak: *"Welcome to Blind Evaluator AI"*

   You will hear all available commands
3. Press **SPACEBAR** when ready to speak

---

### Scan for Files

```text
Say: "scan files"
System: "7 files found. File 1. student1.docx..."
```

### Open a File

```text
Say: "open file 3"
System: "Opened student3.txt. Priya Nair. 17 questions found."
```

### Navigate Questions

```text
Say: "next"
System: "Section A. Question A2. What is a Queue?"

Say: "previous"
System: "Section A. Question A1. What is a Stack?"

Say: "question A1"
System: "Section A. Question A1. What is a Stack?"
```

### Read Student Answer

```text
Say: "read answer"
System: "Answer for question A1. Stack is a linear data structure..."
```

### Check Answer Against Key

```text
Say: "check answer"
System: "Similarity 85%. Excellent. Full marks recommended."
```

### Give Marks

```text
Say: "give 3 marks"
System: "You want to give 3 marks. Say yes or no."

Say: "yes"
System: "Marks updated to 3. Total: 3/60."

Say: "no"
System: "Operation cancelled."
```

### Add Marks

```text
Say: "add 2 marks"
System: "You want to add 2 marks. Say yes or no."
```

### Reduce Marks

```text
Say: "reduce 1 mark"
System: "You want to reduce 1 mark. Say yes or no."
```

### Get Summary

```text
Say: "summary"
System: "Student Priya Nair. Section A: A1:3, A2:0... Total: 3/60."
```

### Finish Evaluation

```text
Say: "finish evaluation"
System: "Evaluation completed. Total: 45/60. Percentage: 75%. Grade: B. Very Good."
```

### Revaluate a Question

```text
Say: "revaluate A1"
System: "Revaluating A1. Current marks: 3. Do you want to change?"

Say: "yes"
System: "How many marks to give?"

Say: "2"
System: "You want to give 2 marks. Say yes or no."

Say: "yes"
System: "Marks updated from 3 to 2. Total: 2/60."
```

### Show Revaluation History

```text
Say: "show history"
System: "A1: Changed from 3 to 2 on 2026-07-14. Reason: Rechecked answer."
```

### Export Results

```text
Say: "export excel"
System: "Excel report generated for Priya Nair."

Say: "export pdf"
System: "PDF report generated for Priya Nair."

Say: "print result"
System: "Printing result for Priya Nair. Please check the printer."
```

### Get Help

```text
Say: "help"
System: "Help. Navigation commands: next, previous, repeat, question..."

Say: "more commands"
System: "Marks commands: give, add, reduce, marks, total..."
```

### Stop the System

```text
Say: "stop"
System: "Stopping voice assistant"
```

---

## 👁️ For Sighted Assistants

### Dashboard Overview

The React dashboard shows real-time evaluation progress:

| Section        | Content                                |
| -------------- | -------------------------------------- |
| Header         | System title, connection status        |
| Welcome Banner | Voice command guide                    |
| Student Info   | Name, Register, Subject, Status        |
| Progress Bar   | Total marks, percentage                |
| Question Grid  | All questions with marks (color-coded) |
| Check Answer   | Expected vs Student answer             |
| Voice Log      | Command history                        |
| File Browser   | Available answer sheets                |
| Quick Commands | Action buttons                         |
| Footer         | Version, SPACEBAR shortcut             |

### Keyboard Shortcuts

| Key          | Action              |
| ------------ | ------------------- |
| `SPACEBAR` | Activate microphone |
| `→`       | Next question       |
| `←`       | Previous question   |
| `C`        | Check answer        |
| `0-9`      | Assign marks        |
| `H`        | Help                |

---

## 📋 Complete Command Reference

| Category    | Commands                                                                        |
| ----------- | ------------------------------------------------------------------------------- |
| Navigation  | `next`, `previous`, `repeat`, `question [X]`                            |
| Reading     | `read answer`, `check answer`, `load answer key`, `attended questions`  |
| Marks       | `give [N]`, `add [N]`, `reduce [N]`, `show marks`, `show total marks` |
| Evaluation  | `where am i`, `current question`, `status`, `summary`                   |
| Files       | `scan files`, `open file [N]`, `read file`, `close file`                |
| Results     | `finish evaluation`, `show result`                                          |
| Revaluation | `revaluate [X]`, `show history`                                             |
| Export      | `export excel`, `export pdf`, `print result`                              |
| System      | `help`, `more commands`, `yes`, `no`, `stop`                          |

---

## 🐛 Troubleshooting

### Microphone Not Working

- Check microphone volume in Windows settings
- Try different microphone index in `speech_to_text.py`
- Run: `python -c "import sounddevice; print(sounddevice.query_devices())"`

### Commands Not Recognized

- Speak clearly and slowly
- Ensure background noise is minimal
- Check that microphone is selected in Windows

### Database Error

- Ensure `data/` folder exists
- Run: `python -c "from backend.db.database import Base, engine; Base.metadata.create_all(engine)"`

---

## 📞 Support

For issues, contact: farhannazimfnz@gmail.com
