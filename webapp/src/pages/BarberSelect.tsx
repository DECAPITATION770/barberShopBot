import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchBarbers, fetchMyBooking, getBarberPhotoUrl, type Barber } from "../api/client";
import { useBookingStore } from "../stores/booking";
import { StepIndicator } from "../components/StepIndicator";
import { getTelegramUser, hapticLight, hideBackButton } from "../lib/telegram";
import {
  Badge,
  BackLink,
  Button,
  Page,
  PageTitle,
  Panel,
  Section,
} from "../components/ui";

function BarberCard({
  barber,
  isSelected,
  onSelect,
}: {
  barber: Barber;
  isSelected: boolean;
  onSelect: () => void;
}) {
  const [imgFailed, setImgFailed] = useState(false);
  const showImg = barber.photo_file_id && !imgFailed;
  return (
    <button
      type="button"
      onClick={onSelect}
      className={`h-full w-full rounded-2xl overflow-hidden transition-all duration-200 touch-manipulation text-left flex flex-col bg-[var(--tg-theme-secondary-bg-color)] border border-[var(--tg-theme-hint-color)]/20 shadow-glow hover:ring-2 hover:ring-[var(--tg-theme-accent)]/50 ${
        isSelected ? "ring-2 ring-[var(--tg-theme-accent)] ring-offset-2 ring-offset-[var(--tg-theme-bg-color)]" : ""
      }`}
      aria-label={`Выбрать барбера ${barber.name}`}
      aria-pressed={isSelected}
    >
      <div className="relative aspect-[4/5] w-full min-h-[140px] flex-shrink-0 flex items-center justify-center overflow-hidden bg-[var(--tg-theme-bg-color)]">
        {showImg ? (
          <>
            <img
              src={getBarberPhotoUrl(barber.id)}
              alt={barber.name}
              className="w-full h-full object-cover"
              loading="lazy"
              onError={() => setImgFailed(true)}
            />
            {isSelected && (
              <span className="absolute top-2 right-2 w-7 h-7 rounded-full flex items-center justify-center bg-[var(--tg-theme-accent)] text-white text-sm">
                ✓
              </span>
            )}
          </>
        ) : (
          <span
            className="w-20 h-20 rounded-2xl flex items-center justify-center text-3xl font-bold shadow-inner"
            style={{
              background: `linear-gradient(135deg, var(--tg-theme-accent) 0%, color-mix(in srgb, var(--tg-theme-accent) 70%, var(--tg-theme-secondary-bg-color)) 100%)`,
              color: "var(--tg-theme-button-text-color, #050309)",
            }}
          >
            {barber.name[0]}
          </span>
        )}
      </div>
      <div className="p-3 flex flex-col justify-center flex-shrink-0 min-h-[52px]">
        <span className="font-semibold text-[var(--tg-theme-text-color)] line-clamp-2">
          {barber.name}
        </span>
      </div>
    </button>
  );
}

export function BarberSelect() {
  const navigate = useNavigate();
  const { barber, setBarber } = useBookingStore();
  const [barbers, setBarbers] = useState<Barber[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [checkingExisting, setCheckingExisting] = useState(true);

  const loadBarbers = () => {
    setLoading(true);
    setError(null);
    fetchBarbers()
      .then(setBarbers)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    const tgUser = getTelegramUser();
    if (!tgUser?.id) {
      // eslint-disable-next-line react-hooks/set-state-in-effect -- controlled bootstrap for first load
      setCheckingExisting(false);
      loadBarbers();
      return;
    }
    fetchMyBooking(tgUser.id)
      .then((myBooking) => {
        setCheckingExisting(false);
        if (myBooking) {
          navigate("/existing-booking", { replace: true });
        } else {
          loadBarbers();
        }
      })
      .catch(() => {
        setCheckingExisting(false);
        loadBarbers();
      });
  }, [navigate]);

  useEffect(() => {
    hideBackButton();
    return () => hideBackButton();
  }, []);

  const handleSelect = (b: Barber) => {
    hapticLight();
    setBarber(b);
    navigate("/service");
  };

  if (checkingExisting || loading) {
    return (
      <Page className="p-4 flex flex-col gap-6">
        <Panel className="space-y-3">
          <StepIndicator currentStep={1} />
          <div>
            <PageTitle className="text-3xl">Выберите барбера</PageTitle>
            <p className="text-sm text-hint flex items-center gap-2 uppercase tracking-[0.28em]">
              Загрузка
            </p>
          </div>
          <Badge tone="muted">Скоро</Badge>
        </Panel>
        <Section className="grid grid-cols-2 gap-4 items-stretch">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="rounded-2xl aspect-[4/5] min-h-[140px] skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]" />
          ))}
        </Section>
      </Page>
    );
  }

  if (error) {
    return (
      <Page className="p-4 flex flex-col gap-5">
        <Panel className="space-y-3" role="alert" aria-live="polite">
          <PageTitle className="text-2xl">Не удалось загрузить мастеров</PageTitle>
          <p className="text-hint">Проверьте подключение к интернету и попробуйте снова.</p>
          <Button onClick={loadBarbers} className="w-full">
            Повторить
          </Button>
        </Panel>
      </Page>
    );
  }

  if (barbers.length === 0) {
    return (
      <Page className="p-4 flex flex-col gap-4">
        <Panel className="text-center space-y-3">
          <span className="text-5xl opacity-60">✂</span>
          <PageTitle className="text-xl">Нет доступных мастеров</PageTitle>
          <p className="text-hint">Запись временно недоступна. Попробуйте позже.</p>
          <BackLink onClick={loadBarbers}>Обновить</BackLink>
        </Panel>
      </Page>
    );
  }

  return (
    <Page className="p-4 flex flex-col gap-6">
      <Panel className="space-y-4">
        <StepIndicator currentStep={1} />
        <div>
          <PageTitle className="text-3xl">Выберите барбера</PageTitle>
          <p className="text-sm text-hint mt-1">Прокрутите список и выберите мастера.</p>
        </div>
      </Panel>
      <Section className="grid grid-cols-2 gap-4 items-stretch">
        {barbers.map((b) => (
          <BarberCard
            key={b.id}
            barber={b}
            isSelected={barber?.id === b.id}
            onSelect={() => handleSelect(b)}
          />
        ))}
      </Section>
    </Page>
  );
}
