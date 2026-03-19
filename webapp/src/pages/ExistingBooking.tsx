import { useEffect, useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { format, formatDistanceToNow } from "date-fns";
import { ru } from "date-fns/locale";
import { cancelBooking, fetchMyBooking, type MyBooking } from "../api/client";
import { getTelegramUser, hapticLight, hideBackButton } from "../lib/telegram";
import { Button, Page, PageTitle, Panel } from "../components/ui";

export function ExistingBookingPage() {
  const navigate = useNavigate();
  const [booking, setBooking] = useState<MyBooking | null | "loading" | "error">("loading");

  useEffect(() => {
    hideBackButton();
    return () => hideBackButton();
  }, []);

  const loadBooking = () => {
    const tgUser = getTelegramUser();
    if (!tgUser?.id) {
      navigate("/", { replace: true });
      return;
    }
    setBooking("loading");
    fetchMyBooking(tgUser.id)
      .then((b) => setBooking(b ?? null))
      .catch(() => setBooking("error"));
  };

  useEffect(() => {
    const tgUser = getTelegramUser();
    if (!tgUser?.id) {
      navigate("/", { replace: true });
      return;
    }
    fetchMyBooking(tgUser.id)
      .then((b) => setBooking(b ?? null))
      .catch(() => setBooking("error"));
  }, [navigate]);

  if (booking === "loading") {
    return (
      <Page className="p-4">
        <Panel className="space-y-4">
          <PageTitle>Ваша запись</PageTitle>
          <p className="text-sm text-hint">Загружаем детали...</p>
        </Panel>
        <div className="space-y-4">
          <div className="h-24 rounded-2xl skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]" />
          <div className="h-32 rounded-2xl skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]" />
        </div>
      </Page>
    );
  }

  if (booking === "error") {
    return (
      <Page className="p-4">
        <Panel className="space-y-4" role="alert" aria-live="polite">
          <PageTitle>Ваша запись</PageTitle>
          <p className="text-red-400 text-sm">Не удалось загрузить запись. Проверьте соединение.</p>
          <Button className="w-full" onClick={loadBooking}>
            Повторить
          </Button>
        </Panel>
      </Page>
    );
  }

  if (booking === null) {
    navigate("/", { replace: true });
    return null;
  }

  return (
    <ExistingBookingContent booking={booking} onCanceled={() => navigate("/", { replace: true })} />
  );
}

function ExistingBookingContent({
  booking,
  onCanceled,
}: {
  booking: MyBooking;
  onCanceled: () => void;
}) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showConfirm, setShowConfirm] = useState(false);
  const noButtonRef = useRef<HTMLButtonElement>(null);
  const cancelButtonRef = useRef<HTMLButtonElement>(null);
  const hadConfirmRef = useRef(false);

  const handleCancel = async () => {
    const tgUser = window.Telegram?.WebApp?.initDataUnsafe?.user;
    if (!tgUser?.id) return;
    setLoading(true);
    setError(null);
    try {
      await cancelBooking(booking.id, tgUser.id);
      hapticLight();
      onCanceled();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка отмены");
    } finally {
      setLoading(false);
    }
  };

  const handleCancelClick = () => {
    hapticLight();
    setShowConfirm(true);
  };

  useEffect(() => {
    if (showConfirm) {
      hadConfirmRef.current = true;
      noButtonRef.current?.focus();
    } else if (hadConfirmRef.current) {
      cancelButtonRef.current?.focus();
    }
  }, [showConfirm]);

  const handleLeave = () => {
    hapticLight();
    if (window.Telegram?.WebApp?.close) {
      window.Telegram.WebApp.close();
    } else {
      onCanceled();
    }
  };

  const bookingDate = new Date(booking.datetime);
  const timeUntil = bookingDate.getTime() > Date.now()
    ? formatDistanceToNow(bookingDate, { addSuffix: true, locale: ru })
    : null;

  return (
    <Page className="p-4">
      <div className="mx-auto flex flex-col gap-4 max-w-4xl">
        <Panel className="space-y-2">
          <PageTitle className="text-2xl">Ваша запись</PageTitle>
          <p className="text-sm text-hint">
            У вас уже есть активная запись. Отмените её, чтобы создать новую.
          </p>
        </Panel>

        <Panel className="space-y-4">
          <div className="text-center py-2">
            <span className="text-4xl block mb-1">📅</span>
            <div className="text-xl font-semibold text-[var(--tg-theme-text-color)]">
              {format(bookingDate, "d MMMM", { locale: ru })}
            </div>
            <div className="text-2xl font-bold text-[var(--tg-theme-accent)]">
              {format(bookingDate, "HH:mm", { locale: ru })}
            </div>
            {timeUntil && (
              <p className="text-sm text-hint mt-1">До приёма {timeUntil}</p>
            )}
          </div>
          <div className="space-y-2 pt-2 border-t border-[var(--tg-theme-hint-color)]/20">
            <p className="flex items-center gap-2">
              <span className="text-hint">👤 Мастер:</span>
              <span>{booking.employee_name}</span>
            </p>
            <p className="flex items-center gap-2">
              <span className="text-hint">✂️ Услуга:</span>
              <span>{booking.service_name}</span>
            </p>
          </div>
        </Panel>

        {error && (
          <p className="text-red-400 text-sm" role="alert" aria-live="polite">{error}</p>
        )}

        <div className="flex flex-col gap-3">
          <Button
            ref={cancelButtonRef}
            onClick={handleCancelClick}
            disabled={loading}
            className="w-full py-4 disabled:opacity-50"
          >
            {loading ? "Отмена…" : "Отменить запись"}
          </Button>
          <Button
            onClick={handleLeave}
            tone="secondary"
            className="w-full py-4 font-medium"
          >
            Оставить как есть
          </Button>
        </div>
      </div>

      {showConfirm && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
          style={{ backgroundColor: "rgba(0,0,0,0.6)" }}
          role="dialog"
          aria-modal="true"
          aria-labelledby="confirm-title"
          onClick={(e) => {
            if (e.target === e.currentTarget) {
              hapticLight();
              setShowConfirm(false);
            }
          }}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="rounded-xl p-6 max-w-sm w-full card-theme"
          >
            <h2 id="confirm-title" className="text-lg font-semibold mb-2">
              Вы уверены?
            </h2>
            <p className="text-sm mb-4 text-hint">
              Запись будет отменена. Это действие нельзя отменить.
            </p>
            <div className="flex gap-3">
              <Button
                ref={noButtonRef}
                onClick={() => {
                  hapticLight();
                  setShowConfirm(false);
                }}
                tone="secondary"
                className="flex-1 py-3 font-medium"
                aria-label="Не отменять, закрыть"
              >
                Нет
              </Button>
              <Button
                onClick={() => {
                  setShowConfirm(false);
                  handleCancel();
                }}
                disabled={loading}
                className="flex-1 py-3 disabled:opacity-50"
              >
                {loading ? "Отмена…" : "Да, отменить"}
              </Button>
            </div>
          </div>
        </div>
      )}
    </Page>
  );
}
