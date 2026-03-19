import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { format } from "date-fns";
import { ru } from "date-fns/locale";
import { createBooking, ActiveBookingError } from "../api/client";
import { useBookingStore } from "../stores/booking";
import { getTelegramUser, isTelegramWebApp, hapticLight } from "../lib/telegram";
import { useBackButton } from "../hooks/useBackButton";
import { formatPhoneInput, getPhoneDigits } from "../lib/phoneMask";
import { StepIndicator } from "../components/StepIndicator";
import { BackLink, Button, FieldLabel, Panel, Page, PageTitle } from "../components/ui";

export function Confirm() {
  const navigate = useNavigate();
  const {
    barber,
    service,
    dateTime,
    clientName,
    clientPhone,
    setClientName,
    setClientPhone,
    reset,
  } = useBookingStore();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const nameInputRef = useRef<HTMLInputElement>(null);

  const tgUser = getTelegramUser();
  const inTelegram = isTelegramWebApp();
  const needsTelegramId = inTelegram && !tgUser?.id;

  useBackButton(() => navigate("/time"));

  useEffect(() => {
    if (!clientName.trim() && tgUser?.first_name) {
      setClientName(tgUser.first_name);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps -- run once on mount to prefill from Telegram
  }, [tgUser?.first_name]);

  useEffect(() => {
    const formatted = formatPhoneInput(clientPhone);
    if (clientPhone && formatted !== clientPhone) {
      setClientPhone(formatted);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps -- format persisted phone on mount
  }, []);

  useEffect(() => {
    nameInputRef.current?.focus();
  }, []);

  const digitsOnly = getPhoneDigits(clientPhone);
  const phoneValid = digitsOnly.length >= 10 && digitsOnly.length <= 15;

  const canSubmit =
    barber &&
    service &&
    dateTime &&
    clientName.trim() &&
    clientPhone.trim() &&
    phoneValid &&
    (!inTelegram || Boolean(tgUser?.id));

  const handleSubmit = async () => {
    if (!canSubmit) return;
    setLoading(true);
    setError(null);
    try {
      await createBooking({
        employee_id: barber!.id,
        service_id: service!.id,
        client_name: clientName.trim(),
        client_phone: getPhoneDigits(clientPhone),
        client_telegram_id: tgUser?.id,
        datetime: dateTime!.toISOString(),
      });
      hapticLight();
      reset();
      if (window.Telegram?.WebApp) {
        window.Telegram.WebApp.close();
      } else {
        setSuccess(true);
      }
    } catch (e) {
      if (e instanceof ActiveBookingError) {
        navigate("/existing-booking", { replace: true });
        return;
      }
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setLoading(false);
    }
  };

  if (!barber || !service || !dateTime) {
    navigate("/");
    return null;
  }

  if (success) {
    return (
      <Page className="p-4">
        <Panel className="space-y-4 text-center" role="status" aria-live="polite">
          <div className="animate-success-pop text-center">
            <div className="w-16 h-16 rounded-full btn-accent flex items-center justify-center text-3xl mb-4 mx-auto">
              ✓
            </div>
            <PageTitle className="mb-2 text-[var(--tg-theme-accent)]">Запись создана!</PageTitle>
            <p className="text-hint text-center">
              Мы ждём вас в указанное время.
            </p>
          </div>
          <Button onClick={() => navigate("/")} className="w-full px-6 py-3">
            Закрыть
          </Button>
        </Panel>
      </Page>
    );
  }

  const handlePhoneChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const formatted = formatPhoneInput(e.target.value);
    setClientPhone(formatted);
  };

  return (
    <Page className="p-4 pb-24">
      <div className="mx-auto flex flex-col gap-5 max-w-4xl">
        <Panel className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <StepIndicator currentStep={4} />
              <PageTitle className="mt-2">Подтверждение</PageTitle>
            </div>
            <BackLink
              onClick={() => {
                hapticLight();
                navigate("/time");
              }}
              className="text-sm uppercase tracking-[0.18em]"
            >
              ← Назад
            </BackLink>
          </div>
          <p className="text-sm text-hint">Проверьте данные перед отправкой.</p>
        </Panel>

        <Panel className="space-y-2">
          <p>
            <span className="text-hint">Барбер:</span> {barber.name}
          </p>
          <p>
            <span className="text-hint">Услуга:</span> {service.name}
          </p>
          <p>
            <span className="text-hint">Время:</span>{" "}
            {format(dateTime, "d MMMM, HH:mm", { locale: ru })}
          </p>
        </Panel>

        {needsTelegramId && (
          <Panel className="bg-[rgba(255,159,66,0.08)] border border-[rgba(255,159,66,0.35)] text-sm">
            <p>
              Запись доступна только через Telegram. Откройте бота и нажмите «Записаться».
            </p>
          </Panel>
        )}

        <Panel className="space-y-4">
          <div>
            <FieldLabel>Ваше имя</FieldLabel>
            <input
              ref={nameInputRef}
              type="text"
              value={clientName}
              onChange={(e) => setClientName(e.target.value)}
              placeholder="Иван"
              className="input-theme px-4 py-3 outline-none focus:ring-2 focus:ring-[var(--tg-theme-accent)]"
            />
          </div>
          <div>
            <FieldLabel>Телефон</FieldLabel>
            <input
              type="tel"
              value={clientPhone}
              onChange={handlePhoneChange}
            placeholder="+998 (99) 123-45-67"
              className="input-theme px-4 py-3 outline-none focus:ring-2 focus:ring-[var(--tg-theme-accent)]"
              aria-invalid={clientPhone.length > 0 && !phoneValid}
              aria-describedby={clientPhone.length > 0 && !phoneValid ? "phone-hint" : undefined}
            />
            {clientPhone.length > 0 && !phoneValid && (
              <p id="phone-hint" className="text-sm text-amber-500 mt-1">
                Введите 10–15 цифр
              </p>
            )}
          </div>
        </Panel>

        {error && (
          <p className="text-red-400 text-sm" role="alert" aria-live="polite">{error}</p>
        )}
      </div>

      <div className="sticky bottom-0 left-0 right-0 -mx-4 -mb-4 p-4 page-container pt-4 bg-[var(--tg-theme-bg-color)]">
        <Button
          onClick={() => {
            hapticLight();
            handleSubmit();
          }}
          disabled={!canSubmit || loading || needsTelegramId}
          className="w-full py-4 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? "Отправка..." : "Записаться"}
        </Button>
      </div>
    </Page>
  );
}
