/**
 * main.tsx — React Application Entry Point
 * ---------------------------------------------------------------------------
 * Status: [USED] Loaded directly by frontend/index.html (<script type="module" src="/src/main.tsx">).
 * Purpose:
 *   1. Imports global Tailwind CSS & theme styles (index.css).
 *   2. Finds the <div id="root"> element in index.html.
 *   3. Renders the root <App /> component inside React StrictMode.
 */
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
