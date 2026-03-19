import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchBarberServices, type Service } from "../api/client";
import { useBookingStore } from "../stores/booking";
import { StepIndicator } from "../components/StepIndicator";
import { hapticLight } from "../lib/telegram";
import { useBackButton } from "../hooks/useBackButton";
import { BackLink, Button, Page, PageTitle, Panel, Section } from "../components/ui";

export function ServiceSelect() {
  const navigate = useNavigate();
  const { barber, service, setService } = useBookingStore();
  const [services, setServices] = useState<Service[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadServices = useCallback(() => {
    if (!barber) return;
    setLoading(true);
    setError(null);
    fetchBarberServices(barber.id)
      .then(setServices)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [barber]);

  useEffect(() => {
    if (!barber) {
      navigate("/");
      return;
    }
    // eslint-disable-next-line react-hooks/set-state-in-effect -- initial load for selected barber
    loadServices();
  }, [barber, loadServices, navigate]);

  useBackButton(() => navigate("/"));

  const handleSelect = (s: Service) => {
    hapticLight();
    setService(s);
    navigate("/time");
  };

  if (loading) {
    return (
      <Page className="p-4 flex flex-col gap-6">
        <Panel className="space-y-4">
          <div>
            <StepIndicator currentStep={2} />
            <PageTitle className="mt-2 text-3xl">Выберите услугу</PageTitle>
          </div>
          <p className="text-sm text-hint uppercase tracking-[0.28em]">Загрузка</p>
        </Panel>
        <Section className="space-y-3">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-20 rounded-2xl skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]" />
          ))}
        </Section>
      </Page>
    );
  }

  if (error) {
    return (
      <Page className="p-4 flex flex-col gap-4">
        <Panel className="space-y-3" role="alert" aria-live="polite">
          <PageTitle className="text-2xl">Ошибка загрузки услуг</PageTitle>
          <p className="text-hint">Проверьте соединение и повторите попытку.</p>
          <Button onClick={loadServices} className="w-full">
            Повторить
          </Button>
        </Panel>
      </Page>
    );
  }

  if (services.length === 0) {
    return (
      <Page className="p-4 flex flex-col gap-4">
        <Panel className="text-center space-y-3">
          <span className="text-5xl opacity-60">📋</span>
          <PageTitle className="text-xl">Нет доступных услуг</PageTitle>
          <p className="text-hint">У этого мастера пока нет услуг. Выберите другого.</p>
          <BackLink onClick={() => navigate("/")}>← Выбрать другого мастера</BackLink>
        </Panel>
      </Page>
    );
  }

  return (
    <Page className="p-4 flex flex-col gap-6">
      <Panel className="space-y-4">
        <div>
          <StepIndicator currentStep={2} />
          <PageTitle className="mt-2 text-3xl">Выберите услугу</PageTitle>
        </div>
        <BackLink onClick={() => navigate("/")} className="text-sm tracking-[0.24em]">
          ← Назад
        </BackLink>
        <p className="text-hint text-sm">Барбер: {barber?.name}</p>
      </Panel>
      <Section className="space-y-3">
        {services.map((s) => (
          <button
            key={s.id}
            onClick={() => handleSelect(s)}
            className={`w-full p-4 rounded-2xl text-left transition-all duration-200 bg-[var(--tg-theme-secondary-bg-color)] border border-[var(--tg-theme-hint-color)]/20 shadow-glow hover:ring-2 hover:ring-[var(--tg-theme-accent)]/50 ${
              service?.id === s.id
                ? "ring-2 ring-[var(--tg-theme-accent)] ring-offset-2 ring-offset-[var(--tg-theme-bg-color)]"
                : ""
            }`}
            aria-label={`Выбрать услугу ${s.name}`}
            aria-pressed={service?.id === s.id}
          >
            <div className="font-medium text-lg">{s.name}</div>
            <div className="text-sm text-hint mt-0.5 flex items-center gap-2">
              <span>{s.duration_minutes} мин</span>
              {s.price != null && (
                <span className="font-semibold text-[var(--tg-theme-button-color)]">
                  {s.price.toLocaleString("uz-UZ")} сум
                </span>
              )}
            </div>
          </button>
        ))}
      </Section>
    </Page>
  );
}
