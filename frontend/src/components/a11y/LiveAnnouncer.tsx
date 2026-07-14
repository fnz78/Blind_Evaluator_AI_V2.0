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
