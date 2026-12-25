/**
 * pages/Dashboard.tsx — Main Single-Page Evaluation Console
 * ---------------------------------------------------------------------------
 * Status: [USED] Rendered by App.tsx for all routes except "/".
 * Purpose: Contains the entire interactive UI, switching panels via `currentView`
 *          from VoiceContext:
 *            - 'file_browser'  -> List of answer sheets (.pdf/.docx/.txt) to open
 *            - 'workspace'     -> Active question, student answer, marking controls
 *            - 'check_answer'  -> Answer key comparison, similarity score & keywords
 *            - 'summary'       -> Section-wise progress & attended/skipped matrix
 *            - 'result'        -> Final Best-of-N result, grade & Excel/PDF/Print export
 *            - 'revaluation'   -> Update marks with reason & view audit trail
 *
 * Also includes:
 *   - Helper components: `FileThumbnail`, `TerminalPanel`, and helper `getGradeColor`
 *   - Accessibility tools: Read Aloud on hover/focus, Magnifier overlay,
 *     Eye Protection filter, Zoom toggle, Light/Dark theme, Dashboard Summary TTS
 *   - Active Command Visualizer HUD overlay (bottom-right, driven by `lastCommand`)
 *   - Keyboard shortcuts wired through `useKeyboardShortcuts()`
 *
 * Note: This file is large (~2,225 lines) because all views live in one page.
 *       Every helper component, handler, and lucide icon import here is actively used.
 */
import React, { useEffect, useState, useRef } from 'react';
import { useSession } from '../contexts/SessionContext';
import { useVoice } from '../contexts/VoiceContext';
import type { ViewMode } from '../contexts/VoiceContext';
import { WelcomeBanner } from '../components/common/WelcomeBanner';
import { useKeyboardShortcuts } from '../hooks/useKeyboardShortcuts';
import { api } from '../services/api';
import {
  Mic,
  MicOff,
  Award,
  Sparkles,
  FileText,
  User,
  ArrowRight,
  ArrowLeft,
  Compass,
  FileCheck,
  ZoomIn,
  RefreshCw,
  Sun,
  Moon,
  Settings as SettingsIcon,
  Volume2,
  Search,
  Megaphone
} from 'lucide-react';

const FileThumbnail: React.FC<{ name: string; isActive: boolean }> = ({ name, isActive }) => {
  const ext = name.split('.').pop()?.toLowerCase();

  if (ext === 'pdf') {
    return (
      <div className={`w-full aspect-[4/3] rounded bg-red-950/15 border border-red-500/20 flex flex-col items-center justify-center relative transition-all duration-300 group-hover:bg-red-950/25 group-hover:border-red-500/40 ${isActive ? 'bg-red-500/10 border-red-500' : ''}`}>
        <svg className="w-12 h-12 text-red-500 drop-shadow-[0_0_8px_rgba(239,68,68,0.3)]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
          <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 0 0-3.375-3.375h-1.5A1.125 1.125 0 0 0 13.5 7.125v-1.5a3.375 3.375 0 0 0-3.375-3.375H8.25m.75 12l3 3m0 0l3-3m-3 3v-6m-1.5-9H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 0 0-9-9z" />
        </svg>
        <span className="absolute bottom-2 right-2 text-[8px] font-extrabold bg-red-600 text-white px-1.5 py-0.5 rounded tracking-wider">PDF</span>
      </div>
    );
  }

  if (ext === 'docx' || ext === 'doc') {
    return (
      <div className={`w-full aspect-[4/3] rounded bg-blue-950/15 border border-blue-500/20 flex flex-col items-center justify-center relative transition-all duration-300 group-hover:bg-blue-950/25 group-hover:border-blue-500/40 ${isActive ? 'bg-blue-500/10 border-blue-500' : ''}`}>
        <svg className="w-12 h-12 text-blue-500 drop-shadow-[0_0_8px_rgba(59,130,246,0.3)]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
          <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 0 0-3.375-3.375h-1.5A1.125 1.125 0 0 0 13.5 7.125v-1.5a3.375 3.375 0 0 0-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 0 0-9-9z" />
        </svg>
        <span className="absolute bottom-2 right-2 text-[8px] font-extrabold bg-blue-600 text-white px-1.5 py-0.5 rounded tracking-wider">DOCX</span>
      </div>
    );
  }

  // Default to text file or other format
  return (
    <div className={`w-full aspect-[4/3] rounded bg-zinc-900 border border-zinc-800 flex flex-col items-center justify-center relative transition-all duration-300 group-hover:bg-zinc-850 group-hover:border-zinc-700 ${isActive ? 'bg-zinc-800 border-zinc-700' : ''}`}>
      <svg className="w-12 h-12 text-zinc-400 drop-shadow-[0_0_8px_rgba(255,255,255,0.05)]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
        <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 0 0-3.375-3.375h-1.5A1.125 1.125 0 0 0 13.5 7.125v-1.5a3.375 3.375 0 0 0-3.375-3.375H8.25m0 12.75h7.5m-7.5-3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 0 0-9-9z" />
      </svg>
      <span className="absolute bottom-2 right-2 text-[8px] font-extrabold bg-zinc-700 text-white px-1.5 py-0.5 rounded tracking-wider">TXT</span>
    </div>
  );
};

const getGradeColor = (grade: string) => {
  switch (grade?.toUpperCase()) {
    case 'O': return '#ffd700';
    case 'A': return '#2e7d32';
    case 'B': return '#1565c0';
    case 'C': return '#f57c00';
    case 'D': return '#e65100';
    case 'F': return '#c62828';
    default: return '#5a5a7a';
  }
};

const TerminalPanel: React.FC<{
  title: string;
  children: React.ReactNode;
  className?: string;
  headerRight?: React.ReactNode;
  style?: React.CSSProperties;
  titleBg?: string;
}> = ({ title, children, className = "", headerRight, style, titleBg }) => (
  <div
    style={style}
    className={`relative border border-zinc-700 bg-zinc-950/40 backdrop-blur-md p-5 rounded-md flex flex-col shadow-lg shadow-black/50 ${className}`}
  >
    <div
      style={titleBg ? { backgroundColor: titleBg } : undefined}
      className="absolute -top-3 left-4 bg-black border border-zinc-800 px-3 py-0.5 text-zinc-400 font-mono text-[10px] uppercase tracking-widest flex items-center space-x-1.5 rounded-sm"
    >
      <div className="w-1.5 h-1.5 rounded-full bg-zinc-600"></div>
      <span>{title}</span>
    </div>
    {headerRight && (
      <div
        style={titleBg ? { backgroundColor: titleBg } : undefined}
        className="absolute -top-3 right-4 bg-black border border-zinc-800 px-3 py-0.5 text-zinc-500 font-mono text-[10px] rounded-sm"
      >
        {headerRight}
      </div>
    )}
    <div className="font-mono text-zinc-300 text-sm flex-1 overflow-auto mt-1">
      {children}
    </div>
  </div>
);

export const Dashboard: React.FC = () => {
  useKeyboardShortcuts();
  const {
    activeFile,
    student,
    questions,
    currentQuestionIndex,
    questionMarks,
    comparison,
    finalResult,
    availableFiles,
    auditHistory,
    attendedQuestions,
    openFile,
    nextQuestion,
    prevQuestion,
    goToQuestion,
    assignMarks,
    finishGrading,
    revaluateQuestion,
    loadFilesList,
    syncWithBackend,
    loading
  } = useSession();

  const {
    isListening,
    isThinking,
    voiceLog,
    currentView,
    setCurrentView,
    addManualCommand,
    triggerVoiceCommand,
    lastCommand,
    setLastCommand
  } = useVoice();

  const [currentTime, setCurrentTime] = useState(new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
  const [showWelcome, setShowWelcome] = useState<boolean>(true);
  const [manualCmd, setManualCmd] = useState('');
  const [zoomLevel, setZoomLevel] = useState<number>(() => {
    const saved = localStorage.getItem('zoom_level');
    return saved ? parseFloat(saved) : 1;
  });
  const [isDarkMode, setIsDarkMode] = useState<boolean>(() => {
    return localStorage.getItem('theme') !== 'light';
  });
  const [lastUpdatedQ, setLastUpdatedQ] = useState<string | null>(null);

  const [slideDirection, setSlideDirection] = useState<'next' | 'prev'>('next');
  const prevIndexRef = useRef<number>(currentQuestionIndex);

  useEffect(() => {
    if (currentQuestionIndex > prevIndexRef.current) {
      setSlideDirection('next');
    } else if (currentQuestionIndex < prevIndexRef.current) {
      setSlideDirection('prev');
    }
    prevIndexRef.current = currentQuestionIndex;
  }, [currentQuestionIndex]);

  // Clear visual status immediately on new voice commands being spoken/processed
  useEffect(() => {
    if (isListening || isThinking) {
      setLastCommand(null);
    }
  }, [isListening, isThinking, setLastCommand]);

  // Auto-dismiss the active visual command HUD overlay after a period of time
  useEffect(() => {
    if (lastCommand) {
      const timer = setTimeout(() => {
        setLastCommand(null);
      }, 10000);
      return () => clearTimeout(timer);
    }
  }, [lastCommand, setLastCommand]);

  // Accessibility states
  const [showSettingsMenu, setShowSettingsMenu] = useState(false);
  const [isReadAloudActive, setIsReadAloudActive] = useState(() => {
    return localStorage.getItem('is_read_aloud_active') === 'true';
  });
  const [speechVolume, setSpeechVolume] = useState(() => {
    const saved = localStorage.getItem('speech_volume');
    return saved ? parseFloat(saved) : 0.8;
  });
  const [isEyeProtectionActive, setIsEyeProtectionActive] = useState(() => {
    return localStorage.getItem('is_eye_protection_active') === 'true';
  });
  const [isMagnifierActive, setIsMagnifierActive] = useState(() => {
    return localStorage.getItem('is_magnifier_active') === 'true';
  });

  // Magnifier position and text
  const [magnifierPos, setMagnifierPos] = useState({ x: 0, y: 0 });
  const [magnifierText, setMagnifierText] = useState('');
  const [magnifierTag, setMagnifierTag] = useState('');
  const lastHoveredRef = useRef<HTMLElement | null>(null);
  const settingsMenuRef = useRef<HTMLDivElement>(null);

  // Persistence and effects
  useEffect(() => {
    localStorage.setItem('is_read_aloud_active', isReadAloudActive.toString());
  }, [isReadAloudActive]);

  useEffect(() => {
    localStorage.setItem('speech_volume', speechVolume.toString());
  }, [speechVolume]);

  useEffect(() => {
    localStorage.setItem('is_eye_protection_active', isEyeProtectionActive.toString());
    if (isEyeProtectionActive) {
      document.documentElement.classList.add('eye-protection-active');
    } else {
      document.documentElement.classList.remove('eye-protection-active');
    }
  }, [isEyeProtectionActive]);

  useEffect(() => {
    localStorage.setItem('is_magnifier_active', isMagnifierActive.toString());
  }, [isMagnifierActive]);

  // Click outside to close settings
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (settingsMenuRef.current && !settingsMenuRef.current.contains(e.target as Node)) {
        setShowSettingsMenu(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Text-To-Speech (TTS) helper
  const speak = (text: string) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.volume = speechVolume;
      const speed = parseFloat(localStorage.getItem('speech_speed') || '1.1');
      utterance.rate = speed;
      window.speechSynthesis.speak(utterance);
    }
  };

  // Speak dashboard summary
  const readDashboardSummary = () => {
    let text = `Dashboard Summary. View Mode is ${currentView.replace('_', ' ')}. `;
    if (student) {
      text += `Evaluating Student ${student.student_name}, Register Number ${student.register_number}. `;
    } else {
      text += "No active student evaluation session. ";
    }
    text += `Available student sheets: ${availableFiles.length}. `;
    if (questions.length > 0) {
      text += `Evaluation is ${progressPercent} percent complete. `;
      const activeQ = questions[currentQuestionIndex - 1];
      if (activeQ) {
        text += `Currently at question ${activeQ.question_no}. `;
        const marks = questionMarks[activeQ.question_no];
        text += `Assigned marks: ${marks !== undefined ? `${marks} out of 10` : 'pending'}. `;
      }
    }
    speak(text);
  };

  // Read aloud on Hover / Focus
  useEffect(() => {
    if (!isReadAloudActive) return;

    const handleHover = (e: MouseEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === 'BUTTON' || target.getAttribute('role') === 'button' || target.tagName === 'A' || target.tagName === 'INPUT')) {
        const label = target.getAttribute('aria-label') || target.innerText || (target as HTMLInputElement).placeholder || '';
        if (label) {
          speak(`Button: ${label}`);
        }
      }
    };

    const handleFocus = (e: FocusEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === 'BUTTON' || target.getAttribute('role') === 'button' || target.tagName === 'A' || target.tagName === 'INPUT')) {
        const label = target.getAttribute('aria-label') || target.innerText || (target as HTMLInputElement).placeholder || '';
        if (label) {
          speak(`Focused: ${label}`);
        }
      }
    };

    window.addEventListener('mouseover', handleHover);
    window.addEventListener('focusin', handleFocus);
    return () => {
      window.removeEventListener('mouseover', handleHover);
      window.removeEventListener('focusin', handleFocus);
    };
  }, [isReadAloudActive, speechVolume]);

  // Magnifier glass tracking
  useEffect(() => {
    if (!isMagnifierActive) {
      if (lastHoveredRef.current) {
        lastHoveredRef.current.classList.remove('magnified-hover');
        lastHoveredRef.current = null;
      }
      return;
    }

    const handleMouseMove = (e: MouseEvent) => {
      setMagnifierPos({ x: e.clientX, y: e.clientY });

      const target = document.elementFromPoint(e.clientX, e.clientY) as HTMLElement | null;
      if (target && target !== document.body && target !== document.documentElement) {
        if (lastHoveredRef.current !== target) {
          if (lastHoveredRef.current) {
            lastHoveredRef.current.classList.remove('magnified-hover');
          }
          const tag = target.tagName;
          if (['BUTTON', 'A', 'INPUT', 'SELECT', 'SPAN', 'P', 'H1', 'H2', 'H3', 'H4', 'TD', 'TH', 'DIV', 'LABEL', 'SVG'].includes(tag) || target.getAttribute('role') === 'button') {
            target.classList.add('magnified-hover');
            lastHoveredRef.current = target;
          } else {
            lastHoveredRef.current = null;
          }
        }

        let rawText = '';
        if (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA') {
          const inputEl = target as HTMLInputElement;
          rawText = inputEl.value || inputEl.placeholder || inputEl.ariaLabel || '';
        } else if (target.tagName === 'IMG') {
          rawText = (target as HTMLImageElement).alt || 'Image';
        } else {
          rawText = target.getAttribute('aria-label') || target.title || target.innerText || target.textContent || '';
        }

        const cleanText = rawText.replace(/\s+/g, ' ').trim();
        const truncated = cleanText.length > 50 ? cleanText.substring(0, 50) + '...' : cleanText;

        setMagnifierText(truncated);
        const roleOrTag = target.getAttribute('role') || target.tagName;
        setMagnifierTag(roleOrTag.toUpperCase());
      } else {
        if (lastHoveredRef.current) {
          lastHoveredRef.current.classList.remove('magnified-hover');
          lastHoveredRef.current = null;
        }
        setMagnifierText('');
        setMagnifierTag('');
      }
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      if (lastHoveredRef.current) {
        lastHoveredRef.current.classList.remove('magnified-hover');
        lastHoveredRef.current = null;
      }
    };
  }, [isMagnifierActive]);

  useEffect(() => {
    localStorage.setItem('theme', isDarkMode ? 'dark' : 'light');
    if (isDarkMode) {
      document.documentElement.classList.add('dark');
      document.documentElement.classList.remove('light');
    } else {
      document.documentElement.classList.add('light');
      document.documentElement.classList.remove('dark');
    }
  }, [isDarkMode]);

  useEffect(() => {
    localStorage.setItem('zoom_level', zoomLevel.toString());
  }, [zoomLevel]);

  const toggleZoom = () => {
    setZoomLevel(prev => {
      if (prev === 1) return 1.15;
      if (prev === 1.15) return 1.3;
      return 1;
    });
  };

  // Revaluation form states
  const [revalQNo, setRevalQNo] = useState('');
  const [revalMarks, setRevalMarks] = useState(0);
  const [revalReason, setRevalReason] = useState('');

  const logEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })), 60000);
    return () => clearInterval(timer);
  }, []);

  // Recover active session on page mount / refresh
  useEffect(() => {
    const recoverSession = async () => {
      try {
        const sessionData = await api.getSession();
        if (sessionData && sessionData.evaluation_started) {
          syncWithBackend(sessionData);
          if (sessionData.evaluation_finished) {
            setCurrentView('result');
          } else {
            setCurrentView('workspace');
          }
        }
      } catch (err) {
        console.warn("Session recovery failed:", err);
      }
    };
    recoverSession();
  }, [syncWithBackend, setCurrentView]);

  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [voiceLog, isListening, isThinking]);

  useEffect(() => {
    const activeQ = questions[currentQuestionIndex - 1]?.question_no;
    if (activeQ) {
      setLastUpdatedQ(activeQ);
      const timer = setTimeout(() => setLastUpdatedQ(null), 1000);
      return () => clearTimeout(timer);
    }
  }, [questionMarks, currentQuestionIndex, questions]);

  useEffect(() => {
    if (currentView === 'revaluation' && questions[currentQuestionIndex - 1]) {
      setRevalQNo(questions[currentQuestionIndex - 1].question_no);
      setRevalMarks(questionMarks[questions[currentQuestionIndex - 1].question_no] || 0);
    }
  }, [currentView, currentQuestionIndex, questions, questionMarks]);

  const handleWelcomeDismiss = () => {
    setShowWelcome(false);
  };

  const handleManualSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (manualCmd.trim()) {
      addManualCommand(manualCmd);
      setManualCmd('');
    }
  };

  const handleRevalSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (revalQNo && revalReason.trim()) {
      try {
        await revaluateQuestion(revalQNo, revalMarks, revalReason);
        setRevalReason('');
      } catch {
        alert("Failed to submit revaluation. Please check rules.");
      }
    }
  };

  const totalEvaluated = Object.keys(questionMarks).length;
  const progressPercent = questions.length > 0 ? Math.round((totalEvaluated / questions.length) * 100) : 0;

  const activeQuestionData = questions[currentQuestionIndex - 1];

  const getSectionBreakdown = () => {
    const secAQs = questions.filter(q => q.section === 'A');
    const secBQs = questions.filter(q => q.section === 'B');
    const secCQs = questions.filter(q => q.section === 'C');

    const gradedA = secAQs.filter(q => questionMarks[q.question_no] !== undefined);
    const gradedB = secBQs.filter(q => questionMarks[q.question_no] !== undefined);
    const gradedC = secCQs.filter(q => questionMarks[q.question_no] !== undefined);

    const marksA = secAQs.map(q => Math.min(questionMarks[q.question_no] || 0, 3)).sort((a, b) => b - a).slice(0, 5).reduce((sum, val) => sum + val, 0);
    const marksB = secBQs.map(q => Math.min(questionMarks[q.question_no] || 0, 5)).sort((a, b) => b - a).slice(0, 5).reduce((sum, val) => sum + val, 0);
    const marksC = secCQs.map(q => Math.min(questionMarks[q.question_no] || 0, 10)).sort((a, b) => b - a).slice(0, 2).reduce((sum, val) => sum + val, 0);

    return {
      A: { graded: gradedA.length, total: secAQs.length, marks: marksA, maxMarks: 15 },
      B: { graded: gradedB.length, total: secBQs.length, marks: marksB, maxMarks: 25 },
      C: { graded: gradedC.length, total: secCQs.length, marks: marksC, maxMarks: 20 },
    };
  };

  const fontClass = 'text-sm';
  const isReadAnswerActive = lastCommand && lastCommand.intent === 'read_answer';

  return (
    <div
      style={{ zoom: zoomLevel }}
      className="min-h-screen bg-black text-zinc-300 p-4 font-mono flex flex-col select-none transition-all duration-300 text-xs"
    >


      {/* Active Command Visualizer HUD */}
      {lastCommand && (
        <div className="fixed bottom-24 right-6 z-[100] max-w-sm w-full px-4 animate-in fade-in slide-in-from-bottom-4 duration-300">
          <div className="border border-green-500/50 bg-zinc-950/95 backdrop-blur-md p-4 rounded shadow-2xl shadow-green-500/10 flex flex-col space-y-3 font-mono">
            {/* Header */}
            <div className="flex justify-between items-center border-b border-zinc-900 pb-2">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 rounded-full bg-green-500 animate-ping"></div>
                <span className="text-[10px] text-green-400 font-extrabold uppercase tracking-widest">
                  Command Executed
                </span>
              </div>
              <button
                onClick={() => setLastCommand(null)}
                className="text-zinc-650 hover:text-white cursor-pointer font-bold text-xs"
              >
                &times;
              </button>
            </div>

            {/* Transcript / Spoken Text */}
            <div className="bg-zinc-900/60 p-2 border border-zinc-850 rounded">
              <div className="text-[8px] text-zinc-550 uppercase tracking-widest font-bold mb-1">Teacher Said</div>
              <div className="text-white font-bold text-xs italic">"{lastCommand.transcript}"</div>
            </div>

            {/* Intent-specific Visualizations */}
            {(() => {
              const intent = lastCommand.intent;
              const value = lastCommand.value;
              const response = lastCommand.response;

              // 1. Status / Evaluation Progress
              if (intent === 'evaluation_status') {
                return (
                  <div className="space-y-2 animate-panel-entry">
                    <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">Progress Visualization</div>
                    {/* Animated Progress Bar */}
                    <div className="space-y-1">
                      <div className="flex justify-between text-[10px]">
                        <span className="text-zinc-400">Completed: {Object.keys(questionMarks).length} / {questions.length}</span>
                        <span className="text-green-400 font-bold">{progressPercent}%</span>
                      </div>
                      <div className="w-full h-2.5 bg-zinc-900 border border-zinc-800 rounded-full overflow-hidden">
                        <div
                          className="h-full rounded-full transition-all duration-1000 ease-out animate-progress-wave"
                          style={{ width: `${progressPercent}%` }}
                        ></div>
                      </div>
                    </div>
                    {/* Status Info */}
                    <div className="text-[10px] text-zinc-400 leading-relaxed font-sans mt-2">
                      {response}
                    </div>
                  </div>
                );
              }

              // 2. Where am I / Pinpoint Location
              if (intent === 'where_am_i' || intent === 'current_question') {
                const activeQ = questions[currentQuestionIndex - 1];
                return (
                  <div className="space-y-2.5 animate-panel-entry">
                    <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">Pinpointing Location</div>
                    <div className="bg-zinc-900/40 p-2.5 border border-zinc-850 rounded flex items-center justify-between">
                      <div>
                        <span className="text-[8px] text-zinc-500 uppercase font-bold block">Active Section</span>
                        <span className="text-white font-extrabold text-sm">{activeQ ? `Section ${activeQ.section}` : 'N/A'}</span>
                      </div>
                      <div className="h-6 w-px bg-zinc-800"></div>
                      <div>
                        <span className="text-[8px] text-zinc-550 uppercase font-bold block">Question No</span>
                        <span className="text-green-400 font-extrabold text-sm">{activeQ ? activeQ.question_no : 'N/A'}</span>
                      </div>
                      <div className="h-6 w-px bg-zinc-800"></div>
                      <div>
                        <span className="text-[8px] text-zinc-550 uppercase font-bold block">Current Marks</span>
                        <span className="text-yellow-400 font-extrabold text-sm">
                          {activeQ ? `${questionMarks[activeQ.question_no] !== undefined ? questionMarks[activeQ.question_no] : 'PENDING'}` : '--'}
                        </span>
                      </div>
                    </div>
                    {/* Visual Radar Indicator */}
                    <div className="flex justify-around items-center bg-zinc-950 p-2 border border-zinc-900 rounded text-[9px] font-bold text-zinc-650">
                      <span className={activeQ?.section === 'A' ? 'text-green-400 font-black animate-pulse' : ''}>[ SEC A ]</span>
                      <span className={activeQ?.section === 'B' ? 'text-green-400 font-black animate-pulse' : ''}>[ SEC B ]</span>
                      <span className={activeQ?.section === 'C' ? 'text-green-400 font-black animate-pulse' : ''}>[ SEC C ]</span>
                    </div>
                  </div>
                );
              }

              // 3. Scan Files
              if (intent === 'scan_files') {
                return (
                  <div className="space-y-2.5 animate-panel-entry">
                    <div className="flex justify-between items-center text-[9px] font-bold uppercase tracking-widest text-green-400 border-b border-green-500/30 pb-1.5">
                      <span className="flex items-center space-x-1.5">
                        <span className="w-2 h-2 rounded-full bg-green-500 animate-ping"></span>
                        <span>Radar Scan Active</span>
                      </span>
                      <span className="bg-green-500/20 text-green-400 px-1.5 py-0.5 rounded border border-green-500/40 text-[8px] font-black uppercase animate-pulse">
                        LIVE INDEXING
                      </span>
                    </div>

                    <div className="bg-zinc-950 max-h-36 overflow-auto p-2 border border-green-500/40 rounded space-y-1.5 shadow-[inset_0_0_15px_rgba(34,197,94,0.15)]">
                      {availableFiles.map((f, idx) => (
                        <div
                          key={f.id}
                          style={{ animationDelay: `${idx * 120}ms` }}
                          className="flex items-center justify-between text-[10px] p-2 bg-green-950/30 border border-green-500/50 rounded shadow-[0_0_12px_rgba(34,197,94,0.2)] animate-in fade-in slide-in-from-left-2 duration-300 transition-all hover:border-green-400"
                        >
                          <div className="flex items-center space-x-2 truncate w-3/4">
                            <span className="w-4 h-4 rounded-full bg-green-500/20 text-green-400 font-extrabold flex items-center justify-center text-[8px] border border-green-500/40">
                              {f.id}
                            </span>
                            <span className="text-white font-bold truncate">{f.name}</span>
                          </div>
                          <span className="text-[8px] bg-green-500/25 text-green-300 border border-green-400 px-1.5 py-0.5 rounded font-black tracking-wider uppercase animate-pulse shadow-[0_0_8px_rgba(34,197,94,0.5)]">
                            ✓ DISCOVERED
                          </span>
                        </div>
                      ))}
                    </div>

                    <div className="flex justify-between items-center text-[9px] text-zinc-400 font-bold uppercase pt-1">
                      <span>Total Discovered: <strong className="text-green-400 font-black">{availableFiles.length} Sheets</strong></span>
                      <span className="text-green-400/90 text-[8px] tracking-wider font-extrabold">READY FOR EVALUATION</span>
                    </div>
                  </div>
                );
              }

              // 4. Show Marks / Show Total Marks
              if (intent === 'show_marks' || intent === 'show_total_marks') {
                const activeQ = questions[currentQuestionIndex - 1];
                return (
                  <div className="space-y-2 animate-panel-entry">
                    <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">Marks Scoreboard</div>
                    <div className="bg-zinc-900/60 p-3 border border-zinc-850 rounded text-center space-y-1">
                      <div className="text-[9px] text-zinc-500 uppercase font-bold">
                        {intent === 'show_total_marks' ? 'Evaluated Total Marks' : `Question ${activeQ?.question_no || '--'} Marks`}
                      </div>
                      <div className="text-3xl font-black text-green-400 animate-pulse">
                        {intent === 'show_total_marks'
                          ? `${Object.values(questionMarks).reduce((a, b) => Number(a) + Number(b), 0)}`
                          : `${activeQ ? (questionMarks[activeQ.question_no] !== undefined ? questionMarks[activeQ.question_no] : 'Pending') : '--'}`
                        }
                      </div>
                      <div className="text-[8px] text-zinc-550 uppercase">
                        {intent === 'show_total_marks' ? 'of Best-N sections combined' : `Max ${activeQ?.section === 'A' ? 3 : activeQ?.section === 'B' ? 5 : 10} Marks`}
                      </div>
                    </div>
                  </div>
                );
              }

              // 5. Yes / No Confirmation
              if (intent === 'yes' || intent === 'no') {
                const isYes = intent === 'yes';
                return (
                  <div className="space-y-2.5 animate-panel-entry">
                    <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">Teacher Confirmation Decision</div>
                    <div className={`border p-3 rounded text-center font-extrabold text-sm ${isYes
                      ? 'border-green-500 bg-green-500/10 text-green-400 shadow-md shadow-green-500/5 animate-marks-flash-green'
                      : 'border-red-500 bg-red-500/10 text-red-400 shadow-md shadow-red-500/5 animate-marks-flash-red'
                      }`}>
                      {isYes ? '✓ CONFIRMED (YES)' : '✗ CANCELLED (NO)'}
                    </div>
                    <div className="text-[9px] text-zinc-500 text-center leading-normal">
                      {response}
                    </div>
                  </div>
                );
              }

              // 6. Give Marks / Add Marks / Reduce Marks
              if (intent === 'give_marks' || intent === 'add_marks' || intent === 'reduce_marks') {
                const activeQ = questions[currentQuestionIndex - 1];
                const isIncrease = intent === 'add_marks';
                const isDecrease = intent === 'reduce_marks';
                return (
                  <div className="space-y-2.5 animate-panel-entry">
                    <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">Marks Mutation</div>
                    <div className={`p-4 border rounded text-center transition-all duration-500 ${isIncrease
                      ? 'border-green-500 bg-green-500/10 animate-marks-flash-green'
                      : isDecrease
                        ? 'border-red-500 bg-red-500/10 animate-marks-flash-red'
                        : 'border-green-500 bg-green-500/10 animate-marks-badge-pulse'
                      }`}>
                      <div className="flex justify-center items-center space-x-3 mb-2">
                        <span className="text-zinc-400 text-xs font-bold">
                          {intent === 'give_marks' ? 'Assigned' : isIncrease ? 'Added' : 'Reduced'}
                        </span>
                        <div className={`w-9 h-9 rounded-full flex items-center justify-center text-sm font-black border ${isIncrease
                          ? 'border-green-400 text-green-400 bg-green-950/40 animate-bounce'
                          : isDecrease
                            ? 'border-red-400 text-red-400 bg-red-950/40 animate-bounce'
                            : 'border-green-400 text-green-400 bg-green-950/40 animate-pulse'
                          }`}>
                          {value || 0}
                        </div>
                      </div>
                      <span className="text-white font-extrabold text-xs">
                        {activeQ ? `Question ${activeQ.question_no}` : 'Active Question'} score updated
                      </span>
                    </div>
                  </div>
                );
              }

              // 7. Open File
              if (intent === 'open_file' || intent === 'open_latest_file') {
                return (
                  <div className="space-y-2 animate-panel-entry">
                    <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">Student Sheet Loaded</div>
                    <div className="bg-zinc-900/40 p-2.5 border border-zinc-850 rounded space-y-1.5 text-[10px]">
                      <div>
                        <span className="text-zinc-550 uppercase tracking-wider text-[8px] font-bold block">Student Profile</span>
                        <span className="text-white font-bold">{student?.student_name || 'N/A'}</span>
                      </div>
                      <div>
                        <span className="text-zinc-550 uppercase tracking-wider text-[8px] font-bold block">Register Number</span>
                        <span className="text-green-400 font-mono font-bold">{student?.register_number || 'N/A'}</span>
                      </div>
                    </div>
                  </div>
                );
              }

              // 8. Repeat Command
              if (intent === 'repeat') {
                return (
                  <div className="space-y-2">
                    <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">Repeating Last Announcement</div>
                    <div className="bg-zinc-900/60 p-3.5 border border-zinc-850 rounded text-center animate-flash-highlight">
                      <span className="text-[8px] text-zinc-550 uppercase font-bold block mb-1">Audio Repeated</span>
                      <span className="text-green-400 font-extrabold text-xs">
                        "{response}"
                      </span>
                    </div>
                  </div>
                );
              }

              // 9. Load Answer Key
              if (intent === 'load_answer_key') {
                return (
                  <div className="space-y-2.5 animate-panel-entry">
                    <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">Answer Key Loader</div>
                    <div className="bg-green-500/10 border border-green-500 p-3 rounded text-center animate-pulse">
                      <div className="text-green-400 font-extrabold text-xs uppercase flex items-center justify-center space-x-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-green-500 animate-ping"></span>
                        <span>ANSWER KEY LOADED SUCCESSFULLY</span>
                      </div>
                      <span className="text-[9px] text-zinc-400 block mt-1.5">
                        Expected answer key is now displayed in the automated evaluation panel.
                      </span>
                    </div>
                  </div>
                );
              }

              // 10. Export PDF
              if (intent === 'export_pdf') {
                return (
                  <div className="space-y-2.5 animate-panel-entry">
                    <div className="text-[9px] text-zinc-550 uppercase tracking-widest font-bold">PDF Document Exporter</div>
                    <div className="bg-zinc-900/60 p-3 border border-zinc-850 rounded space-y-2">
                      <div className="flex justify-between text-[10px]">
                        <span className="text-zinc-400">Downloading PDF Report</span>
                        <span className="text-red-400 font-bold font-mono">1.2 MB</span>
                      </div>
                      <div className="w-full h-1.5 bg-zinc-950 border border-zinc-900 rounded-full overflow-hidden">
                        <div className="h-full bg-red-500 rounded-full animate-progress-wave w-full transition-all duration-1000"></div>
                      </div>
                      <span className="text-[9px] text-green-400 font-bold block text-center">✓ DOWNLOAD COMPLETE</span>
                    </div>
                  </div>
                );
              }

              // 11. Export Excel
              if (intent === 'export_excel') {
                return (
                  <div className="space-y-2.5 animate-panel-entry">
                    <div className="text-[9px] text-zinc-550 uppercase tracking-widest font-bold">Excel Spreadsheet Generator</div>
                    <div className="bg-zinc-900/60 p-3 border border-zinc-850 rounded space-y-2 text-[10px]">
                      <div className="flex justify-between font-bold">
                        <span className="text-white">Excel Report Generated</span>
                        <span className="text-green-400 font-mono">240 KB</span>
                      </div>
                      <div className="flex space-x-1.5 text-[8px] font-bold mt-1">
                        <span className="bg-green-500/10 text-green-400 px-1 py-0.5 rounded border border-green-500/20">[ Sheet 1: Scores ]</span>
                        <span className="bg-zinc-950 text-zinc-500 px-1 py-0.5 rounded border border-zinc-900">[ Sheet 2: Audits ]</span>
                      </div>
                    </div>
                  </div>
                );
              }

              // 12. Print Result
              if (intent === 'print_result') {
                return (
                  <div className="space-y-2.5 animate-panel-entry">
                    <div className="text-[9px] text-zinc-550 uppercase tracking-widest font-bold">Certificate Print Service</div>
                    <div className="bg-zinc-900/60 p-3 border border-zinc-850 rounded space-y-2 text-center text-[10px]">
                      <span className="text-white font-extrabold block">✓ PRINT DIALOG INITIATED</span>
                      <span className="text-zinc-550">Premium design with border certificate layout prepared.</span>
                    </div>
                  </div>
                );
              }

              // 13. Help Command
              if (intent === 'help') {
                return (
                  <div className="space-y-3 font-mono animate-panel-entry">
                    <div className="text-[9px] text-zinc-550 uppercase tracking-widest font-bold">Quick Voice Command Reference</div>
                    <div className="grid grid-cols-2 gap-2 text-[9px]">
                      <div className="p-2 bg-zinc-900/60 border border-zinc-850 rounded space-y-1">
                        <span className="text-green-400 font-extrabold block">"open file [num]"</span>
                        <span className="text-zinc-500">Load student answer sheet</span>
                      </div>
                      <div className="p-2 bg-zinc-900/60 border border-zinc-850 rounded space-y-1">
                        <span className="text-green-400 font-extrabold block">"give [num] marks"</span>
                        <span className="text-zinc-500">Grade active question</span>
                      </div>
                      <div className="p-2 bg-zinc-900/60 border border-zinc-850 rounded space-y-1">
                        <span className="text-green-400 font-extrabold block">"next" / "previous"</span>
                        <span className="text-zinc-500">Navigate questions</span>
                      </div>
                      <div className="p-2 bg-zinc-900/60 border border-zinc-850 rounded space-y-1">
                        <span className="text-green-400 font-extrabold block">"where am i"</span>
                        <span className="text-zinc-500">Locate active question</span>
                      </div>
                    </div>
                    <div className="text-[8.5px] text-zinc-550 italic text-center">Say "more commands" to view all remaining commands.</div>
                  </div>
                );
              }

              // 14. More Commands Reference
              if (intent === 'more_commands') {
                return (
                  <div className="space-y-3 font-mono animate-panel-entry">
                    <div className="text-[9px] text-zinc-550 uppercase tracking-widest font-bold">Extended Command Reference</div>
                    <div className="grid grid-cols-2 gap-2 text-[9px]">
                      <div className="p-2 bg-zinc-900/60 border border-zinc-850 rounded space-y-1">
                        <span className="text-yellow-400 font-extrabold block">"revaluate [num]"</span>
                        <span className="text-zinc-500">Submit question audit</span>
                      </div>
                      <div className="p-2 bg-zinc-900/60 border border-zinc-850 rounded space-y-1">
                        <span className="text-yellow-400 font-extrabold block">"export pdf / excel"</span>
                        <span className="text-zinc-500">Download report cards</span>
                      </div>
                      <div className="p-2 bg-zinc-900/60 border border-zinc-850 rounded space-y-1">
                        <span className="text-yellow-400 font-extrabold block">"finish evaluation"</span>
                        <span className="text-zinc-500">Calculate final score</span>
                      </div>
                      <div className="p-2 bg-zinc-900/60 border border-zinc-850 rounded space-y-1">
                        <span className="text-yellow-400 font-extrabold block">"stop"</span>
                        <span className="text-zinc-500">Save session and exit</span>
                      </div>
                    </div>
                  </div>
                );
              }

              // 15. Summary Section Breakdown
              if (intent === 'summary') {
                const breakdown = getSectionBreakdown();
                return (
                  <div className="space-y-3 font-mono animate-panel-entry">
                    <div className="text-[9px] text-zinc-550 uppercase tracking-widest font-bold">Evaluation Summary</div>

                    <div className="space-y-2 text-xs">
                      {/* Section A */}
                      <div className="bg-zinc-950 p-2 border border-zinc-900 rounded">
                        <div className="flex justify-between items-center mb-1">
                          <span className="text-white font-bold">Section A</span>
                          <span className="text-[10px] text-zinc-500 font-bold">{breakdown.A.graded}/{breakdown.A.total} {breakdown.A.graded === breakdown.A.total ? '✅' : '⏳'}</span>
                        </div>
                        <div className="flex items-center justify-between text-[11px]">
                          <span className="font-mono text-green-400">
                            {Array(breakdown.A.graded).fill('█').join('').padEnd(breakdown.A.total, '░')}
                          </span>
                          <span className="font-bold text-white">{breakdown.A.marks}/{breakdown.A.maxMarks}</span>
                        </div>
                      </div>

                      {/* Section B */}
                      <div className="bg-zinc-950 p-2 border border-zinc-900 rounded">
                        <div className="flex justify-between items-center mb-1">
                          <span className="text-white font-bold">Section B</span>
                          <span className="text-[10px] text-zinc-500 font-bold">{breakdown.B.graded}/{breakdown.B.total} {breakdown.B.graded === breakdown.B.total ? '✅' : '⏳'}</span>
                        </div>
                        <div className="flex items-center justify-between text-[11px]">
                          <span className="font-mono text-green-400">
                            {Array(breakdown.B.graded).fill('█').join('').padEnd(breakdown.B.total, '░')}
                          </span>
                          <span className="font-bold text-white">{breakdown.B.marks}/{breakdown.B.maxMarks}</span>
                        </div>
                      </div>

                      {/* Section C */}
                      <div className="bg-zinc-950 p-2 border border-zinc-900 rounded">
                        <div className="flex justify-between items-center mb-1">
                          <span className="text-white font-bold">Section C</span>
                          <span className="text-[10px] text-zinc-500 font-bold">{breakdown.C.graded}/{breakdown.C.total} {breakdown.C.graded === breakdown.C.total ? '✅' : '⏳'}</span>
                        </div>
                        <div className="flex items-center justify-between text-[11px]">
                          <span className="font-mono text-green-400">
                            {Array(breakdown.C.graded).fill('█').join('').padEnd(breakdown.C.total, '░')}
                          </span>
                          <span className="font-bold text-white">{breakdown.C.marks}/{breakdown.C.maxMarks}</span>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              }

              // Default standard fallback visual
              return (
                <div className="space-y-1.5">
                  <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold">System feedback</div>
                  <p className="text-[10px] text-zinc-300 leading-normal font-sans">{response}</p>
                </div>
              );
            })()}
          </div>
        </div>
      )}

      {/* Top Header */}
      <div className="flex flex-col space-y-4 mb-6 pb-4 border-b border-zinc-800">
        {/* Top Row: Logo & Status Controls */}
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-zinc-900 border border-zinc-700 rounded text-green-400">
              <Mic className={`w-5 h-5 ${isListening ? 'animate-pulse text-green-400' : 'text-zinc-500'}`} />
            </div>
            <div>
              <h1 className="font-bold text-white tracking-wider uppercase flex items-center space-x-2 text-lg md:text-xl">
                <span>BLIND EVALUATOR</span>
                <span className="text-[9px] py-0.5 px-2 bg-green-500/10 border border-green-500/20 text-green-400 rounded-full lowercase tracking-normal">
                  v2.0-backend
                </span>
              </h1>
              <p className="text-[10px] text-zinc-500 uppercase tracking-widest mt-0.5">Automated Blind Evaluation & Grading System</p>
            </div>
          </div>

          {/* System Controls & Info */}
          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={toggleZoom}
              className="p-2 border border-zinc-800 bg-zinc-950 rounded hover:bg-zinc-900 text-zinc-400 cursor-pointer flex items-center space-x-1.5"
              title="Zoom Interface (Magnifier)"
              aria-label={`Zoom interface to ${Math.round(zoomLevel * 100)}%`}
            >
              <ZoomIn className="w-4 h-4 text-green-400 animate-pulse" />
              <span className="text-[10px] uppercase font-bold">{Math.round(zoomLevel * 100)}%</span>
            </button>

            <button
              onClick={() => setIsDarkMode(!isDarkMode)}
              className="p-2 border border-zinc-800 bg-zinc-950 rounded hover:bg-zinc-900 text-zinc-400 cursor-pointer flex items-center space-x-1.5"
              title="Toggle Light/Dark Theme"
              aria-label={isDarkMode ? "Switch to Light Mode" : "Switch to Dark Mode"}
            >
              {isDarkMode ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
              <span className="text-[10px] uppercase font-bold">{isDarkMode ? "Light" : "Dark"}</span>
            </button>

            <div className="flex items-center space-x-2 bg-zinc-950 border border-zinc-800 px-3 py-1.5 rounded">
              <div className={`w-2.5 h-2.5 rounded-full ${isListening ? 'bg-red-500 animate-ping' : 'bg-green-500 animate-pulse'}`}></div>
              <span className="text-zinc-400 uppercase tracking-widest text-[9px] font-bold">
                {isListening ? 'MIC ACTIVE' : 'SYSTEM ONLINE'}
              </span>
            </div>

            <div className="text-zinc-500 font-bold bg-zinc-950 border border-zinc-800 px-3 py-1.5 rounded text-[10px] font-mono">
              {currentTime}
            </div>

            <div className="relative" ref={settingsMenuRef}>
              <button
                onClick={() => setShowSettingsMenu(!showSettingsMenu)}
                className={`p-2 border rounded hover:bg-zinc-900 text-zinc-400 cursor-pointer flex items-center space-x-1.5 transition-all duration-200 focus-ring ${showSettingsMenu ? 'border-green-500 bg-green-500/10 text-green-400' : 'border-zinc-800 bg-zinc-950'
                  }`}
                title="System Accessibility & Settings"
                aria-label="System Settings"
              >
                <SettingsIcon className={`w-4 h-4 ${showSettingsMenu ? 'animate-spin' : ''}`} />
                <span className="text-[10px] uppercase font-bold">Settings</span>
              </button>

              {showSettingsMenu && (
                <div className="absolute right-0 mt-2 w-80 bg-zinc-950 border border-zinc-800 p-4 rounded-md shadow-2xl z-50 font-mono text-zinc-300 space-y-4">
                  {/* Title */}
                  <div className="text-[10px] text-zinc-500 uppercase tracking-widest font-bold flex items-center space-x-1.5 border-b border-zinc-900 pb-1.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse"></div>
                    <span>Accessibility Dashboard</span>
                  </div>

                  {/* 1. TTS Read Aloud (Screen Reader) */}
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-[10px] text-zinc-400 font-bold uppercase tracking-wider">Button Screen Reader</span>
                      <button
                        onClick={() => setIsReadAloudActive(!isReadAloudActive)}
                        className={`px-2 py-0.5 border text-[9px] font-bold rounded cursor-pointer transition-all ${isReadAloudActive
                          ? 'border-green-500 bg-green-500/10 text-green-400'
                          : 'border-zinc-800 bg-zinc-900 text-zinc-500'
                          }`}
                      >
                        {isReadAloudActive ? 'ACTIVE' : 'OFF'}
                      </button>
                    </div>
                    <p className="text-[9px] text-zinc-600 leading-normal font-sans">
                      Automatically speaks button names and active focus content on mouse hover/focus.
                    </p>

                    {/* Dashboard State Reading Button */}
                    <button
                      onClick={readDashboardSummary}
                      className="w-full py-1.5 border border-zinc-800 bg-zinc-900 hover:bg-zinc-850 text-white hover:text-green-400 text-[10px] font-bold rounded flex items-center justify-center space-x-2 transition-all cursor-pointer"
                    >
                      <Megaphone className="w-3.5 h-3.5" />
                      <span>READ DASHBOARD CONTENT</span>
                    </button>
                  </div>

                  {/* 2. Speech Volume Slider */}
                  <div className="space-y-1.5">
                    <div className="flex justify-between text-[10px] text-zinc-400 font-bold uppercase tracking-wider">
                      <span>Speech Volume</span>
                      <span className="text-zinc-500">{Math.round(speechVolume * 100)}%</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Volume2 className="w-3.5 h-3.5 text-zinc-500" />
                      <input
                        type="range"
                        min="0.0"
                        max="1.0"
                        step="0.1"
                        value={speechVolume}
                        onChange={(e) => setSpeechVolume(parseFloat(e.target.value))}
                        className="w-full h-1 bg-zinc-900 rounded-lg appearance-none cursor-pointer accent-green-500"
                        aria-label="Speech Volume Control"
                      />
                    </div>
                  </div>

                  {/* 3. Eye Protection Mode */}
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-[10px] text-zinc-400 font-bold uppercase tracking-wider">Eye Protection Mode</span>
                      <button
                        onClick={() => setIsEyeProtectionActive(!isEyeProtectionActive)}
                        className={`px-2 py-0.5 border text-[9px] font-bold rounded cursor-pointer transition-all ${isEyeProtectionActive
                          ? 'border-green-500 bg-green-500/10 text-green-400'
                          : 'border-zinc-800 bg-zinc-900 text-zinc-500'
                          }`}
                      >
                        {isEyeProtectionActive ? 'ACTIVE' : 'OFF'}
                      </button>
                    </div>
                    <p className="text-[9px] text-zinc-600 leading-normal font-sans">
                      Applies a soothing, warm amber color filter to reduce eye strain and block blue light emissions.
                    </p>
                  </div>

                  {/* 4. Magnifying Glass Mode */}
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-[10px] text-zinc-400 font-bold uppercase tracking-wider">Magnifying Glass Tool</span>
                      <button
                        onClick={() => setIsMagnifierActive(!isMagnifierActive)}
                        className={`px-2 py-0.5 border text-[9px] font-bold rounded cursor-pointer transition-all ${isMagnifierActive
                          ? 'border-green-500 bg-green-500/10 text-green-400'
                          : 'border-zinc-800 bg-zinc-900 text-zinc-500'
                          }`}
                      >
                        {isMagnifierActive ? 'ACTIVE' : 'OFF'}
                      </button>
                    </div>
                    <p className="text-[9px] text-zinc-600 leading-normal font-sans">
                      Enables a floating zoom lens that scales up elements under the pointer for easier touch and reading.
                    </p>
                  </div>

                  {/* 5. Keyboard Shortcuts Representation */}
                  <div className="border-t border-zinc-900 pt-3.5 space-y-2.5">
                    <div className="text-[10px] text-zinc-500 uppercase tracking-widest font-bold flex items-center space-x-1.5 pb-1">
                      <div className="w-1.5 h-1.5 rounded-full bg-green-500"></div>
                      <span>Keyboard Shortcuts</span>
                    </div>
                    <div className="grid grid-cols-2 gap-2 text-[9px] font-mono">
                      <div className="flex justify-between items-center bg-zinc-900/40 p-1.5 border border-zinc-900 rounded">
                        <span className="text-zinc-550">Record Mic</span>
                        <kbd className="bg-black text-green-400 px-1.5 py-0.5 rounded border border-zinc-850 text-[8px] font-bold">SPACE</kbd>
                      </div>
                      <div className="flex justify-between items-center bg-zinc-900/40 p-1.5 border border-zinc-900 rounded">
                        <span className="text-zinc-550">Check Answer</span>
                        <kbd className="bg-black text-green-400 px-1.5 py-0.5 rounded border border-zinc-850 text-[8px] font-bold">C</kbd>
                      </div>
                      <div className="flex justify-between items-center bg-zinc-900/40 p-1.5 border border-zinc-900 rounded">
                        <span className="text-zinc-550">Next Q</span>
                        <kbd className="bg-black text-green-400 px-1.5 py-0.5 rounded border border-zinc-850 text-[8px] font-bold">&rarr;</kbd>
                      </div>
                      <div className="flex justify-between items-center bg-zinc-900/40 p-1.5 border border-zinc-900 rounded">
                        <span className="text-zinc-550">Prev Q</span>
                        <kbd className="bg-black text-green-400 px-1.5 py-0.5 rounded border border-zinc-850 text-[8px] font-bold">&larr;</kbd>
                      </div>
                      <div className="flex justify-between items-center bg-zinc-900/40 p-1.5 border border-zinc-900 rounded col-span-2">
                        <span className="text-zinc-550">Assign Marks (0 to 10)</span>
                        <kbd className="bg-black text-green-400 px-1.5 py-0.5 rounded border border-zinc-850 text-[8px] font-bold">0 - 9, T</kbd>
                      </div>
                      <div className="flex justify-between items-center bg-zinc-900/40 p-1.5 border border-zinc-900 rounded col-span-2">
                        <span className="text-zinc-550">Voice Assistance Guide</span>
                        <kbd className="bg-black text-green-400 px-1.5 py-0.5 rounded border border-zinc-850 text-[8px] font-bold">H</kbd>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Bottom Row: Navigation Tabs */}
        <div className="w-full flex justify-start md:justify-center overflow-x-auto pb-1 md:pb-0">
          <div className="flex items-center space-x-1 bg-zinc-950 p-1 border border-zinc-800 rounded min-w-max">
            {(['file_browser', 'workspace', 'check_answer', 'summary', 'revaluation', 'result'] as ViewMode[]).map((v) => (
              <button
                key={v}
                onClick={() => student || v === 'file_browser' ? setCurrentView(v) : null}
                disabled={!student && v !== 'file_browser'}
                className={`px-4 py-2 rounded-sm capitalize transition-all cursor-pointer font-bold text-xs ${currentView === v
                  ? 'bg-zinc-800 text-green-400 border border-zinc-700'
                  : !student && v !== 'file_browser'
                    ? 'text-zinc-700 cursor-not-allowed'
                    : 'text-zinc-500 hover:text-zinc-300'
                  }`}
                aria-label={`Switch view to ${v.replace('_', ' ')}`}
              >
                {v.replace('_', ' ')}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Welcome Banner */}
      {showWelcome && (
        <WelcomeBanner onDismiss={handleWelcomeDismiss} />
      )}

      {/* Main Layout Grid */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-3 gap-6 min-h-0">

        {/* LEFT COLUMN: ACTIVE VIEW PANEL */}
        <div className="lg:col-span-2 flex flex-col space-y-6 min-w-0">

          {/* 1. FILE BROWSER PANEL */}
          {currentView === 'file_browser' && (
            <TerminalPanel
              title="File Browser"
              headerRight={
                <span className={`flex items-center space-x-1.5 ${lastCommand?.intent === 'scan_files' ? 'text-green-400 font-extrabold animate-pulse' : ''}`}>
                  {lastCommand?.intent === 'scan_files' && <span className="w-2 h-2 rounded-full bg-green-400 animate-ping"></span>}
                  <span>{availableFiles.length} Discovered Sheets</span>
                </span>
              }
              className={`flex-1 transition-all duration-500 ${lastCommand?.intent === 'scan_files' ? 'border-green-500/80 shadow-[0_0_30px_rgba(34,197,94,0.2)]' : ''
                }`}
            >
              <div className="space-y-4 h-full flex flex-col">
                <div className="flex justify-between items-center border-b border-zinc-800 pb-3">
                  <p className="text-zinc-400 text-xs">Say <span className="text-yellow-400 font-bold">"open file [number]"</span> to start evaluating a student answer sheet.</p>
                  <button
                    onClick={async () => {
                      const freshFiles = await loadFilesList();
                      setLastCommand({
                        intent: 'scan_files',
                        transcript: 'scan files',
                        response: `Directory scan completed. Found ${freshFiles.length} student sheets.`,
                        timestamp: Date.now()
                      });
                    }}
                    className={`flex items-center space-x-1.5 border px-3 py-1 text-xs text-white rounded cursor-pointer transition-all duration-300 ${lastCommand?.intent === 'scan_files'
                      ? 'border-green-400 bg-green-950/60 text-green-300 shadow-[0_0_12px_rgba(34,197,94,0.4)]'
                      : 'border-zinc-700 bg-zinc-900 hover:bg-zinc-800 active:bg-zinc-750'
                      }`}
                    aria-label="Scan directory for student answer sheets"
                  >
                    <RefreshCw className={`w-3.5 h-3.5 text-green-400 ${lastCommand?.intent === 'scan_files' ? 'animate-spin' : ''}`} />
                    <span>{lastCommand?.intent === 'scan_files' ? 'Scanning Directory...' : 'Scan Directory'}</span>
                  </button>
                </div>

                <div className="flex-1 overflow-auto grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4 pr-1 py-2">
                  {availableFiles.map((file, idx) => {
                    const isActive = activeFile?.id === file.id;
                    const isScanning = lastCommand?.intent === 'scan_files';
                    return (
                      <div
                        key={file.id}
                        onClick={() => openFile(file.id)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter' || e.key === ' ') {
                            e.preventDefault();
                            openFile(file.id);
                          }
                        }}
                        style={{ animationDelay: `${idx * 100}ms` }}
                        role="button"
                        tabIndex={0}
                        aria-label={`Open answer sheet index ${file.id}, file name ${file.name}`}
                        className={`group flex flex-col border transition-all duration-500 cursor-pointer rounded-lg overflow-hidden select-none hover:-translate-y-1 hover:shadow-lg ${isActive
                          ? 'border-green-500 shadow-md shadow-green-500/10 scale-102 ring-1 ring-green-500 bg-zinc-950/40'
                          : isScanning
                            ? 'border-green-500/80 bg-green-950/30 shadow-[0_0_20px_rgba(34,197,94,0.35)] animate-pulse scale-102 ring-1 ring-green-500/50'
                            : 'border-zinc-850 hover:border-zinc-700 bg-zinc-950/20 hover:bg-zinc-950/40'
                          }`}
                      >
                        {/* Thumbnail View */}
                        <div className="p-3 bg-zinc-900/50 flex-shrink-0 flex items-center justify-center border-b border-zinc-850 relative">
                          <FileThumbnail name={file.name} isActive={isActive || isScanning} />
                          {isActive && (
                            <span className="absolute top-2 right-2 text-[8px] bg-green-500/20 text-green-400 border border-green-500/30 px-1.5 py-0.5 rounded uppercase font-bold tracking-wider">
                              Evaluating
                            </span>
                          )}
                          {isScanning && !isActive && (
                            <span className="absolute top-2 right-2 text-[8px] bg-green-500/30 text-green-300 border border-green-400 px-1.5 py-0.5 rounded uppercase font-black tracking-wider animate-bounce shadow-[0_0_10px_rgba(34,197,94,0.6)] flex items-center space-x-1">
                              <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-ping"></span>
                              <span>SCANNED</span>
                            </span>
                          )}
                        </div>

                        {/* File Details */}
                        <div className="p-3 flex-1 flex flex-col justify-between min-h-0 bg-zinc-950/40">
                          <div>
                            <span className="text-zinc-500 text-[9px] font-bold uppercase tracking-wider">Index {file.id}</span>
                            <h4 className="text-white font-bold text-xs truncate mt-1 group-hover:text-green-400 transition-colors" title={file.name}>
                              {file.name}
                            </h4>
                          </div>
                          <p className="text-[9px] text-zinc-500 truncate font-mono mt-1">{file.path}</p>
                        </div>
                      </div>
                    );
                  })}
                  {availableFiles.length === 0 && (
                    <div className="col-span-full text-center text-zinc-600 py-12">
                      No files discovered. Say "scan files" or click Scan Directory.
                    </div>
                  )}
                </div>
              </div>
            </TerminalPanel>
          )}

          {/* 2. WORKSPACE PANEL */}
          {currentView === 'workspace' && (
            <div className="flex-grow flex flex-col space-y-6">

              {/* Student Details Panel */}
              <TerminalPanel title="Student Profile" className="flex-shrink-0">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-xs">
                  <div>
                    <span className="text-zinc-500 uppercase tracking-widest text-[9px] font-bold block">Student Name</span>
                    <span className="text-white font-bold text-sm">{student?.student_name || 'Not Loaded'}</span>
                  </div>
                  <div>
                    <span className="text-zinc-500 uppercase tracking-widest text-[9px] font-bold block">Register Number</span>
                    <span className="text-white font-bold text-sm font-mono">{student?.register_number || 'REG--'}</span>
                  </div>
                  <div>
                    <span className="text-zinc-500 uppercase tracking-widest text-[9px] font-bold block">Subject Code</span>
                    <span className="text-white font-bold text-sm">{student?.subject || 'DATA STRUCTURES'}</span>
                  </div>
                  <div>
                    <span className="text-zinc-500 uppercase tracking-widest text-[9px] font-bold block">Active Question</span>
                    <span className="text-green-400 font-bold text-sm font-mono">
                      {activeQuestionData ? `${activeQuestionData.question_no} (Sec ${activeQuestionData.section})` : '--'}
                    </span>
                  </div>
                </div>
              </TerminalPanel>

              {/* Active Question Content */}
              <TerminalPanel
                title={activeQuestionData ? `Grading Board: Question ${activeQuestionData.question_no}` : 'Grading Board'}
                className="flex-1"
                headerRight={
                  activeQuestionData && (
                    <span className="text-white font-bold">
                      Marks Assigned: {questionMarks[activeQuestionData.question_no] !== undefined ? `${questionMarks[activeQuestionData.question_no]} / 10` : 'PENDING'}
                    </span>
                  )
                }
              >
                {activeQuestionData ? (
                  <div key={currentQuestionIndex} className={`animate-slide-in-${slideDirection} space-y-4 h-full flex flex-col ${fontClass}`}>
                    <div className="bg-zinc-950 p-4 border border-zinc-900 rounded">
                      <div className="text-[10px] text-zinc-500 uppercase tracking-widest font-bold mb-1.5 flex items-center space-x-1.5">
                        <div className="w-1.5 h-1.5 rounded-full bg-zinc-500"></div>
                        <span>Question Prompt</span>
                      </div>
                      <p className="text-white font-semibold leading-relaxed">{activeQuestionData.question}</p>
                    </div>

                    <div className={`flex-1 overflow-auto bg-zinc-950 p-4 border rounded transition-all duration-300 ${isReadAnswerActive
                      ? 'border-blue-500/85 animate-blue-glow shadow-[0_0_15px_rgba(59,130,246,0.15)]'
                      : 'border-zinc-900'
                      }`}>
                      <div className="text-[10px] text-zinc-500 uppercase tracking-widest font-bold mb-1.5 flex items-center space-x-1.5">
                        <div className="w-1.5 h-1.5 rounded-full bg-zinc-500"></div>
                        <span>Student's Written Answer</span>
                      </div>
                      <p className="text-zinc-300 leading-relaxed italic whitespace-pre-wrap">{activeQuestionData.answer ? `"${activeQuestionData.answer}"` : 'No answer provided (unattended).'}</p>
                    </div>

                    {/* Quick navigation and marks assignment shortcuts */}
                    <div className="flex justify-between items-center pt-2 border-t border-zinc-900 text-xs">
                      <div className="flex space-x-2">
                        <button
                          onClick={prevQuestion}
                          className="flex items-center space-x-1 border border-zinc-800 bg-zinc-950 hover:bg-zinc-900 text-zinc-400 px-3 py-1.5 cursor-pointer rounded"
                          aria-label="Go to previous question"
                        >
                          <ArrowLeft className="w-3.5 h-3.5" />
                          <span>Previous</span>
                        </button>
                        <button
                          onClick={nextQuestion}
                          className="flex items-center space-x-1 border border-zinc-800 bg-zinc-950 hover:bg-zinc-900 text-zinc-400 px-3 py-1.5 cursor-pointer rounded"
                          aria-label="Go to next question"
                        >
                          <span>Next</span>
                          <ArrowRight className="w-3.5 h-3.5" />
                        </button>
                      </div>

                      <div className="flex items-center space-x-1.5">
                        <span className="text-zinc-500">Quick Evaluate:</span>
                        {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((m) => (
                          <button
                            key={m}
                            onClick={() => assignMarks(m)}
                            className="w-7 h-7 flex items-center justify-center border border-zinc-800 bg-zinc-950 hover:bg-zinc-900 text-zinc-400 font-bold hover:text-green-400 hover:border-green-500 rounded text-xs transition-colors cursor-pointer"
                            aria-label={`Assign ${m} marks to current question`}
                          >
                            {m}
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center h-full text-zinc-500 py-12">
                    <FileText className="w-10 h-10 mb-2 text-zinc-700" />
                    <p>No student paper currently active.</p>
                  </div>
                )}
              </TerminalPanel>
            </div>
          )}

          {/* 3. CHECK ANSWER PANEL */}
          {currentView === 'check_answer' && (
            <TerminalPanel title="Automated Answer Evaluation & Similarity" className="flex-1">
              {loading ? (
                <div className="flex flex-col items-center justify-center h-full text-zinc-400 py-16 space-y-6">
                  <div className="relative w-20 h-20 flex items-center justify-center">
                    {/* Pulsing glow ring */}
                    <div className="absolute inset-0 rounded-full border-4 border-green-500/10 animate-ping duration-1000"></div>
                    {/* Track ring */}
                    <div className="absolute inset-0 rounded-full border-4 border-zinc-900"></div>
                    {/* Active spinner ring */}
                    <div className="absolute inset-0 rounded-full border-4 border-t-green-500 border-r-green-500/30 animate-spin duration-700"></div>
                    {/* Core icon */}
                    <Sparkles className="w-8 h-8 text-green-400 animate-pulse" />
                  </div>
                  <div className="text-center font-mono space-y-3">
                    <p className="text-white text-base font-extrabold tracking-wider animate-pulse flex items-center justify-center gap-2">
                      <span>🤖</span> Comparing Answers...
                    </p>
                    <div className="bg-zinc-950/60 border border-zinc-900 rounded-xl px-4 py-2 text-[10px] text-zinc-500 uppercase tracking-widest max-w-sm mx-auto">
                      <p className="animate-pulse">Evaluating semantic similarity</p>
                      <p className="text-zinc-700 text-[8px] mt-0.5">Please wait, checking Answer Key matching criteria</p>
                    </div>
                  </div>
                </div>
              ) : comparison ? (
                <div className="space-y-5 h-full flex flex-col">
                  <div className="flex justify-between items-center border-b border-zinc-800 pb-3">
                    <div>
                      <h3 className="text-white font-bold text-sm uppercase">Semantic Evaluation Summary</h3>
                      <p className="text-[10px] text-zinc-500 mt-0.5">Question {comparison.question_no} | Max Marks: {comparison.max_marks}</p>
                    </div>

                    <div className="flex items-center space-x-3 bg-zinc-950 border border-zinc-850 px-4 py-2 rounded">
                      <div className="relative w-8 h-8 flex items-center justify-center">
                        <div className="absolute inset-0 rounded-full border-2 border-zinc-900"></div>
                        <div className={`absolute inset-0 rounded-full border-2 border-t-transparent ${comparison.similarity >= 80 ? 'border-green-500' : comparison.similarity >= 50 ? 'border-yellow-500' : 'border-red-500'
                          }`}></div>
                        <span className="text-[10px] font-bold text-white">{Math.round(comparison.similarity)}%</span>
                      </div>
                      <div>
                        <span className="text-zinc-500 text-[8px] uppercase font-bold block">Fuzzy Match Score</span>
                        <span className="text-white font-bold text-xs uppercase">{comparison.similarity >= 80 ? 'EXCELLENT' : comparison.similarity >= 50 ? 'AVERAGE' : 'POOR'}</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-4 overflow-auto pr-1">
                    <div className="bg-zinc-950 p-4 border border-zinc-900 rounded flex flex-col">
                      <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold mb-2 flex items-center space-x-1.5">
                        <Compass className="w-3.5 h-3.5 text-zinc-400" />
                        <span>Expected Answer Key</span>
                      </div>
                      <div className="text-xs text-white leading-relaxed flex-1 overflow-auto max-h-40">
                        {comparison.expected_answer}
                      </div>
                    </div>

                    <div className="bg-zinc-950 p-4 border border-zinc-900 rounded flex flex-col">
                      <div className="text-[9px] text-zinc-500 uppercase tracking-widest font-bold mb-2 flex items-center space-x-1.5">
                        <User className="w-3.5 h-3.5 text-zinc-400" />
                        <span>Student's Transcription</span>
                      </div>
                      <div className="text-xs text-zinc-300 leading-relaxed flex-1 overflow-auto italic max-h-40">
                        {comparison.student_answer ? `"${comparison.student_answer}"` : 'No answer provided (unattended).'}
                      </div>
                    </div>
                  </div>

                  <div className="bg-zinc-950/60 p-4 border border-zinc-900 rounded space-y-3">
                    <div className="flex items-start space-x-3">
                      <div className="p-1 bg-yellow-500/10 border border-yellow-500/20 text-yellow-400 rounded mt-0.5">
                        <Sparkles className="w-4 h-4" />
                      </div>
                      <div className="flex-1">
                        <h4 className="text-white font-bold text-xs uppercase tracking-wide">Suggested Marks: <span className="text-green-400">{comparison.suggested_marks} / {comparison.max_marks}</span></h4>
                        <p className="text-zinc-400 text-xs mt-1 leading-relaxed">{comparison.suggestion}</p>
                      </div>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-zinc-900 text-[10px]">
                      <div>
                        <span className="text-green-500 font-bold block mb-1">Matched Keywords:</span>
                        <div className="flex flex-wrap gap-1">
                          {comparison.matched_keywords && comparison.matched_keywords.length > 0 ? (
                            comparison.matched_keywords.map((kw, i) => (
                              <span key={i} className="px-1.5 py-0.5 bg-green-500/10 border border-green-500/20 text-green-400 rounded-sm">
                                {kw}
                              </span>
                            ))
                          ) : (
                            <span className="text-zinc-600">None detected.</span>
                          )}
                        </div>
                      </div>
                      <div>
                        <span className="text-red-500 font-bold block mb-1">Missing Keywords:</span>
                        <div className="flex flex-wrap gap-1">
                          {comparison.missing_keywords && comparison.missing_keywords.length > 0 ? (
                            comparison.missing_keywords.map((kw, i) => (
                              <span key={i} className="px-1.5 py-0.5 bg-red-500/10 border border-red-500/20 text-red-400 rounded-sm">
                                {kw}
                              </span>
                            ))
                          ) : (
                            <span className="text-zinc-600">None detected.</span>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="flex justify-end pt-1">
                    <span
                      className="border border-green-500 bg-green-500/10 text-green-400 font-bold uppercase text-xs py-2 px-5 rounded select-none"
                    >
                      [ Suggested Marks: {comparison.suggested_marks} ]
                    </span>
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center h-full text-zinc-500 py-12">
                  <FileCheck className="w-10 h-10 mb-2 text-zinc-700" />
                  <p>Check Answer data not loaded. Use voice command "check answer" or press C.</p>
                </div>
              )}
            </TerminalPanel>
          )}

          {/* 4. SUMMARY PANEL */}
          {currentView === 'summary' && (
            <TerminalPanel title="Marks Breakdown & Section Totals" className="flex-1">
              <div className="space-y-6 h-full flex flex-col">
                <div className="border-b border-zinc-800 pb-3 text-xs text-zinc-400">
                  Detailed matrix of marks assigned to each question, including computed Best of N totals per section.
                </div>

                <div className="flex-1 overflow-auto pr-1">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="border-b border-zinc-800 text-zinc-500 uppercase tracking-widest font-bold bg-zinc-950/80">
                        <th className="py-2.5 px-3">Question No</th>
                        <th className="py-2.5 px-3">Section</th>
                        <th className="py-2.5 px-3">Max Marks</th>
                        <th className="py-2.5 px-3 text-right">Awarded Marks</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-900">
                      {questions.map((q) => {
                        const marks = questionMarks[q.question_no];
                        const maxMarks = q.section === 'A' ? 3 : q.section === 'B' ? 5 : 10;
                        return (
                          <tr key={q.question_no} className="hover:bg-zinc-950/20 transition-colors">
                            <td className="py-2.5 px-3 text-white font-bold">{q.question_no}</td>
                            <td className="py-2.5 px-3 text-zinc-400">Section {q.section}</td>
                            <td className="py-2.5 px-3 text-zinc-500">{maxMarks} Marks</td>
                            <td className="py-2.5 px-3 text-right text-green-400 font-bold">
                              {marks !== undefined ? `${marks} / ${maxMarks}` : '--'}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 border-t border-zinc-900 pt-4">
                  <div className="bg-zinc-950 p-4 border border-zinc-900 rounded">
                    <span className="text-[10px] text-zinc-500 font-bold block uppercase tracking-widest">Section A (Best 5 of 7)</span>
                    <div className="flex justify-between items-baseline mt-1.5">
                      <span className="text-white font-bold text-lg">
                        {Object.keys(questionMarks).filter(k => k.startsWith('A')).reduce((sum, key) => sum + (questionMarks[key] || 0), 0)} Marks
                      </span>
                      <span className="text-[10px] text-zinc-500">Max 15</span>
                    </div>
                  </div>
                  <div className="bg-zinc-950 p-4 border border-zinc-900 rounded">
                    <span className="text-[10px] text-zinc-500 font-bold block uppercase tracking-widest">Section B (Best 5 of 7)</span>
                    <div className="flex justify-between items-baseline mt-1.5">
                      <span className="text-white font-bold text-lg">
                        {Object.keys(questionMarks).filter(k => k.startsWith('B')).reduce((sum, key) => sum + (questionMarks[key] || 0), 0)} Marks
                      </span>
                      <span className="text-[10px] text-zinc-500">Max 25</span>
                    </div>
                  </div>
                  <div className="bg-zinc-950 p-4 border border-zinc-900 rounded">
                    <span className="text-[10px] text-zinc-500 font-bold block uppercase tracking-widest">Section C (Best 2 of 3)</span>
                    <div className="flex justify-between items-baseline mt-1.5">
                      <span className="text-white font-bold text-lg">
                        {Object.keys(questionMarks).filter(k => k.startsWith('C')).reduce((sum, key) => sum + (questionMarks[key] || 0), 0)} Marks
                      </span>
                      <span className="text-[10px] text-zinc-500">Max 20</span>
                    </div>
                  </div>
                </div>

                <div className="flex justify-end pt-2">
                  <button
                    onClick={finishGrading}
                    className="border border-green-500 bg-green-500/10 hover:bg-green-500/20 text-green-400 font-bold uppercase text-xs py-2 px-5 cursor-pointer rounded transition-all"
                  >
                    [ Finalize & Submit Evaluation ]
                  </button>
                </div>
              </div>
            </TerminalPanel>
          )}

          {/* 5. REVALUATION PANEL */}
          {currentView === 'revaluation' && (
            <div className="flex-grow flex flex-col space-y-6">

              <TerminalPanel title="Auditor Revaluation Panel" className="flex-shrink-0">
                <form onSubmit={handleRevalSubmit} className="space-y-4 text-xs">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label className="text-zinc-500 uppercase tracking-widest text-[9px] font-bold block mb-1.5">Select Question</label>
                      <select
                        value={revalQNo}
                        onChange={(e) => {
                          setRevalQNo(e.target.value);
                          setRevalMarks(questionMarks[e.target.value] || 0);
                        }}
                        className="w-full bg-zinc-950 border border-zinc-850 p-2 text-white outline-none rounded focus:border-zinc-700 font-mono text-xs"
                      >
                        <option value="">-- Choose Question --</option>
                        {questions.map(q => (
                          <option key={q.question_no} value={q.question_no}>{q.question_no}</option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label className="text-zinc-500 uppercase tracking-widest text-[9px] font-bold block mb-1.5">Adjust Marks (0-10)</label>
                      <input
                        type="number"
                        min="0"
                        max="10"
                        value={revalMarks}
                        onChange={(e) => setRevalMarks(Math.max(0, Math.min(10, parseInt(e.target.value) || 0)))}
                        className="w-full bg-zinc-950 border border-zinc-850 p-2 text-white outline-none rounded focus:border-zinc-700 font-mono text-xs"
                      />
                    </div>

                    <div>
                      <label className="text-zinc-500 uppercase tracking-widest text-[9px] font-bold block mb-1.5">Reason for Audit Change</label>
                      <input
                        type="text"
                        value={revalReason}
                        onChange={(e) => setRevalReason(e.target.value)}
                        placeholder="e.g. key match verification"
                        className="w-full bg-zinc-950 border border-zinc-850 p-2 text-white outline-none rounded focus:border-zinc-700 font-mono text-xs"
                      />
                    </div>
                  </div>

                  <div className="flex justify-end pt-1">
                    <button
                      type="submit"
                      disabled={!revalQNo || !revalReason.trim()}
                      className={`border px-5 py-2 uppercase font-bold text-xs rounded transition-all cursor-pointer ${revalQNo && revalReason.trim()
                        ? 'border-yellow-500 bg-yellow-500/10 hover:bg-yellow-500/20 text-yellow-400'
                        : 'border-zinc-800 text-zinc-600 cursor-not-allowed'
                        }`}
                    >
                      [ Submit Marks Adjustment ]
                    </button>
                  </div>
                </form>
              </TerminalPanel>

              <TerminalPanel title="Revaluation Change History (Audits)" className="flex-1 animate-panel-entry">
                <div className="space-y-4 h-full flex flex-col">
                  <div className="flex-1 overflow-auto pr-1">
                    {auditHistory.length === 0 ? (
                      <div className="text-center text-zinc-600 py-12 font-mono text-xs">
                        No auditor adjustments recorded.
                      </div>
                    ) : (
                      <div className="relative pl-6 border-l border-zinc-800 space-y-6 py-2 ml-3">
                        {auditHistory.map((audit) => (
                          <div key={audit.id} className="relative group animate-panel-entry">
                            {/* Timeline node dot */}
                            <div className="absolute -left-[30px] top-1.5 w-3.5 h-3.5 rounded-full bg-zinc-950 border-2 border-yellow-500 flex items-center justify-center shadow-[0_0_8px_rgba(234,179,8,0.3)]">
                              <div className="w-1.5 h-1.5 bg-yellow-500 rounded-full animate-pulse"></div>
                            </div>

                            <div className="bg-zinc-950 p-3.5 border border-zinc-900 rounded-md hover:border-yellow-500/50 transition-all duration-300">
                              <div className="flex justify-between items-center text-[10px] mb-1.5">
                                <span className="text-white font-extrabold uppercase bg-yellow-500/10 border border-yellow-500/20 px-1.5 py-0.5 rounded">
                                  Question {audit.question_no}
                                </span>
                                <span className="text-zinc-500 font-mono font-bold">{audit.timestamp}</span>
                              </div>

                              <p className="text-zinc-300 text-xs leading-relaxed italic mb-2">
                                "{audit.reason}"
                              </p>

                              <div className="flex items-center space-x-3 text-[10px] font-mono border-t border-zinc-900 pt-2">
                                <span className="text-zinc-500 uppercase font-bold">Marks Adjusted:</span>
                                <span className="text-red-400 font-bold line-through">{audit.old_marks}m</span>
                                <span className="text-zinc-500 font-bold">&rarr;</span>
                                <span className="text-green-400 font-bold">{audit.new_marks}m</span>
                                <span className="text-zinc-700 font-bold">|</span>
                                <span className="text-zinc-500">Similarity: {audit.similarity}%</span>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              </TerminalPanel>
            </div>
          )}

          {/* 6. RESULT CARD PANEL */}
          {currentView === 'result' && (
            <TerminalPanel title="Evaluation Scorecard & Grade Card" className="flex-1">
              {finalResult ? (
                <div className="space-y-6 h-full flex flex-col justify-center items-center p-6">

                  <div
                    className="w-full max-w-xl border-2 border-dashed p-8 rounded-lg bg-zinc-950/60 flex flex-col items-center space-y-6 shadow-xl shadow-black/50 relative overflow-hidden"
                    style={{ borderColor: `${getGradeColor(finalResult.grade)}40` }}
                  >
                    <div
                      className="absolute top-0 inset-x-0 h-0.5"
                      style={{ backgroundImage: `linear-gradient(to right, transparent, ${getGradeColor(finalResult.grade)}, transparent)` }}
                    ></div>

                    <div className="flex flex-col items-center space-y-1">
                      <Award className="w-12 h-12" style={{ color: getGradeColor(finalResult.grade) }} />
                      <h2 className="text-lg font-bold text-white uppercase tracking-widest mt-2">Evaluation Certificate</h2>
                      <p className="text-[10px] text-zinc-500 font-bold uppercase tracking-widest">Blind Evaluator Grading Engine</p>
                    </div>

                    <div className="w-full border-t border-zinc-900 pt-4 grid grid-cols-2 gap-4 text-xs">
                      <div>
                        <span className="text-zinc-500 block uppercase tracking-wider text-[8px] font-bold">Student Name</span>
                        <span className="text-white font-bold text-sm">{student?.student_name}</span>
                      </div>
                      <div>
                        <span className="text-zinc-500 block uppercase tracking-wider text-[8px] font-bold">Register Number</span>
                        <span className="text-white font-bold text-sm font-mono">{student?.register_number}</span>
                      </div>
                    </div>

                    <div className="w-full border-t border-zinc-900 pt-4 flex justify-between items-center">
                      <div>
                        <span className="text-zinc-500 block uppercase tracking-wider text-[8px] font-bold">Overall Score</span>
                        <div className="text-2xl font-black text-white mt-1">
                          {finalResult.total_marks} <span className="text-zinc-500 text-sm">/ {finalResult.max_marks}</span>
                        </div>
                        <span className="text-[10px] font-bold mt-1 block" style={{ color: getGradeColor(finalResult.grade) }}>{(finalResult.percentage).toFixed(1)}% Marks Scored</span>
                      </div>

                      <div
                        className="flex flex-col items-center px-6 py-3 rounded border"
                        style={{
                          backgroundColor: `${getGradeColor(finalResult.grade)}15`,
                          borderColor: `${getGradeColor(finalResult.grade)}40`,
                        }}
                      >
                        <span className="text-zinc-500 uppercase tracking-widest text-[8px] font-bold">Final Grade</span>
                        <span
                          className="text-4xl font-extrabold mt-1"
                          style={{ color: getGradeColor(finalResult.grade) }}
                        >
                          {finalResult.grade}
                        </span>
                      </div>
                    </div>

                    <div className="w-full border-t border-zinc-900 pt-4 text-[10px] text-zinc-400 text-center leading-relaxed">
                      <span className="text-zinc-500 uppercase tracking-widest text-[8px] font-bold block mb-1">Remarks</span>
                      "{finalResult.grade_description}"
                    </div>
                  </div>

                  <div className="flex flex-wrap gap-3 text-xs justify-center">
                    <button
                      onClick={() => setCurrentView('summary')}
                      className="border border-zinc-700 bg-zinc-950 hover:bg-zinc-900 text-white font-bold py-2 px-4 cursor-pointer rounded transition-all uppercase"
                    >
                      [ Review Breakdowns ]
                    </button>
                    <button
                      onClick={() => setCurrentView('revaluation')}
                      className="border border-yellow-500 bg-yellow-500/10 hover:bg-yellow-500/20 text-yellow-400 font-bold py-2 px-4 cursor-pointer rounded transition-all uppercase"
                    >
                      [ Request Revaluation ]
                    </button>
                    {student && (
                      <>
                        <button
                          onClick={() => api.exportExcel(student.register_number)}
                          className="border border-green-600 bg-green-950/20 hover:bg-green-900/40 text-green-400 font-bold py-2 px-4 cursor-pointer rounded transition-all uppercase"
                        >
                          [ Export Excel ]
                        </button>
                        <button
                          onClick={() => api.exportPDF(student.register_number)}
                          className="border border-red-600 bg-red-950/20 hover:bg-red-900/40 text-red-400 font-bold py-2 px-4 cursor-pointer rounded transition-all uppercase"
                        >
                          [ Export PDF ]
                        </button>
                        <button
                          onClick={() => api.exportPrint(student.register_number)}
                          className="border border-blue-600 bg-blue-950/20 hover:bg-blue-900/40 text-blue-400 font-bold py-2 px-4 cursor-pointer rounded transition-all uppercase"
                        >
                          [ Print Result ]
                        </button>
                      </>
                    )}
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center h-full text-zinc-500 py-12">
                  <Award className="w-10 h-10 mb-2 text-zinc-700" />
                  <p>Grade Card is currently locked. Complete evaluation to view.</p>
                </div>
              )}
            </TerminalPanel>
          )}

        </div>

        {/* RIGHT COLUMN: QUESTION GRID & VOICE LOG */}
        <div className="flex flex-col space-y-6 min-h-0">

          {/* Question Grid panel */}
          <TerminalPanel
            title="Question Matrix"
            className="flex-1"
            headerRight={
              questions.length > 0 && (
                <div className="flex items-center space-x-2">
                  <span className="text-[9px] text-zinc-550 font-bold uppercase hidden sm:inline">Progress:</span>
                  <div className="w-16 h-1.5 bg-zinc-950 border border-zinc-900 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-green-500 rounded-full transition-all duration-500 ease-out"
                      style={{ width: `${progressPercent}%` }}
                    ></div>
                  </div>
                  <span className="text-green-400 font-bold font-mono text-[9px]">{progressPercent}%</span>
                </div>
              )
            }
          >
            <div className="flex flex-col h-full space-y-4">
              <div className="grid grid-cols-4 gap-2 flex-1 overflow-auto pr-1 select-none">
                {questions.map((q, idx) => {
                  const isActive = (idx + 1) === currentQuestionIndex;
                  const hasMark = questionMarks[q.question_no] !== undefined;
                  const isPulse = lastUpdatedQ === q.question_no;
                  const isAttended = attendedQuestions?.attended.includes(q.question_no) || hasMark;
                  const isUnattended = attendedQuestions?.unattended.includes(q.question_no);
                  const isWhereAmIActive = lastCommand && (lastCommand.intent === 'where_am_i' || lastCommand.intent === 'current_question');
                  const isRevalTarget = currentView === 'revaluation' && revalQNo === q.question_no;
                  const isAttendedQuestionsActive = lastCommand && lastCommand.intent === 'attended_questions';

                  let gridStyle: React.CSSProperties = {};
                  let gridClass = 'flex flex-col items-center justify-center py-3.5 border font-mono rounded cursor-pointer transition-all duration-300';

                  // Base colors depending on section
                  let secBgVar = '--section-a-bg';
                  let secTextVar = '--section-a-text';
                  if (q.section === 'B') {
                    secBgVar = '--section-b-bg';
                    secTextVar = '--section-b-text';
                  } else if (q.section === 'C') {
                    secBgVar = '--section-c-bg';
                    secTextVar = '--section-c-text';
                  }

                  if (isActive) {
                    gridClass += ` border-[var(--primary-accent)] font-bold scale-102 z-10 ${isWhereAmIActive ? 'animate-target-pulse' : ''
                      }`;
                    gridStyle = {
                      backgroundColor: `var(${secBgVar})`,
                      color: `var(${secTextVar})`,
                      boxShadow: isWhereAmIActive ? undefined : `0 0 12px var(--primary-accent)`,
                    };
                  } else if (isRevalTarget) {
                    gridClass += ' border-yellow-500 animate-reval-pulse font-bold scale-102 z-10';
                    gridStyle = {
                      backgroundColor: `var(${secBgVar})`,
                      color: `var(${secTextVar})`,
                    };
                  } else if (isAttended) {
                    gridClass += ` border-[var(--success-color)] animate-breathe-attended ${isAttendedQuestionsActive ? 'shadow-[0_0_15px_rgba(34,197,94,0.5)] border-green-400 scale-102 z-10' : ''
                      }`;
                    gridStyle = {
                      backgroundColor: `var(${secBgVar})`,
                      color: `var(${secTextVar})`,
                    };
                  } else if (isUnattended) {
                    gridClass += ` border-[var(--danger-color)] animate-breathe-unattended ${isAttendedQuestionsActive ? 'shadow-[0_0_15px_rgba(239,68,68,0.5)] border-red-400 scale-102 z-10' : ''
                      }`;
                    gridStyle = {
                      backgroundColor: `var(${secBgVar})`,
                      color: `var(${secTextVar})`,
                    };
                  } else {
                    gridClass += ' border-[var(--border-color)] hover:border-[var(--primary-accent)]';
                    gridStyle = {
                      backgroundColor: `var(${secBgVar})`,
                      color: `var(${secTextVar})`,
                      opacity: 0.85,
                    };
                  }

                  return (
                    <button
                      key={q.question_no}
                      onClick={() => goToQuestion(idx + 1)}
                      style={gridStyle}
                      aria-label={`Question ${q.question_no}, Section ${q.section}. ${hasMark
                        ? `Evaluated with ${questionMarks[q.question_no]} marks`
                        : isUnattended
                          ? "Unattended question"
                          : isAttended
                            ? "Attended question, pending evaluation"
                            : "Pending evaluation"
                        }`}
                      className={`${gridClass} ${isPulse ? 'animate-update-flash' : ''}`}
                    >
                      <span className="text-[10px] font-bold tracking-wider flex flex-col items-center">
                        <span>{q.question_no}</span>
                        {isActive && isWhereAmIActive && <span className="text-[7px] text-green-400 font-normal uppercase mt-0.5">(You)</span>}
                      </span>
                      <span className="text-[8px] mt-1 uppercase font-bold">
                        {hasMark
                          ? `${questionMarks[q.question_no]}m`
                          : isUnattended
                            ? 'unattended'
                            : isAttended
                              ? 'attended'
                              : 'pending'}
                      </span>
                    </button>
                  );
                })}
                {questions.length === 0 && (
                  <div className="col-span-4 text-center text-zinc-600 text-xs py-10">No questions loaded.</div>
                )}
              </div>
            </div>
          </TerminalPanel>

          {/* Voice Log Terminal */}
          <TerminalPanel
            title="Voice Log Feed"
            className="h-80 flex flex-col voice-log-panel"
            headerRight={
              isListening ? (
                <span className="text-red-500 animate-pulse font-bold">RECORDING...</span>
              ) : isThinking ? (
                <span className="text-yellow-500 animate-pulse font-bold">PROCESSING...</span>
              ) : (
                <span className="text-zinc-500">IDLE</span>
              )
            }
          >
            <div className="flex flex-col h-full justify-between min-h-0">
              <div className="flex-1 overflow-auto space-y-3.5 mb-3 pr-1 text-xs select-text">
                <div className="text-zinc-400 text-[10px] uppercase font-bold tracking-widest border-b border-zinc-800 pb-1 flex items-center justify-between">
                  <span>Session Feed Logs</span>
                  <span>Auto-scroll</span>
                </div>

                {voiceLog.map((log) => (
                  <div
                    key={log.id}
                    className={`flex items-start space-x-2.5 leading-relaxed p-1.5 rounded ${log.sender === 'teacher' ? 'bg-blue-500/5' : 'bg-green-500/5'
                      }`}
                  >
                    <span className="text-[10px] text-zinc-400 font-mono mt-0.5">{log.timestamp}</span>
                    <span className="font-bold flex-shrink-0" style={{ color: log.sender === 'teacher' ? 'var(--log-teacher-color)' : 'var(--log-system-color)' }}>
                      {log.sender === 'teacher' ? '👤 Teacher:' : '🤖 System:'}
                    </span>
                    <span className="font-sans" style={{ color: log.sender === 'teacher' ? 'var(--log-teacher-color)' : 'var(--log-system-color)' }}>
                      {log.text}
                    </span>
                  </div>
                ))}

                {isListening && (
                  <div
                    className="flex items-center space-x-2 italic p-2 border rounded"
                    style={{
                      color: 'var(--danger-color)',
                      borderColor: 'var(--danger-color-40)',
                      backgroundColor: 'var(--danger-color-20)'
                    }}
                  >
                    <span className="w-2 h-2 rounded-full bg-red-500 animate-ping"></span>
                    <span>Teacher is speaking... press Spacebar again to submit</span>
                  </div>
                )}

                {isThinking && (
                  <div
                    className="flex items-center space-x-2 italic p-2 border rounded"
                    style={{
                      color: 'var(--warning-color)',
                      borderColor: 'var(--warning-color-20)',
                      backgroundColor: 'var(--warning-color-20)'
                    }}
                  >
                    <span className="w-2 h-2 rounded-full bg-yellow-500 animate-pulse"></span>
                    <span>Whisper ASR is processing audio command...</span>
                  </div>
                )}

                {voiceLog.length === 0 && !isListening && !isThinking && (
                  <div className="text-zinc-400 text-center py-10">
                    No logs yet. Press Spacebar to record audio.
                  </div>
                )}
                <div ref={logEndRef} />
              </div>

              {/* Spacebar Button */}
              <div className="border-t border-zinc-900 pt-2.5">
                <button
                  onClick={triggerVoiceCommand}
                  className={`w-full py-3.5 font-bold uppercase tracking-widest text-xs flex items-center justify-center space-x-2.5 transition-all duration-200 cursor-pointer border rounded ${isListening
                    ? 'bg-red-950/40 border-red-500 text-red-400 animate-pulse hover:bg-red-950/60'
                    : 'bg-green-950/20 border-green-500 text-green-400 hover:bg-green-500/10 active:bg-green-500/20'
                    }`}
                >
                  {isListening ? (
                    <>
                      <MicOff className="w-4 h-4" />
                      <span>[ STOP RECORDING & SUBMIT ]</span>
                    </>
                  ) : (
                    <>
                      <Mic className="w-4 h-4" />
                      <span>[ PRESS SPACEBAR TO RECORD ]</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          </TerminalPanel>

        </div>
      </div>

      {/* Bottom Manual Input Area */}
      <form onSubmit={handleManualSubmit} className="mt-6 border border-zinc-700 p-2.5 text-zinc-400 text-xs flex items-center bg-black focus-within:border-green-500 focus-within:shadow-md focus-within:shadow-green-500/10 rounded-sm">
        <span className="text-zinc-500 font-bold mr-2 uppercase tracking-widest">[Terminal CLI]:</span>
        <input
          type="text"
          value={manualCmd}
          onChange={(e) => setManualCmd(e.target.value)}
          placeholder="Type a CLI command (e.g. 'open file 1', 'give 4 marks', 'summary', 'check answer', 'revaluate')"
          className="bg-transparent border-none outline-none flex-1 text-xs text-white placeholder-zinc-700 font-mono"
        />
        <span className="animate-pulse ml-1 text-green-500">_</span>
      </form>

      <div className="mt-4 flex flex-col sm:flex-row justify-between items-center text-[10px] text-zinc-600 font-mono select-none border-t border-zinc-900 pt-3 gap-2">
        <div>Blind Evaluator  &copy; 2026. All rights reserved.</div>
        <div className="flex items-center space-x-1.5">
          <span>Press</span>
          <kbd className="bg-zinc-950 text-green-400 border border-zinc-800 px-2 py-0.5 rounded text-[8px] font-bold">H</kbd>
          <span>for shortcut assistance voice guide.</span>
        </div>
      </div>

      {/* Magnifier Lens HUD Overlay */}
      {isMagnifierActive && (
        <div
          style={{
            position: 'fixed',
            left: (magnifierPos.x / zoomLevel) - 105,
            top: (magnifierPos.y / zoomLevel) - 105,
            width: 210,
            height: 210,
            pointerEvents: 'none',
            zIndex: 99999,
          }}
          className="relative flex items-center justify-center select-none"
        >
          {/* Metallic Glass Handle */}
          <div
            style={{
              position: 'absolute',
              bottom: -45,
              right: -45,
              width: 14,
              height: 70,
              transform: 'rotate(-45deg)',
              transformOrigin: 'top left',
              borderRadius: '7px',
              background: isDarkMode
                ? 'linear-gradient(135deg, #52525b 0%, #18181b 50%, #09090b 100%)'
                : 'linear-gradient(135deg, #d4d4d8 0%, #71717a 50%, #27272a 100%)',
              boxShadow: isDarkMode
                ? '0 4px 12px rgba(0,0,0,0.6), inset 0 1px 2px rgba(255,255,255,0.3)'
                : '0 4px 12px rgba(0,0,0,0.3), inset 0 1px 2px rgba(255,255,255,0.8)',
              border: isDarkMode ? '1px solid #3f3f46' : '1px solid #a1a1aa'
            }}
          />

          {/* Outer Lens Frame (Realistic Circular Glass Rim) */}
          <div
            style={{
              width: 210,
              height: 210,
              borderRadius: '50%',
              backgroundColor: isDarkMode ? 'rgba(18, 18, 22, 0.92)' : 'rgba(255, 255, 255, 0.96)',
              backdropFilter: 'blur(16px)',
              WebkitBackdropFilter: 'blur(16px)',
              border: isDarkMode ? '3px solid #22c55e' : '3px solid #15803d',
              boxShadow: isDarkMode
                ? '0 16px 40px rgba(0, 0, 0, 0.8), inset 0 0 20px rgba(34, 197, 94, 0.2), 0 0 15px rgba(34, 197, 94, 0.4)'
                : '0 16px 40px rgba(0, 0, 0, 0.25), inset 0 0 20px rgba(0, 0, 0, 0.05), 0 0 15px rgba(21, 128, 61, 0.3)',
            }}
            className="relative flex flex-col items-center justify-center p-4 text-center overflow-hidden"
          >
            {/* Glass Lens Reflection Overlay */}
            <div
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                height: '45%',
                background: isDarkMode
                  ? 'linear-gradient(180deg, rgba(255,255,255,0.12) 0%, rgba(255,255,255,0) 100%)'
                  : 'linear-gradient(180deg, rgba(255,255,255,0.5) 0%, rgba(255,255,255,0) 100%)',
                borderRadius: '50% 50% 0 0',
                pointerEvents: 'none'
              }}
            />

            {/* Focal Point Reticle / Crosshair */}
            <div className="absolute inset-0 flex items-center justify-center pointer-events-none opacity-15">
              <div className={`w-full h-px ${isDarkMode ? 'bg-green-400' : 'bg-green-700'}`}></div>
              <div className={`h-full w-px absolute ${isDarkMode ? 'bg-green-400' : 'bg-green-700'}`}></div>
              <div className={`w-3 h-3 rounded-full border ${isDarkMode ? 'border-green-400' : 'border-green-700'}`}></div>
            </div>

            {/* Component Tag Badge */}
            <div
              style={{
                backgroundColor: isDarkMode ? 'rgba(24, 24, 27, 0.9)' : '#E8F5E9',
                color: isDarkMode ? '#4ADE80' : '#15803D',
                border: isDarkMode ? '1px solid rgba(74, 222, 128, 0.4)' : '1px solid #86EFAC'
              }}
              className="relative z-10 px-2 py-0.5 rounded-full text-[9px] font-mono font-bold uppercase tracking-widest mb-1.5 flex items-center space-x-1"
            >
              <Search className="w-3 h-3 text-green-600 animate-pulse" />
              <span>{magnifierTag || 'FOCUS'}</span>
            </div>

            {/* ENLARGED TEXT / WORD DISPLAY */}
            <div
              className="relative z-10 font-extrabold tracking-wide leading-tight break-words px-2 select-none max-h-[110px] overflow-hidden flex items-center justify-center"
              style={{
                fontSize: magnifierText.length > 25 ? '15px' : magnifierText.length > 12 ? '18px' : '23px',
                color: isDarkMode ? '#FFFFFF' : '#09090B',
                textShadow: isDarkMode ? '0 2px 4px rgba(0,0,0,0.9)' : 'none'
              }}
            >
              {magnifierText || '(Empty Space)'}
            </div>
          </div>
        </div>
      )}

      {/* Finish Evaluation Fullscreen Overlay */}
      {lastCommand && lastCommand.intent === 'finish_evaluation' && (
        <div className="fixed inset-0 bg-black/90 backdrop-blur-md z-[99999] flex flex-col items-center justify-center space-y-6 font-mono p-4 animate-in fade-in zoom-in-95 duration-500">
          <div className="border border-green-500/30 bg-zinc-950 p-8 rounded shadow-2xl max-w-lg w-full text-center space-y-6 relative overflow-hidden">
            {/* Glow corner effects */}
            <div className="absolute -top-10 -right-10 w-24 h-24 bg-green-500/10 rounded-full blur-2xl"></div>
            <div className="absolute -bottom-10 -left-10 w-24 h-24 bg-green-500/10 rounded-full blur-2xl"></div>

            {/* Animated Badge */}
            <div className="w-16 h-16 rounded-full border border-green-500 bg-green-500/10 flex items-center justify-center mx-auto animate-bounce">
              <Award className="w-8 h-8 text-green-400" />
            </div>

            <div className="space-y-2">
              <h1 className="text-xl font-black text-green-400 tracking-widest uppercase animate-pulse">
                EVALUATION COMPLETE!
              </h1>
              <p className="text-[10px] text-zinc-550 uppercase tracking-widest font-bold">
                Blind Evaluator Grading Engine
              </p>
            </div>

            <div className="bg-zinc-900/60 p-4 border border-zinc-850 rounded text-left">
              <p className="text-zinc-350 text-xs leading-relaxed font-sans">
                {lastCommand.response}
              </p>
            </div>

            <button
              onClick={() => {
                setLastCommand(null);
                setCurrentView('result');
              }}
              className="w-full py-2.5 border border-green-500 bg-green-500/10 hover:bg-green-500/20 text-green-400 font-extrabold uppercase text-xs rounded transition-all cursor-pointer"
            >
              [ Open Results Scorecard ]
            </button>
          </div>
        </div>
      )}

      {/* Stop Session Fullscreen Overlay */}
      {lastCommand && lastCommand.intent === 'stop' && (
        <div className="fixed inset-0 bg-zinc-950/85 backdrop-grayscale z-[99999] flex flex-col items-center justify-center space-y-4 font-mono p-4 animate-in fade-in duration-700">
          <div className="flex flex-col items-center space-y-4">
            <div className="relative w-12 h-12 flex items-center justify-center">
              <div className="absolute inset-0 rounded-full border-4 border-zinc-850"></div>
              <div className="absolute inset-0 rounded-full border-4 border-t-zinc-400 border-r-zinc-400/30 animate-spin"></div>
            </div>
            <div className="text-center space-y-1.5">
              <h2 className="text-white font-extrabold text-xs uppercase tracking-widest animate-pulse">
                Saving Grading Session
              </h2>
              <p className="text-[10px] text-zinc-500 uppercase tracking-widest font-bold">
                Please wait, closing workspace...
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
