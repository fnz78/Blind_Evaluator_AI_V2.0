/**
 * pages/SplashScreen.tsx — Animated Intro Screen
 * ---------------------------------------------------------------------------
 * Status: [USED] Rendered by App.tsx for the "/" route.
 * Purpose: Shows the pulsing Blind Evaluator logo for 2.8 seconds, then
 *          automatically navigates to "/dashboard".
 */
import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

export const SplashScreen: React.FC = () => {
  const navigate = useNavigate();

  useEffect(() => {
    const timer = setTimeout(() => {
      navigate('/dashboard');
    }, 2800);
    return () => clearTimeout(timer);
  }, [navigate]);

  return (
    <div className="min-h-screen bg-black text-white flex flex-col items-center justify-center font-sans relative select-none">
      {/* Nothing Phone layout: dotted texture ring logo */}
      <div className="relative mb-6">
        <div className="w-24 h-24 rounded-full border border-white/20 flex items-center justify-center animate-pulse">
          <div className="w-16 h-16 rounded-full border border-dashed border-white/40 flex items-center justify-center">
            <div className="w-6 h-6 bg-white rounded-full" />
          </div>
        </div>
      </div>

      <h1 className="text-xl font-bold tracking-[0.3em] text-white uppercase mb-2">
        Blind Evaluator
      </h1>
      <span className="text-[11px] font-mono tracking-widest text-zinc-500 uppercase">
        Context System Initializing...
      </span>
    </div>
  );
};
export default SplashScreen;
