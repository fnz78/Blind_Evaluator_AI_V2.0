/**
 * components/voice/Microphone.tsx — Floating Mic Button & Voice Console
 * ---------------------------------------------------------------------------
 * Status: [USED] Rendered globally in App.tsx on the Dashboard layout.
 * Purpose:
 *   - Floating bottom-right microphone button to start/stop recording.
 *   - Keyboard button that toggles a collapsible Voice Console panel
 *     (shows last transcript, command history, and a manual text command box).
 *   - Displays <WaveAnimation /> badge while listening, thinking, or speaking.
 * Note: Automatically hides the console card while the HUD overlay (`lastCommand`)
 *       is visible so the two panels don't overlap.
 */
import React, { useState } from 'react';
import { Mic, Keyboard } from 'lucide-react';
import { useVoice } from '../../contexts/VoiceContext';
import { WaveAnimation } from './WaveAnimation';
import { Card } from '../common/Card';
import { Button } from '../common/Button';

export const Microphone: React.FC = () => {
  const {
    isListening,
    isThinking,
    isSpeaking,
    lastTranscript,
    commandHistory,
    triggerVoiceCommand,
    addManualCommand,
    lastCommand
  } = useVoice();
  const [userWantsConsoleOpen, setUserWantsConsoleOpen] = useState<boolean>(false);
  const [textCommand, setTextCommand] = useState<string>('');

  // Automatically shrink console card when auto-dismissal HUD overlay (lastCommand) is active
  const isConsoleVisible = userWantsConsoleOpen && !lastCommand;
  const isTemporarilyShrunk = userWantsConsoleOpen && !!lastCommand;

  const handleTextSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!textCommand.trim()) return;
    addManualCommand(textCommand.trim());
    setTextCommand('');
  };

  const toggleConsole = () => {
    setUserWantsConsoleOpen((prev) => !prev);
  };

  return (
    <div className="fixed bottom-8 right-8 z-50 flex flex-col items-end space-y-4 font-sans select-none">
      {/* Console panel showing history logs & manual text input fallback */}
      {isConsoleVisible && (
        <Card className="w-80 p-5 bg-black border border-zinc-800 shadow-premium rounded-3xl space-y-4 animate-in fade-in zoom-in-95 duration-200" variant="glass">
          <div className="flex justify-between items-center border-b border-zinc-900 pb-3">
            <span className="text-[13px] font-semibold text-white tracking-widest uppercase">Voice Console</span>
            <button
              onClick={() => setUserWantsConsoleOpen(false)}
              className="text-zinc-500 hover:text-white text-xs cursor-pointer focus-ring px-2 py-1 rounded-md"
              aria-label="Close Voice Console"
            >
              Close
            </button>
          </div>

          {/* Transcript preview */}
          <div className="bg-zinc-950 p-3 rounded-2xl border border-zinc-900 min-h-[64px] flex items-center">
            <p className="text-sm font-light leading-relaxed text-zinc-300 italic">
              {lastTranscript ? `"${lastTranscript}"` : "No transcription captured yet."}
            </p>
          </div>

          {/* Command History list */}
          <div className="space-y-2">
            <span className="text-[11px] font-medium text-zinc-500 tracking-wider uppercase block">Command History</span>
            <div className="space-y-1 max-h-24 overflow-y-auto pr-1">
              {commandHistory.length > 0 ? (
                commandHistory.map((cmd, idx) => (
                  <div key={idx} className="flex justify-between items-center text-xs py-1 px-2 bg-zinc-900/40 rounded-lg text-zinc-400 font-mono">
                    <span>{cmd}</span>
                    <span className="text-[9px] text-zinc-600">Processed</span>
                  </div>
                ))
              ) : (
                <span className="text-xs text-zinc-600 italic">History empty</span>
              )}
            </div>
          </div>

          {/* Fallback Form */}
          <form onSubmit={handleTextSubmit} className="flex items-center space-x-2 border-t border-zinc-900 pt-3">
            <input
              type="text"
              placeholder="Type assistant command..."
              value={textCommand}
              onChange={(e) => setTextCommand(e.target.value)}
              className="flex-1 bg-zinc-950 border border-zinc-900 text-xs px-3 py-2 rounded-xl focus:border-zinc-700 outline-none text-white font-sans"
              aria-label="Manual command input field"
            />
            <Button type="submit" variant="primary" className="h-[32px] min-h-[32px] px-3 py-1 rounded-xl text-xs">
              Run
            </Button>
          </form>
        </Card>
      )}

      {/* Floating Controller Stack */}
      <div className="flex items-center space-x-3">
        {/* Toggle Manual input console */}
        <button
          onClick={toggleConsole}
          className={`
            relative p-3.5 rounded-full border transition-all duration-200 cursor-pointer focus-ring
            ${userWantsConsoleOpen
              ? 'bg-white text-black border-transparent shadow-lg'
              : 'bg-zinc-950 text-zinc-400 border-zinc-800 hover:text-white hover:border-zinc-700'
            }
          `}
          aria-label="Toggle command input console"
          title={isTemporarilyShrunk ? "Console minimized while visual HUD is active" : "Toggle Voice Console"}
        >
          <Keyboard className="w-5 h-5" />
          {isTemporarilyShrunk && (
            <span className="absolute -top-1 -right-1 w-3 h-3 bg-green-500 rounded-full animate-ping" />
          )}
        </button>

        {/* Tactile Microphone core */}
        <button
          onClick={triggerVoiceCommand}
          className={`
            relative p-6 rounded-full border transition-all duration-300 active:scale-95 cursor-pointer focus-ring
            ${isListening
              ? 'bg-white text-black border-transparent shadow-[0_0_30px_rgba(255,255,255,0.2)] animate-pulse'
              : (isThinking || isSpeaking)
                ? 'bg-zinc-900 text-white border-zinc-700'
                : 'bg-zinc-950 text-zinc-300 border-zinc-800 hover:text-white hover:border-zinc-700'
            }
          `}
          aria-label={isListening ? "Stop listening voice assistant" : "Trigger voice assistant microphone listener"}
        >
          {isListening ? (
            <Mic className="w-6 h-6 animate-ping absolute opacity-30" />
          ) : null}
          <Mic className="w-6 h-6 relative z-10" />

          {/* Nothing Phone styling circle overlay */}
          <div className="absolute -inset-1 border border-white/5 rounded-full pointer-events-none" />
        </button>
      </div>

      {/* Audio Wave state banner */}
      {(isListening || isThinking || isSpeaking) && (
        <Card variant="glass" className="py-2 px-4 flex items-center space-x-3 bg-black border border-zinc-800 rounded-full shadow-lg">
          <WaveAnimation isListening={isListening} isThinking={isThinking} isSpeaking={isSpeaking} />
          <span className="text-xs font-mono tracking-widest text-zinc-400 uppercase pr-2">
            {isListening ? "Listening" : (isThinking ? "Thinking" : "Speaking")}
          </span>
        </Card>
      )}
    </div>
  );
};
