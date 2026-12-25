/**
 * contexts/VoiceContext.tsx — Global Voice Recording & View State (React Context)
 * ---------------------------------------------------------------------------
 * Status: [USED] Provider wraps the whole app in App.tsx; consumed via `useVoice()`
 *         by Dashboard, Microphone, and useKeyboardShortcuts.
 * Purpose:
 *   - Records microphone audio via browser MediaRecorder and uploads it to
 *     `POST /api/voice/command` (Faster-Whisper STT on the backend).
 *   - Sends typed/manual commands to `POST /api/text-command`.
 *   - Speaks responses using backend `pyttsx3` locally, with automatic browser
 *     Web Speech API (`window.speechSynthesis`) fallback when deployed remotely.
 *   - Maps recognized intents (e.g. "check_answer", "summary") to `currentView`
 *     so Dashboard automatically switches panels on voice commands.
 *   - Triggers PDF/Excel/Print downloads when export intents run.
 *
 * Unused exported state/functions flagged below:
 *   - [UNUSED] voiceConfidence  (set to 95/100, never displayed in the UI)
 *   - [UNUSED] clearHistory     (defined and exposed, never called by any button)
 */
import React, { createContext, useContext, useState } from 'react';
import { api } from '../services/api';
import { useSession } from './SessionContext';

export type ViewMode = 'file_browser' | 'workspace' | 'check_answer' | 'summary' | 'result' | 'revaluation';

export interface VoiceLogEntry {
  id: string;
  sender: 'teacher' | 'system';
  text: string;
  timestamp: string;
}

export interface CommandState {
  transcript: string;
  intent: string;
  value?: any;
  response: string;
  timestamp?: number;
}

interface VoiceContextType {
  isListening: boolean;
  isThinking: boolean;
  isSpeaking: boolean;
  lastTranscript: string;
  voiceConfidence: number;
  commandHistory: string[];
  voiceLog: VoiceLogEntry[];
  currentView: ViewMode;
  setCurrentView: (view: ViewMode) => void;
  triggerVoiceCommand: () => Promise<void>;
  addManualCommand: (cmd: string) => Promise<void>;
  clearHistory: () => void;
  lastCommand: CommandState | null;
  setLastCommand: (cmd: CommandState | null) => void;
}

const VoiceContext = createContext<VoiceContextType | undefined>(undefined);

const convertNumberWordsToDigits = (text: string): string => {
  const map: { [key: string]: string } = {
    'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4',
    'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9',
    'ten': '10', 'eleven': '11', 'twelve': '12', 'thirteen': '13',
    'fourteen': '14', 'fifteen': '15', 'sixteen': '16', 'seventeen': '17',
    'eighteen': '18', 'nineteen': '19', 'twenty': '20'
  };
  let normalized = text.toLowerCase();
  Object.keys(map).forEach(word => {
    const regex = new RegExp(`\\b${word}\\b`, 'g');
    normalized = normalized.replace(regex, map[word]);
  });
  return normalized;
};

const cleanSystemResponse = (text: string): string => {
  if (!text) return '';

  // 1. Welcome Guide / Onboarding instructions
  if (text.includes("Welcome to Blind Evaluator") && text.includes("scan files")) {
    return "System Ready. Voice controls scan, open, read, next, previous, give marks, go to question, finish, help, stop active.";
  }

  // 2. Similarity analysis responses (often very long and congested)
  if (text.includes("similarity score of") || text.includes("concepts matched")) {
    return text.replace(/The similarity analysis indicates/gi, "Analysis:")
      .replace(/concepts that matched are/gi, "Matched:")
      .replace(/concepts that are missing/gi, "Missing:")
      .replace(/We recommend giving/gi, "Rec:")
      .substring(0, 147) + '...';
  }

  // 3. General list-like responses (like listing files or evaluation summary)
  if (text.includes("Here are the files available") || text.includes("file 1:")) {
    return "Available files scanned and ready. Say 'open file [number]' to evaluate.";
  }

  // 4. Standard speech repetition or help
  if (text.includes("All available commands are")) {
    return "Help Menu: [scan files, open file X, read file, next, previous, give X marks, go to question X, finish evaluation]";
  }

  // 5. Truncate general very long messages to prevent congestion
  if (text.length > 150) {
    return text.substring(0, 147) + '...';
  }

  return text;
};

export const VoiceProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { announcement, triggerAnnouncement, syncWithBackend } = useSession();

  const [isListening, setIsListening] = useState<boolean>(false);
  const [isThinking, setIsThinking] = useState<boolean>(false);
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [lastTranscript, setLastTranscript] = useState<string>('');
  // [UNUSED] Exposed in VoiceContext but never rendered in any component
  const [voiceConfidence, setVoiceConfidence] = useState<number>(0);
  const [commandHistory, setCommandHistory] = useState<string[]>([]);
  const [voiceLog, setVoiceLog] = useState<VoiceLogEntry[]>([]);
  const [currentView, setCurrentView] = useState<ViewMode>('file_browser');
  const [mediaRecorder, setMediaRecorder] = useState<MediaRecorder | null>(null);
  const [lastCommand, setLastCommand] = useState<CommandState | null>(null);

  // Text-to-Speech: use backend SAPI5 locally, with browser Web Speech API fallback for web/cloud deployment
  React.useEffect(() => {
    if (!announcement || announcement.trim() === '') return;

    const speakWithBrowser = (text: string): Promise<void> => {
      return new Promise((resolve) => {
        if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
          resolve();
          return;
        }
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        const savedSpeed = parseFloat(localStorage.getItem('speech_speed') || '1.0');
        const savedVolume = parseFloat(localStorage.getItem('speech_volume') || '1.0');
        utterance.rate = Number.isFinite(savedSpeed) ? savedSpeed : 1.0;
        utterance.volume = Number.isFinite(savedVolume) ? savedVolume : 1.0;
        utterance.onend = () => resolve();
        utterance.onerror = () => resolve();
        window.speechSynthesis.speak(utterance);
      });
    };

    const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
    const isLocalBackend = /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?/i.test(apiBase);

    const speakAnnouncement = async () => {
      setIsSpeaking(true);
      try {
        if (isLocalBackend) {
          await api.speak(announcement);
        } else {
          await speakWithBrowser(announcement);
        }
      } catch {
        await speakWithBrowser(announcement);
      } finally {
        setIsSpeaking(false);
      }
    };
    speakAnnouncement();
  }, [announcement]);

  const updateViewFromIntent = (intent: string) => {
    if (!intent) return;
    const cleanIntent = intent.toLowerCase().trim();
    if (cleanIntent === 'scan_files' || cleanIntent === 'close_file') {
      setCurrentView('file_browser');
    } else if (cleanIntent === 'open_file' || cleanIntent === 'open_latest_file' || cleanIntent === 'where_am_i' || cleanIntent === 'current_question') {
      setCurrentView('workspace');
    } else if (cleanIntent === 'check_answer') {
      setCurrentView('check_answer');
    } else if (cleanIntent === 'summary' || cleanIntent === 'evaluation_status' || cleanIntent === 'attended_questions' || cleanIntent === 'show_marks' || cleanIntent === 'show_total_marks') {
      setCurrentView('summary');
    } else if (cleanIntent === 'finish_evaluation' || cleanIntent === 'show_result') {
      setCurrentView('result');
    } else if (cleanIntent === 'revaluate' || cleanIntent === 'show_history') {
      setCurrentView('revaluation');
    } else if (['next', 'previous', 'go_to_question', 'give_marks', 'add_marks', 'reduce_marks', 'read_answer', 'read_file', 'repeat', 'yes', 'no'].includes(cleanIntent)) {
      setCurrentView(prev => (prev === 'file_browser' ? 'workspace' : prev));
    }
  };

  const startRecording = async () => {
    setLastCommand(null);
    try {
      await api.startVoice();

      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
      const chunks: Blob[] = [];

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) {
          chunks.push(e.data);
        }
      };

      recorder.onstop = async () => {
        stream.getTracks().forEach(track => track.stop());

        setIsListening(false);
        setIsThinking(true);

        const audioBlob = new Blob(chunks, { type: 'audio/webm' });
        try {
          const res = await api.uploadVoiceCommand(audioBlob);
          setLastCommand({
            transcript: res.transcript || '',
            intent: res.intent || '',
            value: res.value,
            response: res.response || '',
            timestamp: Date.now()
          });

          const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
          const newEntries: VoiceLogEntry[] = [
            {
              id: `teacher-${Date.now()}`,
              sender: 'teacher',
              text: res.transcript || '...',
              timestamp
            },
            {
              id: `system-${Date.now() + 1}`,
              sender: 'system',
              text: cleanSystemResponse(res.response || 'No response from system.'),
              timestamp
            }
          ];

          setVoiceLog(prev => [...prev, ...newEntries]);
          setLastTranscript(res.transcript || '');
          setVoiceConfidence(95);
          setCommandHistory(prev => [res.transcript || '...', ...prev.slice(0, 9)]);

          triggerAnnouncement(res.response || '');

          if (res.intent) {
            updateViewFromIntent(res.intent);
          }

          // Sync session
          const sessionData = await api.getSession();
          syncWithBackend(sessionData);

          if (sessionData.register_number) {
            if (res.intent === 'export_pdf') {
              api.exportPDF(sessionData.register_number);
            } else if (res.intent === 'export_excel') {
              api.exportExcel(sessionData.register_number);
            } else if (res.intent === 'print_result') {
              api.exportPrint(sessionData.register_number);
            }
          }

        } catch (err) {
          console.error("Voice execution failed:", err);
          triggerAnnouncement("Voice command failed. Please try again.");
        } finally {
          setIsThinking(false);
        }
      };

      // Speak feedback before recording to prevent capturing system voice feedback echo
      setIsSpeaking(true);
      try {
        await api.speak("Listening for your command.");
      } catch (err) {
        console.error("Listening cue failed:", err);
      } finally {
        setIsSpeaking(false);
        recorder.start();
        setMediaRecorder(recorder);
        setIsListening(true);
        setLastTranscript('Listening...');
      }
    } catch (err) {
      console.error("Failed to start voice capture:", err);
      setIsListening(false);
      setLastTranscript('Failed to access microphone.');
      triggerAnnouncement('Could not access microphone.');
    }
  };

  const stopRecording = async () => {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
      try {
        await api.stopVoice();
      } catch (err) {
        console.warn("Backend stop recording call failed:", err);
      }
      mediaRecorder.stop();
      setMediaRecorder(null);
    }
  };

  const triggerVoiceCommand = async () => {
    if (!isListening) {
      await startRecording();
    } else {
      await stopRecording();
    }
  };

  const addManualCommand = async (cmd: string) => {
    setLastCommand(null);
    setIsThinking(true);
    setLastTranscript(cmd);
    setVoiceConfidence(100);

    const processedCmd = convertNumberWordsToDigits(cmd);
    const normalized = processedCmd.toLowerCase().trim();
    setCommandHistory(prev => [cmd, ...prev.slice(0, 9)]);

    const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    setVoiceLog(prev => [...prev, {
      id: `teacher-${Date.now()}`,
      sender: 'teacher',
      text: cmd,
      timestamp
    }]);

    try {
      const res = await api.sendCommand(normalized);
      setLastCommand({
        transcript: res.transcript || cmd,
        intent: res.intent || '',
        value: res.value,
        response: res.response || '',
        timestamp: Date.now()
      });
      const responseText = res.response || '';
      const intent = res.intent || '';

      setVoiceLog(prev => [...prev, {
        id: `system-${Date.now() + 1}`,
        sender: 'system',
        text: cleanSystemResponse(responseText),
        timestamp
      }]);

      triggerAnnouncement(responseText);

      if (intent) {
        updateViewFromIntent(intent);
      }

      // Sync session
      const sessionData = await api.getSession();
      syncWithBackend(sessionData);

      if (sessionData.register_number) {
        if (intent === 'export_pdf') {
          api.exportPDF(sessionData.register_number);
        } else if (intent === 'export_excel') {
          api.exportExcel(sessionData.register_number);
        } else if (intent === 'print_result') {
          api.exportPrint(sessionData.register_number);
        }
      }
    } catch (error) {
      console.error("Manual command execution failed:", error);
      triggerAnnouncement("Command failed. Please try again.");
    } finally {
      setIsThinking(false);
    }
  };

  // [UNUSED] Exposed in VoiceContext but no UI button calls it
  const clearHistory = () => {
    setCommandHistory([]);
    setVoiceLog([]);
  };

  return (
    <VoiceContext.Provider value={{
      isListening,
      isThinking,
      isSpeaking,
      lastTranscript,
      voiceConfidence,
      commandHistory,
      voiceLog,
      currentView,
      setCurrentView,
      triggerVoiceCommand,
      addManualCommand,
      clearHistory,
      lastCommand,
      setLastCommand
    }}>
      {children}
    </VoiceContext.Provider>
  );
};

export const useVoice = () => {
  const context = useContext(VoiceContext);
  if (context === undefined) {
    throw new Error('useVoice must be used within a VoiceProvider');
  }
  return context;
};
