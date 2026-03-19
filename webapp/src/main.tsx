import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

// Нормализация hash для совместимости с Telegram Web App:
// Telegram передаёт init data в hash (#tgWebAppData=...), что ломает HashRouter и затирает наш путь.
// Сохраняем целевой путь из query (?mode=catalog) и восстанавливаем hash для роутера.
const hash = window.location.hash;
const params = new URLSearchParams(window.location.search);
const mode = params.get('mode');
let targetHash = '#/';
if (mode === 'catalog') targetHash = '#/catalog';
else if (mode === 'manager') targetHash = '#/manager';
else if (mode === 'existing-booking') targetHash = '#/existing-booking';
else if (mode === 'admin-bookings') targetHash = '#/admin/bookings';
if (hash && (hash.includes('tgWebAppData') || hash.includes('tgWebAppVersion'))) {
  params.delete('mode');
  const search = params.toString() ? '?' + params.toString() : '';
  window.history.replaceState(null, '', window.location.pathname + search + targetHash);
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
