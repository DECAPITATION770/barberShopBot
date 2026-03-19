import { useEffect } from "react";
import { HashRouter, Routes, Route, Navigate } from "react-router-dom";
import { initTelegramWebApp, getTelegramUser } from "./lib/telegram";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { PageTitle } from "./components/ui";
import { BarberSelect } from "./pages/BarberSelect";
import { ServiceSelect } from "./pages/ServiceSelect";
import { TimeSelect } from "./pages/TimeSelect";
import { Confirm } from "./pages/Confirm";
import { ExistingBookingPage } from "./pages/ExistingBooking";
import { ManagerPanel } from "./pages/ManagerPanel";
import { ManagerProductForm } from "./pages/ManagerProductForm";
import { CatalogView } from "./pages/CatalogView";
import { ProductDetail } from "./pages/ProductDetail";
import { AdminBookings } from "./pages/AdminBookings";
import { RequireManager } from "./components/RequireManager";

function RequireTelegram({ children }: { children: React.ReactNode }) {
  const tgUser = getTelegramUser();
  if (!tgUser?.id) {
    return (
      <div className="min-h-screen page-theme page-container flex flex-col items-center justify-center p-6 text-center">
        <PageTitle className="text-xl font-semibold mb-2">Доступно только через Telegram</PageTitle>
        <p className="text-[var(--tg-theme-hint-color, #909399)]">
          Откройте бота и нажмите нужную кнопку
        </p>
      </div>
    );
  }
  return <>{children}</>;
}

function App() {
  useEffect(() => {
    initTelegramWebApp();
  }, []);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key !== "Backspace") return;
      const target = e.target as HTMLElement;
      const tagName = target.tagName?.toLowerCase?.() ?? "";
      const isEditable =
        tagName === "input" ||
        tagName === "textarea" ||
        (target.isContentEditable === true && target.getAttribute("contenteditable") === "true");
      if (!isEditable) {
        e.preventDefault();
        e.stopPropagation();
      }
    };
    document.addEventListener("keydown", handleKeyDown, { capture: true });
    return () => document.removeEventListener("keydown", handleKeyDown, { capture: true });
  }, []);

  return (
    <ErrorBoundary>
      <HashRouter>
        <Routes>
          <Route path="/catalog" element={<CatalogView />} />
          <Route path="/catalog/product/:id" element={<ProductDetail />} />
          <Route
            path="/manager"
            element={
              <RequireTelegram>
                <RequireManager>
                  <ManagerPanel />
                </RequireManager>
              </RequireTelegram>
            }
          />
          <Route
            path="/manager/product/:id"
            element={
              <RequireTelegram>
                <RequireManager>
                  <ManagerProductForm />
                </RequireManager>
              </RequireTelegram>
            }
          />
          <Route
            path="/"
            element={
              <RequireTelegram>
                <BarberSelect />
              </RequireTelegram>
            }
          />
          <Route path="/existing-booking" element={<RequireTelegram><ExistingBookingPage /></RequireTelegram>} />
          <Route path="/service" element={<RequireTelegram><ServiceSelect /></RequireTelegram>} />
          <Route path="/time" element={<RequireTelegram><TimeSelect /></RequireTelegram>} />
          <Route path="/confirm" element={<RequireTelegram><Confirm /></RequireTelegram>} />
          <Route path="/admin/bookings" element={<RequireTelegram><AdminBookings /></RequireTelegram>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </HashRouter>
    </ErrorBoundary>
  );
}

export default App;
