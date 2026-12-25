/**
 * App.tsx — Root Layout & Router
 * ---------------------------------------------------------------------------
 * Status: [USED] Imported and rendered by main.tsx.
 * Purpose:
 *   - Wraps the entire app in global state providers:
 *       1. SessionProvider (student, questions, marks, files, results)
 *       2. VoiceProvider   (microphone recording, voice logs, active view)
 *   - Sets up React Router routes:
 *       - "/"  -> SplashScreen (auto-redirects to /dashboard after 2.8s)
 *       - "*"  -> Dashboard    (single main screen with Microphone + LiveAnnouncer)
 *   - Applies saved accessibility preferences (large font mode & light/dark theme) on mount.
 */
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { SessionProvider } from './contexts/SessionContext';
import { VoiceProvider } from './contexts/VoiceContext';
import { Microphone } from './components/voice/Microphone';
import { LiveAnnouncer } from './components/a11y/LiveAnnouncer';

// Pages
import SplashScreen from './pages/SplashScreen';
import Dashboard from './pages/Dashboard';

// Inner component to activate hooks within Providers context
const AppContent: React.FC = () => {
  const location = useLocation();

  // Load and apply accessibility font size multiplier and theme on app mount
  React.useEffect(() => {
    const isLarge = localStorage.getItem('is_large_font') === 'true';
    if (isLarge) {
      document.documentElement.classList.add('large-font-mode');
    } else {
      document.documentElement.classList.remove('large-font-mode');
    }

    const theme = localStorage.getItem('theme') || 'dark';
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
      document.documentElement.classList.remove('light');
    } else {
      document.documentElement.classList.add('light');
      document.documentElement.classList.remove('dark');
    }
  }, []);

  // Determine if active page should hide standard workspace layout
  const isNoLayoutPage = location.pathname === '/';

  if (isNoLayoutPage) {
    return (
      <>
        <LiveAnnouncer />
        <Routes>
          <Route path="/" element={<SplashScreen />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </>
    );
  }

  return (
    <div className="flex bg-black text-zinc-100 min-h-screen font-sans selection:bg-white selection:text-black">
      <LiveAnnouncer />
      <div className="flex-1 flex flex-col min-w-0 min-h-screen relative w-full">
        <main className="flex-1 w-full max-w-full overflow-hidden">
          <Routes>
            <Route path="*" element={<Dashboard />} />
          </Routes>
        </main>
        <Microphone />
      </div>
    </div>
  );
};

export const App: React.FC = () => {
  return (
    <SessionProvider>
      <VoiceProvider>
        <Router>
          <AppContent />
        </Router>
      </VoiceProvider>
    </SessionProvider>
  );
};

export default App;
