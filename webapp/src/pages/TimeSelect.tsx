import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchSettings, fetchBusySlots } from "../api/client";
import { useBookingStore } from "../stores/booking";
import { Calendar } from "../components/Calendar";
import { TimePicker } from "../components/TimePicker";
import { StepIndicator } from "../components/StepIndicator";
import { hapticLight } from "../lib/telegram";
import { useBackButton } from "../hooks/useBackButton";
import { startOfDay } from "date-fns";
import { BackLink, Page, Panel, PageTitle, Section } from "../components/ui";

const DEFAULT_SETTINGS = {
  work_start: "09:00",
  work_end: "21:00",
  slot_step_minutes: 30,
} as const;

let settingsCache: { work_start: string; work_end: string; slot_step_minutes: number } | null = null;

export function TimeSelect() {
  const navigate = useNavigate();
  const { barber, service, dateTime, setDateTime, _hasHydrated } = useBookingStore();
  const [settings, setSettings] = useState<{
    work_start: string;
    work_end: string;
    slot_step_minutes: number;
  } | null>(settingsCache);
  const [busySlots, setBusySlots] = useState<string[]>([]);
  const [selectedDate, setSelectedDate] = useState<Date | null>(() =>
    dateTime ? startOfDay(dateTime) : startOfDay(new Date())
  );
  const [step, setStep] = useState<1 | 2>(1);
  const [loading, setLoading] = useState(!settingsCache);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (_hasHydrated && (!barber || !service)) {
      navigate("/");
      return;
    }
    if (!barber || !service) return;
    fetchSettings()
      .then((s) => {
        settingsCache = s;
        setSettings(s);
        setError(null);
      })
      .catch((e) => {
        setError(e?.message ?? "Не удалось загрузить настройки. Проверьте подключение к интернету.");
        settingsCache = DEFAULT_SETTINGS;
        setSettings(DEFAULT_SETTINGS);
      })
      .finally(() => setLoading(false));
  }, [_hasHydrated, barber, service, navigate]);

  useEffect(() => {
    if (!barber || !selectedDate) return;
    const dateStr = selectedDate.toISOString().slice(0, 10);
    fetchBusySlots(barber.id, dateStr).then(setBusySlots);
  }, [barber, selectedDate]);

  const handleDateSelect = (d: Date) => {
    setSelectedDate(d);
    setDateTime(null);
    setStep(1);
  };

  const handleTimeSelect = useCallback((dt: Date) => {
    setDateTime(dt);
  }, [setDateTime]);

  const isTimeBusy = dateTime
    ? busySlots.some((s) => {
        const d = new Date(s);
        return (
          d.getHours() === dateTime.getHours() &&
          d.getMinutes() === dateTime.getMinutes()
        );
      })
    : false;

  const handleNext = () => {
    if (dateTime && !isTimeBusy) {
      hapticLight();
      navigate("/confirm");
    }
  };

  useBackButton(() => {
    if (step === 2) {
      setStep(1);
    } else {
      navigate("/service");
    }
  });

  const actionButtonClass =
    "time-cta-button btn-contrast min-h-[58px] rounded-full transition-transform duration-200 enabled:hover:scale-[0.99] disabled:cursor-not-allowed";

  const renderSkeleton = (label: string) => (
    <Page className="p-4 flex flex-col gap-6">
      <Panel className="space-y-3">
        <PageTitle className="text-3xl">{label}</PageTitle>
        <p className="text-sm text-hint uppercase tracking-[0.28em]">Загрузка</p>
      </Panel>
      <Section className="space-y-4">
        <div className="h-24 rounded-[32px] time-panel skeleton-shimmer" />
        <div className="h-56 rounded-[32px] time-panel skeleton-shimmer" />
      </Section>
    </Page>
  );

  if (!barber || !service) {
    if (_hasHydrated) return null;
    return renderSkeleton("Выберите дату и время");
  }

  if (loading || !settings) {
    return renderSkeleton("Настраиваем расписание");
  }

  const effectiveSettings = settings ?? DEFAULT_SETTINGS;
  const selectedDateLabel = selectedDate
    ? selectedDate.toLocaleDateString("ru-RU", {
        weekday: "long",
        day: "numeric",
        month: "long",
      })
    : null;
  const selectedTimeLabel = dateTime
    ? dateTime.toLocaleTimeString("ru-RU", {
        hour: "2-digit",
        minute: "2-digit",
      })
    : null;

  return (
    <Page className="p-4">
      <div className="mx-auto flex min-h-[calc(100dvh-2rem)] w-full max-w-4xl flex-col gap-6">
        <Panel className="space-y-3">
          <StepIndicator currentStep={3} />
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-[0.72rem] font-semibold uppercase tracking-[0.34em] text-hint">
                {step === 1 ? "Шаг 3 · дата" : "Шаг 3 · время"}
              </p>
              <PageTitle className="mt-2 text-[clamp(2.5rem,8vw,5.2rem)] font-semibold leading-[0.92]">
                {step === 1 ? "Выберите дату" : "Выберите время"}
              </PageTitle>
            </div>
            <div className="text-right">
              <p className="text-[0.7rem] font-semibold uppercase tracking-[0.24em] text-hint">
                {selectedDateLabel ? "Выбрано" : "Дата не выбрана"}
              </p>
              {selectedDateLabel && (
                <p className="mt-1 text-sm capitalize">{selectedDateLabel}</p>
              )}
            </div>
          </div>
          <p className="text-sm leading-6 text-[color:color-mix(in_srgb,var(--tg-theme-text-color)_76%,transparent)]">
            {service?.name} • {barber?.name}
          </p>
        </Panel>

        {error && (
          <Panel className="space-y-3" role="alert" aria-live="polite">
            <p className="text-sm text-red-300">{error}</p>
            <p className="text-xs tracking-[0.18em] uppercase text-hint">
              Используются часы по умолчанию {DEFAULT_SETTINGS.work_start}−{DEFAULT_SETTINGS.work_end}
            </p>
            <BackLink
              onClick={() => {
                setError(null);
                setLoading(true);
                fetchSettings()
                  .then((s) => {
                    settingsCache = s;
                    setSettings(s);
                    setError(null);
                  })
                  .catch((e) => setError(e?.message ?? "Ошибка загрузки"))
                  .finally(() => setLoading(false));
              }}
              className="text-sm font-semibold uppercase tracking-[0.14em]"
            >
              Повторить загрузку
            </BackLink>
          </Panel>
        )}

        {step === 1 ? (
          <Panel className="space-y-6">
            <div>
              <p className="text-[0.72rem] font-semibold uppercase tracking-[0.3em] text-hint">
                Дата
              </p>
              <p className="mt-3 text-sm leading-6 text-[color:color-mix(in_srgb,var(--tg-theme-text-color)_72%,transparent)]">
                Сначала выберите день записи. После этого откроется экран чистого выбора времени.
              </p>
            </div>
            <Calendar
              selected={selectedDate}
              onSelect={handleDateSelect}
              minDate={startOfDay(new Date())}
            />
            {selectedDate && (
              <div className="pt-6 flex justify-center">
                <button
                  onClick={() => {
                    hapticLight();
                    setStep(2);
                  }}
                  className={actionButtonClass}
                >
                  Выбрать время
                </button>
              </div>
            )}
          </Panel>
        ) : (
          <Panel className="space-y-6">
            <div className="flex items-center justify-between gap-4">
              <BackLink
                onClick={() => {
                  hapticLight();
                  setStep(1);
                }}
                className="text-xs font-semibold uppercase tracking-[0.24em]"
              >
                ← К дате
              </BackLink>
              {selectedTimeLabel && (
                <div className="glass-panel rounded-full px-4 py-2">
                  <p className="text-[0.65rem] font-semibold uppercase tracking-[0.28em] text-hint">
                    Время
                  </p>
                  <p className="font-time-display mt-1 text-sm tracking-[0.18em] text-[var(--time-soft-gold)]">
                    {selectedTimeLabel}
                  </p>
                </div>
              )}
            </div>
            <div className="space-y-2">
              <p className="text-[0.72rem] font-semibold uppercase tracking-[0.32em] text-hint text-center">
                Время
              </p>
              <TimePicker
                date={selectedDate!}
                workStart={effectiveSettings.work_start}
                workEnd={effectiveSettings.work_end}
                slotStepMinutes={effectiveSettings.slot_step_minutes}
                busySlots={busySlots}
                selected={dateTime}
                onSelect={handleTimeSelect}
              />
            </div>
            <div className="pt-2 flex flex-col items-center gap-2">
              <p className="text-[0.68rem] font-semibold uppercase tracking-[0.22em] text-hint text-center">
                {isTimeBusy
                  ? "Выберите свободный слот"
                  : dateTime
                    ? "Перейти к подтверждению"
                    : "Прокрутите wheel picker"}
              </p>
              <button onClick={handleNext} disabled={!dateTime || isTimeBusy} className={actionButtonClass}>
                Далее
              </button>
            </div>
          </Panel>
        )}
      </div>
    </Page>
  );
}
