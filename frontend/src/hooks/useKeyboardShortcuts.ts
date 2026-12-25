/**
 * hooks/useKeyboardShortcuts.ts — Global Keyboard Accessibility Hook
 * ---------------------------------------------------------------------------
 * Status: [USED] Called by Dashboard.tsx.
 * Purpose: Lets teachers operate the app without a mouse (ignored while typing in an input):
 *   - Space             -> Start / stop microphone recording
 *   - ArrowRight / Left -> Next / previous question
 *   - C                 -> Check answer against answer key & open check view
 *   - 0-9 (or Numpad)   -> Assign 0-9 marks to current question
 *   - T                 -> Assign 10 marks to current question
 *   - H                 -> Speak keyboard shortcut help
 */
import { useEffect } from 'react';
import { useSession } from '../contexts/SessionContext';
import { useVoice } from '../contexts/VoiceContext';

export const useKeyboardShortcuts = () => {
  const { nextQuestion, prevQuestion, checkAnswer, assignMarks, triggerAnnouncement } = useSession();
  const { triggerVoiceCommand, setCurrentView } = useVoice();

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      // Ignore shortcuts if the user is typing inside text input fields
      const activeEl = document.activeElement;
      const isInput = activeEl instanceof HTMLInputElement || activeEl instanceof HTMLTextAreaElement;
      if (isInput) return;

      // Ignore if user is holding down modifiers (e.g. Ctrl, Alt, Meta) to prevent overriding browser shortcuts
      if (event.ctrlKey || event.altKey || event.metaKey) return;

      const key = event.code;

      switch (key) {
        // Spacebar: Trigger Voice Assistant microphone
        case 'Space':
          event.preventDefault();
          triggerVoiceCommand();
          break;

        // ArrowRight: Navigate to next question
        case 'ArrowRight':
          event.preventDefault();
          nextQuestion();
          break;

        // ArrowLeft: Navigate to previous question
        case 'ArrowLeft':
          event.preventDefault();
          prevQuestion();
          break;

        // C Key: Check similarity and suggest marks
        case 'KeyC':
          event.preventDefault();
          checkAnswer();
          setCurrentView('check_answer');
          break;

        // Digits 1-9 & Numpad 1-9: Assign 1-9 marks
        case 'Digit1':
        case 'Digit2':
        case 'Digit3':
        case 'Digit4':
        case 'Digit5':
        case 'Digit6':
        case 'Digit7':
        case 'Digit8':
        case 'Digit9':
        case 'Numpad1':
        case 'Numpad2':
        case 'Numpad3':
        case 'Numpad4':
        case 'Numpad5':
        case 'Numpad6':
        case 'Numpad7':
        case 'Numpad8':
        case 'Numpad9':
          event.preventDefault();
          const parsedVal = parseInt(event.key);
          if (!isNaN(parsedVal)) {
            assignMarks(parsedVal);
          }
          break;

        // Digit 0 & Numpad 0: Assign 0 marks
        case 'Digit0':
        case 'Numpad0':
          event.preventDefault();
          assignMarks(0);
          break;

        // T Key: Assign 10 marks
        case 'KeyT':
          event.preventDefault();
          assignMarks(10);
          break;

        // H Key: Speak Help commands announcement
        case 'KeyH':
          event.preventDefault();
          triggerAnnouncement(
            "Keyboard shortcuts list. Press Spacebar to record voice commands. Use Left and Right Arrow keys to change active questions. Press C key to check current answer. Press numbers 0 through 9, or press key T to assign 10 marks."
          );
          break;

        default:
          break;
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [nextQuestion, prevQuestion, checkAnswer, assignMarks, triggerVoiceCommand, triggerAnnouncement, setCurrentView]);
};
