import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { format, parseISO, isToday, isThisWeek } from "date-fns";
import { ru } from "date-fns/locale";
import {
  fetchAdminBookings,
  adminCancelBooking,
  type AdminBooking,
} from "../api/client";
import {
  BackLink,
  Button,
  Page,
  PageTitle,
  Panel,
  Badge,
} from "../components/ui";
import { hapticLight } from "../lib/telegram";

type FilterPeriod = "all" | "today" | "week";

function BookingCard({
  booking,
  expanded,
  onToggle,
  onCancel,
  cancelLoading,
}: {
  booking: AdminBooking;
  expanded: boolean;
  onToggle: () => void;
  onCancel: () => void;
  cancelLoading: boolean;
}) {
  const dt = parseISO(booking.datetime);
  const isPast = dt < new Date();

  return (
    <Panel
      className={`rounded-2xl overflow-hidden transition-all ${
        expanded ? "ring-2 ring-[var(--tg-theme-accent)]/50" : ""
      }`}
    >
      <button
        type="button"
        onClick={onToggle}
        className="w-full text-left p-4"
      >
        <div className="flex justify-between items-start gap-2">
          <div>
            <div className="font-semibold text-[var(--tg-theme-text-color)]">
              {format(dt, "d MMM, HH:mm", { locale: ru })}
            </div>
            <div className="text-sm text-[var(--tg-theme-hint-color)] mt-0.5">
              {booking.employee_name} · {booking.service_name}
              {booking.service_price != null && (
                <span className="ml-1">
                  · {booking.service_price.toLocaleString("uz-UZ")} сум
                </span>
              )}
            </div>
            <div className="text-[var(--tg-theme-text-color)] mt-1">
              {booking.client_name}
            </div>
          </div>
          {isPast && (
            <Badge tone="muted" className="shrink-0 text-xs">
              Прошло
            </Badge>
          )}
        </div>
      </button>
      {expanded && (
        <div className="px-4 pb-4 pt-0 border-t border-[var(--tg-theme-hint-color)]/20 mt-2 pt-3 space-y-2">
          <div className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 text-sm">
            <span className="text-[var(--tg-theme-hint-color)]">Клиент:</span>
            <span>{booking.client_name}</span>
            <span className="text-[var(--tg-theme-hint-color)]">Телефон:</span>
            <a
              href={`tel:${booking.client_phone}`}
              className="text-[var(--tg-theme-link-color)]"
            >
              {booking.client_phone}
            </a>
            <span className="text-[var(--tg-theme-hint-color)]">Мастер:</span>
            <span>{booking.employee_name}</span>
            <span className="text-[var(--tg-theme-hint-color)]">Услуга:</span>
            <span>
              {booking.service_name}
              {booking.service_price != null &&
                ` (${booking.service_price.toLocaleString("uz-UZ")} сум)`}
            </span>
            <span className="text-[var(--tg-theme-hint-color)]">Дата:</span>
            <span>{format(dt, "d MMMM yyyy, HH:mm", { locale: ru })}</span>
            {booking.client_telegram_id && (
              <>
                <span className="text-[var(--tg-theme-hint-color)]">TG ID:</span>
                <span>{booking.client_telegram_id}</span>
              </>
            )}
          </div>
          {!isPast && (
            <Button
              tone="secondary"
              className="w-full mt-2 text-red-400 hover:text-red-300 border-red-500/30"
              onClick={(e) => {
                e.stopPropagation();
                hapticLight();
                onCancel();
              }}
              disabled={cancelLoading}
            >
              {cancelLoading ? "Отмена..." : "Отменить запись"}
            </Button>
          )}
        </div>
      )}
    </Panel>
  );
}

export function AdminBookings() {
  const navigate = useNavigate();
  const [bookings, setBookings] = useState<AdminBooking[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filterPeriod, setFilterPeriod] = useState<FilterPeriod>("week");
  const [search, setSearch] = useState("");
  const [filterEmployee, setFilterEmployee] = useState<string>("all");
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [cancelLoading, setCancelLoading] = useState<number | null>(null);

  const loadBookings = () => {
    setLoading(true);
    setError(null);
    fetchAdminBookings()
      .then(setBookings)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadBookings();
  }, []);

  const employees = Array.from(
    new Set(bookings.map((b) => b.employee_name))
  ).sort();

  const filtered = bookings.filter((b) => {
    const dt = parseISO(b.datetime);
    if (filterPeriod === "today" && !isToday(dt)) return false;
    if (filterPeriod === "week" && !isThisWeek(dt, { weekStartsOn: 1 }))
      return false;
    if (filterEmployee !== "all" && b.employee_name !== filterEmployee)
      return false;
    if (
      search.trim() &&
      !b.client_name.toLowerCase().includes(search.toLowerCase()) &&
      !b.client_phone.includes(search.trim())
    )
      return false;
    return true;
  });

  const todayCount = bookings.filter((b) =>
    isToday(parseISO(b.datetime))
  ).length;
  const weekCount = bookings.filter((b) =>
    isThisWeek(parseISO(b.datetime), { weekStartsOn: 1 })
  ).length;

  const handleCancel = async (id: number) => {
    setCancelLoading(id);
    try {
      await adminCancelBooking(id);
      hapticLight();
      setBookings((prev) => prev.filter((b) => b.id !== id));
      setExpandedId(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setCancelLoading(null);
    }
  };

  return (
    <Page className="p-4 pb-8">
      <div className="flex items-center justify-between gap-4 mb-4">
        <BackLink
          onClick={() => {
            hapticLight();
            navigate(-1);
          }}
        >
          ← Назад
        </BackLink>
        <PageTitle>Записи</PageTitle>
      </div>

      {error && (
        <Panel className="mb-4 p-3 text-red-400 text-sm" role="alert" aria-live="polite">{error}</Panel>
      )}

      {!loading && (
        <div className="mb-4 flex gap-2">
          <Badge className="shrink-0">
            Сегодня: {todayCount}
          </Badge>
          <Badge className="shrink-0">
            Неделя: {weekCount}
          </Badge>
        </div>
      )}

      {!loading && bookings.length > 0 && (
        <div className="mb-4 space-y-2">
          <div className="flex gap-2 overflow-x-auto pb-1">
            {(["week", "today", "all"] as const).map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => {
                  hapticLight();
                  setFilterPeriod(p);
                }}
                className={`shrink-0 px-3 py-1.5 rounded-lg text-sm font-medium ${
                  filterPeriod === p
                    ? "bg-[var(--tg-theme-accent)] text-[var(--tg-theme-button-text-color)]"
                    : "bg-[var(--tg-theme-secondary-bg-color)] text-[var(--tg-theme-hint-color)]"
                }`}
              >
                {p === "week" ? "Неделя" : p === "today" ? "Сегодня" : "Все"}
              </button>
            ))}
          </div>
          {employees.length > 1 && (
            <select
              value={filterEmployee}
              onChange={(e) => setFilterEmployee(e.target.value)}
              className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-secondary-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
            >
              <option value="all">Все мастера</option>
              {employees.map((name) => (
                <option key={name} value={name}>
                  {name}
                </option>
              ))}
            </select>
          )}
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Поиск по имени или телефону..."
            className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-secondary-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
          />
        </div>
      )}

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3, 4, 5].map((i) => (
            <div
              key={i}
              className="rounded-2xl h-24 animate-pulse bg-[var(--tg-theme-secondary-bg-color)]"
            />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <Panel className="p-6 text-center text-[var(--tg-theme-hint-color)]">
          {bookings.length === 0
            ? "Записей пока нет"
            : "Нет записей по выбранным фильтрам"}
        </Panel>
      ) : (
        <div className="space-y-3">
          {filtered.map((b) => (
            <BookingCard
              key={b.id}
              booking={b}
              expanded={expandedId === b.id}
              onToggle={() => {
                hapticLight();
                setExpandedId((prev) => (prev === b.id ? null : b.id));
              }}
              onCancel={() => handleCancel(b.id)}
              cancelLoading={cancelLoading === b.id}
            />
          ))}
        </div>
      )}

      {!loading && bookings.length > 0 && (
        <Button
          tone="secondary"
          className="w-full mt-4"
          onClick={() => {
            hapticLight();
            loadBookings();
          }}
        >
          Обновить
        </Button>
      )}
    </Page>
  );
}
