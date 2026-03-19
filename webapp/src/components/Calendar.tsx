import { useState } from "react";
import { format, addDays, isSameDay, isToday, startOfDay } from "date-fns";
import { ru } from "date-fns/locale";

interface CalendarProps {
  selected: Date | null;
  onSelect: (d: Date) => void;
  minDate?: Date;
}

const DAYS_PER_VIEW = 14;

export function Calendar({
  selected,
  onSelect,
  minDate = startOfDay(new Date()),
}: CalendarProps) {
  const [viewStart, setViewStart] = useState(() => startOfDay(minDate));

  const days: Date[] = [];
  for (let i = 0; i < DAYS_PER_VIEW; i++) {
    days.push(addDays(viewStart, i));
  }

  const viewMonth = viewStart.getMonth();
  const viewYear = viewStart.getFullYear();
  const monthLabel = format(new Date(viewYear, viewMonth), "LLLL yyyy", { locale: ru });

  const canPrev = viewStart.getTime() > minDate.getTime();
  const goPrev = () => {
    const newStart = addDays(viewStart, -DAYS_PER_VIEW);
    setViewStart(newStart < minDate ? minDate : newStart);
  };

  const goNext = () => {
    setViewStart(addDays(viewStart, DAYS_PER_VIEW));
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-3">
        <button
          type="button"
          onClick={goPrev}
          disabled={!canPrev}
          className="p-2 rounded-lg text-hint disabled:opacity-40 disabled:cursor-not-allowed touch-manipulation min-w-[44px] min-h-[44px] flex items-center justify-center"
          aria-label="Предыдущий период"
        >
          ←
        </button>
        <span className="text-sm font-medium" style={{ color: "var(--tg-theme-text-color)" }}>
          {monthLabel}
        </span>
        <button
          type="button"
          onClick={goNext}
          className="p-2 rounded-lg text-hint touch-manipulation min-w-[44px] min-h-[44px] flex items-center justify-center"
          aria-label="Следующий период"
        >
          →
        </button>
      </div>
      <div className="grid grid-cols-4 gap-2">
        {days.map((d) => {
          const active = selected && isSameDay(selected, d);
          const today = isToday(d);
          const isWeekend = d.getDay() === 0 || d.getDay() === 6;
          const isPast = d.getTime() < minDate.getTime();
          return (
            <button
              key={d.toISOString()}
              onClick={() => !isPast && onSelect(d)}
              disabled={isPast}
              className={`py-3 px-2 rounded-lg text-sm font-medium transition-all duration-200 touch-manipulation min-h-[44px] card-theme card-theme-hover ${
                active ? "btn-accent" : today ? "ring-1 ring-[var(--tg-theme-accent)]" : ""
              } ${isPast ? "opacity-40 cursor-not-allowed" : ""} ${isWeekend && !active ? "opacity-90" : ""}`}
              aria-label={format(d, "d MMMM, EEEE", { locale: ru })}
            >
              <div className="text-xs opacity-80">{format(d, "EEE", { locale: ru })}</div>
              <div className="text-lg font-semibold">{format(d, "d")}</div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
