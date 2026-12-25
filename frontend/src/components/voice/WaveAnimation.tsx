/**
 * components/voice/WaveAnimation.tsx — Audio State Visualizer
 * ---------------------------------------------------------------------------
 * Status: [USED] Rendered by components/voice/Microphone.tsx.
 * Purpose: Shows animated bars/dots depending on voice engine state:
 *   - isListening -> 5 vertical pulsing wave bars
 *   - isThinking  -> 3 bouncing dots
 *   - isSpeaking  -> 5 pulsing equalizer bars
 *   - idle        -> 3 static dots
 */
import React from 'react';

interface WaveAnimationProps {
  isListening: boolean;
  isThinking: boolean;
  isSpeaking: boolean;
}

export const WaveAnimation: React.FC<WaveAnimationProps> = ({
  isListening,
  isThinking,
  isSpeaking,
}) => {
  if (!isListening && !isThinking && !isSpeaking) {
    return (
      <div className="flex items-center justify-center space-x-1.5 h-12" aria-hidden="true">
        <div className="w-1.5 h-1.5 bg-zinc-700 rounded-full" />
        <div className="w-1.5 h-1.5 bg-zinc-700 rounded-full" />
        <div className="w-1.5 h-1.5 bg-zinc-700 rounded-full" />
      </div>
    );
  }

  return (
    <div 
      className="flex items-center justify-center space-x-1.5 h-12 px-4" 
      aria-label={isListening ? "Listening audio waves" : (isThinking ? "Thinking waves" : "Speaking waves")}
    >
      {isListening && (
        <>
          <div className="w-1 bg-white rounded-full animate-voice-wave-1" />
          <div className="w-1 bg-white rounded-full animate-voice-wave-2" />
          <div className="w-1 bg-white rounded-full animate-voice-wave-3" />
          <div className="w-1 bg-white rounded-full animate-voice-wave-4" />
          <div className="w-1 bg-white rounded-full animate-voice-wave-5" />
        </>
      )}

      {isThinking && (
        <div className="flex space-x-2">
          <div className="w-2.5 h-2.5 bg-zinc-400 rounded-full animate-bounce" style={{ animationDelay: '0s' }} />
          <div className="w-2.5 h-2.5 bg-zinc-400 rounded-full animate-bounce" style={{ animationDelay: '0.15s' }} />
          <div className="w-2.5 h-2.5 bg-zinc-400 rounded-full animate-bounce" style={{ animationDelay: '0.3s' }} />
        </div>
      )}

      {isSpeaking && (
        <>
          <div className="w-1 bg-zinc-300 rounded-full animate-pulse" style={{ height: '24px', animationDuration: '0.8s' }} />
          <div className="w-1 bg-zinc-300 rounded-full animate-pulse" style={{ height: '36px', animationDuration: '0.6s' }} />
          <div className="w-1 bg-zinc-300 rounded-full animate-pulse" style={{ height: '20px', animationDuration: '0.7s' }} />
          <div className="w-1 bg-zinc-300 rounded-full animate-pulse" style={{ height: '40px', animationDuration: '0.5s' }} />
          <div className="w-1 bg-zinc-300 rounded-full animate-pulse" style={{ height: '14px', animationDuration: '0.9s' }} />
        </>
      )}
    </div>
  );
};
