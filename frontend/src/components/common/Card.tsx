/**
 * components/common/Card.tsx — Reusable Container Card
 * ---------------------------------------------------------------------------
 * Status: [USED] Only imported by components/voice/Microphone.tsx.
 * Note:   Only `variant="glass"` is currently used.
 *         [UNUSED OPTIONS] variants `default`, `borderless`, and `hoverEffect`
 *         are not currently passed anywhere.
 */
import React from 'react';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: 'default' | 'glass' | 'borderless';
  hoverEffect?: boolean;
}

export const Card: React.FC<CardProps> = ({
  children,
  variant = 'default',
  hoverEffect = false,
  className = '',
  ...props
}) => {
  const baseStyle = 'rounded-3xl border border-zinc-800/80 transition-all duration-300 font-sans';
  
  const variants = {
    default: 'bg-zinc-950/80 text-zinc-100',
    glass: 'glass-panel text-zinc-100 shadow-premium',
    borderless: 'bg-transparent text-zinc-100 border-none',
  };

  const hoverStyle = hoverEffect 
    ? 'hover:border-zinc-700/80 hover:shadow-[0_0_20px_rgba(255,255,255,0.03)] hover:-translate-y-0.5' 
    : '';

  return (
    <div
      className={`${baseStyle} ${variants[variant]} ${hoverStyle} ${className}`}
      {...props}
    >
      {children}
    </div>
  );
};
