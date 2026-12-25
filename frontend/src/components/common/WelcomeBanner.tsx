/**
 * components/common/WelcomeBanner.tsx — First-Load Onboarding Modal
 * ---------------------------------------------------------------------------
 * Status: [USED] Rendered by Dashboard.tsx while `showWelcome` is true.
 * Purpose:
 *   - Displays the voice command quick-start guide when the dashboard opens.
 *   - Speaks welcome instructions aloud via `api.speak()` on mount.
 *   - Dismisses when the user clicks the button or presses Spacebar
 *     (and calls `api.stopSpeak()` to stop the greeting audio).
 */
import React, { useCallback, useEffect, useRef } from 'react';
import { api } from '../../services/api';

interface WelcomeBannerProps {
  onDismiss: () => void;
}

export const WelcomeBanner: React.FC<WelcomeBannerProps> = ({ onDismiss }) => {
  const hasSpoken = useRef(false);

  const speakWithBrowser = (text: string) => {
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    const voices = window.speechSynthesis.getVoices();
    const femaleVoice = voices.find((v) =>
      /female|zira|aria|jenny|neerja|heera|samantha|victoria|karen|hazel|susan|libby|sonia/i.test(v.name)
    );
    if (femaleVoice) utterance.voice = femaleVoice;
    const savedSpeed = parseFloat(localStorage.getItem('speech_speed') || '1.0');
    const savedVolume = parseFloat(localStorage.getItem('speech_volume') || '1.0');
    utterance.rate = Number.isFinite(savedSpeed) ? savedSpeed : 1.0;
    utterance.volume = Number.isFinite(savedVolume) ? savedVolume : 1.0;
    window.speechSynthesis.speak(utterance);
  };

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
  const isLocalBackend = /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?/i.test(apiBase);

  const speakWelcome = async (force = false) => {
    if (!force && hasSpoken.current) return;
    hasSpoken.current = true;
    const msg = "Welcome to Blind Evaluator. This is a voice-controlled evaluation system. To find answer sheets, say scan files. To open a file, say open file 1. To read a file, say read file. To go to next question, say next. To go to previous question, say previous. To give marks, say give 3 marks. To go to question number, say go to question 5. To finish, say finish evaluation. For all commands, say help. To exit, say stop. Press Spacebar or click the button to dismiss.";
    try {
      if (isLocalBackend) {
        await api.speak(msg);
      } else {
        speakWithBrowser(msg);
      }
    } catch {
      speakWithBrowser(msg);
    }
  };

  const handleDismiss = useCallback(async () => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    if (isLocalBackend) {
      try {
        await api.stopSpeak();
      } catch (err) {
        console.warn("Failed to stop welcome speech:", err);
      }
    }
    onDismiss();
  }, [onDismiss, isLocalBackend]);

  // Listen for spacebar key down to dismiss
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.code === 'Space') {
        event.preventDefault();
        event.stopPropagation();
        event.stopImmediatePropagation();
        handleDismiss();
      }
    };
    window.addEventListener('keydown', handleKeyDown, true);
    return () => window.removeEventListener('keydown', handleKeyDown, true);
  }, [handleDismiss]);

  useEffect(() => {
    // Speak on load
    speakWelcome();
  }, []);

  return (
    <div
      className="relative border border-zinc-700 bg-zinc-950 p-6 rounded-md flex flex-col space-y-4 mb-4 select-none animate-in fade-in zoom-in duration-300"
      role="region"
      aria-label="System onboarding guide and voice instructions"
    >
      <div className="absolute -top-2.5 left-4 bg-black px-2 text-white font-mono text-xs uppercase tracking-widest">
        SYSTEM GUIDE
      </div>

      <div className="space-y-3 font-mono">
        <h2 className="text-lg font-bold text-green-400">Welcome to Blind Evaluator</h2>
        <p className="text-sm text-zinc-300 leading-relaxed">
          This is a voice-controlled evaluation system. To find answer sheets, say <span className="text-yellow-400 font-semibold">"scan files"</span>.
          To open a file, say <span className="text-yellow-400 font-semibold">"open file 1"</span>.
          To read a file, say <span className="text-yellow-400 font-semibold">"read file"</span>.
          To go to next question, say <span className="text-yellow-400 font-semibold">"next"</span>.
          To go to previous question, say <span className="text-yellow-400 font-semibold">"previous"</span>.
          To give marks, say <span className="text-yellow-400 font-semibold">"give 3 marks"</span>.
          To go to question number, say <span className="text-yellow-400 font-semibold">"go to question 5"</span>.
          To finish, say <span className="text-yellow-400 font-semibold">"finish evaluation"</span>.
          For all commands, say <span className="text-yellow-400 font-semibold">"help"</span>.
          To exit, say <span className="text-yellow-400 font-semibold">"stop"</span>.
        </p>
      </div>

      <div className="flex justify-between items-center pt-2 text-xs text-zinc-500">
        <span>Press <kbd className="px-1.5 py-0.5 bg-zinc-800 text-white rounded">Spacebar</kbd> or click the button to dismiss</span>
        <div className="flex space-x-2">
          <button
            onClick={() => speakWelcome(true)}
            className="px-4 py-2 border border-zinc-700 text-zinc-400 hover:bg-zinc-900 active:bg-zinc-800 font-bold uppercase transition-colors cursor-pointer text-xs"
            aria-label="Listen to welcome instructions again"
          >
            [ Listen ]
          </button>
          <button
            onClick={handleDismiss}
            className="px-4 py-2 border border-green-500 text-green-400 hover:bg-green-500/10 active:bg-green-500/20 font-bold uppercase transition-colors cursor-pointer text-xs"
            aria-label="Dismiss welcome banner"
          >
            [ Got it! ]
          </button>
        </div>
      </div>
    </div>
  );
};

export default WelcomeBanner;
