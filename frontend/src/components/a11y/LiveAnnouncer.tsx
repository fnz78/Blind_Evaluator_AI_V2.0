/**
 * components/a11y/LiveAnnouncer.tsx — Screen Reader ARIA Live Region
 * ---------------------------------------------------------------------------
 * Status: [USED] Rendered globally in App.tsx (on both SplashScreen and Dashboard).
 * Purpose: Visually hidden box (sr-only) that pushes `announcement` text from
 *          SessionContext to screen readers (NVDA, JAWS, VoiceOver) immediately.
 */
import React from 'react';
import { useSession } from '../../contexts/SessionContext';

export const LiveAnnouncer: React.FC = () => {
  const { announcement } = useSession();

  return (
    <div 
      className="sr-only p-0 m-0 border-0 h-px w-px overflow-hidden absolute whitespace-nowrap"
      id="a11y-live-announcer"
      role="status"
      aria-live="assertive"
      aria-atomic="true"
    >
      {announcement}
    </div>
  );
};
export default LiveAnnouncer;
