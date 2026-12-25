# Accessibility and Voice Synchronization

Documents the visual, auditory, keyboard, and screen-reader accessibility features currently implemented in **Blind Evaluator V2.0**.

---

## 1. Persistent Accessibility Preferences (`localStorage`)

Configured in `Dashboard.tsx` (settings menu) and applied on startup in `App.tsx`:

- **Large Font Mode (`is_large_font`)**: Adds/removes the `.large-font-mode` class on `<html>` (rules in `frontend/src/index.css`).
- **Theme (`theme`)**: Light/dark warm greige & charcoal palette toggled via `dark` / `light` class on `<html>`.
- **Zoom Level (`zoom_level`)**: Cycles `1.0` → `1.15` → `1.3` on the dashboard container.
- **Eye Protection (`is_eye_protection_active`)**: Adds `.eye-protection-active` amber overlay on `<html>`.
- **Magnifier Mode (`is_magnifier_active`)**: Tracks hovered elements with `.magnified-hover` scale/outline and displays extracted text preview.
- **Read Aloud on Hover/Focus (`is_read_aloud_active`)**: Uses browser `window.speechSynthesis` to read focused/hovered buttons, links, and inputs.
- **Speech Speed & Volume (`speech_speed`, `speech_volume`)**: Persisted and applied to both backend TTS requests and browser speech fallback.

*(Note: The old standalone `Settings.tsx` page was removed; all settings now live inside `Dashboard.tsx`.)*

---

## 2. Dual Text-to-Speech (TTS) Engine

- **Local Development (`localhost` / `127.0.0.1`)**:
  - `VoiceContext.tsx` sends announcements to `POST /api/speak`, which speaks via `pyttsx3` (Windows SAPI5 with cross-platform fallback).
  - `WelcomeBanner.tsx` calls `POST /api/speak` on mount and `POST /api/speak/stop` on dismiss.
- **Remote / Cloud Fallback**:
  - When `VITE_API_BASE_URL` points to a non-local server (or if `/api/speak` fails), `VoiceContext.tsx` automatically falls back to the browser's **Web Speech API (`window.speechSynthesis`)** so users still hear audio on their own device.
- **Wave Visualization**:
  - `Microphone.tsx` and `WaveAnimation.tsx` reflect `isListening`, `isThinking`, and `isSpeaking` states in real time.

---

## 3. Echo-Safe Microphone Recording

- `VoiceContext.tsx` records audio in the browser via `navigator.mediaDevices.getUserMedia` + `MediaRecorder` (`audio/webm`).
- Before starting `MediaRecorder`, it plays the `"Listening for your command."` prompt and waits for playback to finish (or gracefully continues if TTS fails) to prevent the microphone from recording its own cue.
- Uploaded audio is processed by Faster-Whisper on the FastAPI backend (`POST /api/voice/command`).

---

## 4. Welcome Onboarding Banner

- `WelcomeBanner.tsx` displays quick-start voice instructions on load and speaks them automatically.
- Includes a replay button to listen again.
- Pressing **Spacebar** or clicking dismiss stops the welcome speech (`api.stopSpeak()`) and closes the banner.

---

## 5. Screen Reader & Keyboard Support

- **ARIA Live Region (`LiveAnnouncer.tsx`)**: Hidden `role="status" aria-live="assertive" aria-atomic="true"` region announces evaluation updates to screen readers (NVDA, JAWS, VoiceOver).
- **Keyboard Shortcuts (`useKeyboardShortcuts.ts`)**: Ignored while typing inside inputs/textareas or holding Ctrl/Alt/Meta:

| Key | Action |
| --- | --- |
| `Space` | Start / stop microphone recording |
| `ArrowLeft` / `ArrowRight` | Previous / next question |
| `C` | Check answer against answer key |
| `0`–`9` (or Numpad) | Assign 0–9 marks |
| `T` | Assign 10 marks |
| `H` | Announce keyboard shortcut help |

- **Color-Coded Question Matrix (`Dashboard.tsx`)**: Distinguishes attended, unattended, and active questions with animated borders, shadows, and text labels.
- **ARIA Labels & Focus Rings**: Interactive buttons, question cards, and console controls carry descriptive `aria-label` attributes and `.focus-ring` focus-visible outlines.

---

## 6. Relevant Files

| File | Responsibility |
| --- | --- |
| `frontend/src/index.css` | Theme variables, `.large-font-mode`, `.eye-protection-active`, `.magnified-hover`, `.focus-ring`, animations |
| `frontend/src/App.tsx` | Mount-time restoration of `is_large_font` and `theme`, renders `LiveAnnouncer` and `Microphone` |
| `frontend/src/components/a11y/LiveAnnouncer.tsx` | Screen-reader assertive live region |
| `frontend/src/components/common/WelcomeBanner.tsx` | Onboarding modal with mount-time TTS and Spacebar dismiss |
| `frontend/src/components/voice/Microphone.tsx` | Floating mic trigger, console panel, and status badge |
| `frontend/src/components/voice/WaveAnimation.tsx` | Visual wave feedback for listening/thinking/speaking |
| `frontend/src/contexts/VoiceContext.tsx` | `MediaRecorder` capture, backend TTS + Web Speech API fallback |
| `frontend/src/hooks/useKeyboardShortcuts.ts` | Global tactile keyboard navigation and marking |
| `frontend/src/pages/Dashboard.tsx` | Question matrix, hover Read Aloud, magnifier, zoom, theme, and accessibility settings menu |
