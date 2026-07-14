# Accessibility and Voice Synchronization Enhancements

This document outlines the visual, auditory, and structural accessibility enhancements implemented in the **Blind Evaluator AI** system. These features provide a seamless, highly legible, and fully synced experience for blind and visually impaired teachers.

---

## 🛠️ Summary of Enhancements

### 1. Global & Persistent Font-Size Setting
- **Visual Scaling**: Added `.large-font-mode` rules in `index.css` targeting global and component-specific font sizing (using `!important` to override nested styling frameworks cleanly).
- **Session Restoration**: Wired the `isLargeFont` toggle to save preference to `localStorage`.
- **Boot Lifecycle**: Integrated an mount-time hook in `App.tsx` to automatically inject the `.large-font-mode` HTML class if active, ensuring persistence across reloads and tab navigations.

### 2. Browser-Synchronized Text-to-Speech (TTS)
- **Settings Hook**: Tied the Speech Rate and Speech Volume inputs in `Settings.tsx` to `localStorage` presets (`speech_speed`, `speech_volume`).
- **Synchronized Engine**: Designed a custom React hook in `VoiceContext.tsx` that subscribes to `announcement` broadcasts, using standard `SpeechSynthesis` to speak answers dynamically.
- **Wave Animation Match**: Bound the microphone wave animation (`isSpeaking` state) directly to the browser's TTS lifecycle events (`onstart` and `onend`). This guarantees the wave visual is active *exactly* while audio is being played.
- **Command Redundancy**: Commented out the backend machine-local `pyttsx3` speech triggers to avoid server-client voice echoes.

### 3. Immediate "Listening" Voice Cues
- **Spacebar Interception**: Updated the voice record flow to immediately announce `"Listening for your command."` on spacebar trigger.
- **Echo Prevention**: Deferred the actual microphone recording initialization (`MediaRecorder.start()`) until the browser finishes speaking the listening prompt, preventing the microphone from capturing its own speaker feedback.

### 4. Interactive Voice Announcements on Mount
- **Welcome Banner**: Configured the banner component to automatically speak the system instructions on page load.
- **Replay Support**: Added a `[ Listen ]` button to let users replay instructions at any time.
- **Interruption Protection**: Intercepted the dismiss command (keyboard Spacebar or `Got it!` click) to call `speechSynthesis.cancel()`, instantly stopping the greeting audio.

### 5. Color-Coded Question Matrix and Transitions
- **Dynamic Grid Styles**: Updated the Question Grid layout to handle `attended` vs `unattended` styling:
  - **Attended (Green)**: High-contrast green border, semi-transparent background, and green glow box-shadow.
  - **Unattended (Red)**: Vivid red border, semi-transparent background, and red glow box-shadow.
  - **Active (White)**: Clean white border, scale transformation, and sharp white highlight shadow.
- **Transitions**: Added a smooth CSS transition effect (`transition-all duration-300`) to let grid items morph seamlessly between states as the backend grades answers.
- **Status Indicator**: Replaced generic placeholders in grid buttons with dynamic tags showing either the assigned marks (e.g. `3m`), `'unattended'`, or `'pending'`.

### 6. Screen Reader Elements (`aria-` Attributes)
- Added `aria-label` labels to all interactive items:
  - **Question Cards**: Announces question number, section, and status description (e.g., `"Question B1, Section B. Evaluated with 5 marks"`).
  - **View switchers**: Announces target tab description.
  - **Navigation buttons**: Previous/Next voice action helpers.
  - **Evaluate sliders**: Marks allocation controls.
- Defined keyboard entry parameters (`onKeyDown` and `tabIndex={0}`) for list items in the File Browser.

---

## 📂 Modified Files

| File | Changes Made |
| :--- | :--- |
| `frontend/src/index.css` | Defined CSS variables and rules for the global `.large-font-mode`. |
| `frontend/src/App.tsx` | Injected persistent large font state check during root component mount. |
| `frontend/src/components/common/WelcomeBanner.tsx` | Added mount-time TTS, dismiss cancellation, and Listen replay button. |
| `frontend/src/contexts/VoiceContext.tsx` | Integrated HTML5 SpeechSynthesis voice playback, dynamic wave animations, and spacebar listening prompts. |
| `frontend/src/pages/Dashboard.tsx` | Embedded Matrix status styling, color transitions, font toggles, and screen reader labels. |
| `frontend/src/pages/Settings.tsx` | Hooked voice rate and volume parameters to persist config. |
| `backend/api/routes.py` | Commented out server-local TTS to avoid duplicate speech output. |
