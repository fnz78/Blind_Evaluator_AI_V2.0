/**
 * components/common/Button.tsx — Reusable Styled Button
 * ---------------------------------------------------------------------------
 * Status: [USED] Only imported by components/voice/Microphone.tsx (the "Run" button).
 * Note:   Only `variant="primary"` is currently used.
 *         [UNUSED OPTIONS] variants `secondary`, `outline`, `ghost`, sizes `sm`/`lg`,
 *         and the `loading` spinner prop are not currently passed anywhere.
 */
import React from 'react';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
}

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'md',
  loading = false,
  className = '',
  ...props
}) => {
  const baseStyle = 'inline-flex items-center justify-center font-sans font-medium rounded-2xl transition-all duration-200 active:scale-95 disabled:opacity-40 disabled:pointer-events-none focus-ring cursor-pointer';
  
  const variants = {
    primary: 'bg-white text-black hover:bg-zinc-200 border border-transparent',
    secondary: 'bg-zinc-900 text-white hover:bg-zinc-800 border border-zinc-800',
    outline: 'bg-transparent text-white hover:bg-zinc-950 border border-zinc-800 hover:border-zinc-700',
    ghost: 'bg-transparent text-zinc-400 hover:text-white hover:bg-zinc-950 border border-transparent',
  };

  const sizes = {
    sm: 'text-sm px-4 py-2 min-h-[38px]',
    md: 'text-base px-6 py-3 min-h-[46px]',
    lg: 'text-lg px-8 py-4 min-h-[54px]',
  };

  return (
    <button
      className={`${baseStyle} ${variants[variant]} ${sizes[size]} ${className}`}
      disabled={loading || props.disabled}
      {...props}
    >
      {loading ? (
        <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-current" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
        </svg>
      ) : null}
      {children}
    </button>
  );
};
