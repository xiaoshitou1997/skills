import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import '@xiaoshitou1997/design-tokens/tokens.css';
import '@xiaoshitou1997/app-shell/app-shell.css';
import './styles.css';
import App from './App';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
