import { useMemo, useEffect, useState, useCallback } from "react";
import { setHours, setMinutes, startOfDay } from "date-fns";
import { WheelPicker, WheelPickerWrapper } from "@ncdai/react-wheel-picker";
import "@ncdai/react-wheel-picker/style.css";
import { hapticLight } from "../lib/telegram";

interface TimePickerProps {
  date: Date;
  workStart: string;
  workEnd: string;
  slotStepMinutes: number;
  busySlots: string[];
  onSelect: (dt: Date) => void;
  selected: Date | null;
}

function parseTime(s: string): { h: number; m: number } {
  const [h, m] = s.split(":").map(Number);
  return { h: h ?? 0, m: m ?? 0 };
}

const FALLBACK_START = { h: 9, m: 0 };
const FALLBACK_END = { h: 21, m: 0 };

function pad(n: number) {
  return n.toString().padStart(2, "0");
}

function generateHours(workStart: string, workEnd: string): string[] {
  const parsedStart = parseTime(workStart);
  const parsedEnd = parseTime(workEnd);
  const isValid =
    parsedEnd.h > parsedStart.h ||
    (parsedEnd.h === parsedStart.h && parsedEnd.m > parsedStart.m);
  const start = isValid ? parsedStart.h : FALLBACK_START.h;
  const end = isValid ? parsedEnd.h : FALLBACK_END.h;
  const hours: string[] = [];
  for (let h = start; h < end; h++) {
    hours.push(pad(h));
  }
  return hours.length > 0 ? hours : [pad(FALLBACK_START.h)];
}

function generateMinutes(slotStepMinutes: number): string[] {
  const step = Math.min(60, Math.max(1, slotStepMinutes));
  const mins: string[] = [];
  for (let m = 0; m < 60; m += step) {
    mins.push(pad(m));
  }
  return mins;
}

function isSlotBusy(slot: Date, busySlots: string[]): boolean {
  const sh = slot.getHours();
  const sm = slot.getMinutes();
  return busySlots.some((s) => {
    const d = new Date(s);
    return d.getHours() === sh && d.getMinutes() === sm;
  });
}

export function TimePicker({
  date,
  workStart,
  workEnd,
  slotStepMinutes = 15,
  busySlots,
  onSelect,
  selected,
}: TimePickerProps) {
  const parsedStart = parseTime(workStart);
  const parsedEnd = parseTime(workEnd);
  const isValidRange =
    parsedEnd.h > parsedStart.h ||
    (parsedEnd.h === parsedStart.h && parsedEnd.m > parsedStart.m);

  const hours = useMemo(() => generateHours(workStart, workEnd), [workStart, workEnd]);
  const minutes = useMemo(
    () => generateMinutes(slotStepMinutes),
    [slotStepMinutes]
  );

  const hourOptions = useMemo(
    () => hours.map((h) => ({ value: h, label: h })),
    [hours]
  );
  const minuteOptions = useMemo(
    () => minutes.map((m) => ({ value: m, label: m })),
    [minutes]
  );

  const nearestMinute = useCallback(
    (m: number) => {
      const nums = minutes.map((x) => parseInt(x, 10));
      let best = nums[0];
      for (const n of nums) {
        if (Math.abs(n - m) < Math.abs(best - m)) best = n;
      }
      return pad(best);
    },
    [minutes]
  );

  const initialHour = selected
    ? (hours.includes(pad(selected.getHours())) ? pad(selected.getHours()) : hours[0])
    : hours[0] ?? pad(FALLBACK_START.h);
  const initialMinute = selected
    ? (minutes.includes(pad(selected.getMinutes())) ? pad(selected.getMinutes()) : nearestMinute(selected.getMinutes()))
    : minutes[0] ?? "00";

  const [hour, setHour] = useState(initialHour);
  const [minute, setMinute] = useState(initialMinute);

  useEffect(() => {
    const h = parseInt(hour, 10);
    const m = parseInt(minute, 10);
    const base = startOfDay(date);
    const dt = setMinutes(setHours(base, h), m);
    onSelect(dt);
  }, [hour, minute, date, onSelect]);

  const dt = useMemo(() => {
    const base = startOfDay(date);
    return setMinutes(setHours(base, parseInt(hour, 10)), parseInt(minute, 10));
  }, [date, hour, minute]);

  const busy = isSlotBusy(dt, busySlots);

  const handleHourChange = useCallback((v: string) => {
    hapticLight();
    setHour(v);
  }, []);

  const handleMinuteChange = useCallback((v: string) => {
    hapticLight();
    setMinute(v);
  }, []);

  const wheelClassNames = useMemo(
    () => ({
      optionItem:
        "font-time-display text-[var(--tg-theme-hint-color)] opacity-10 text-[clamp(1.2rem,4vw,1.7rem)] font-medium tracking-[0.18em] antialiased transition-all duration-300",
      highlightWrapper: "bg-transparent border-0 shadow-none",
      highlightItem:
        "font-time-display text-[var(--time-soft-gold)] text-[clamp(4rem,18vw,6.8rem)] leading-none font-bold tracking-[0.08em] antialiased",
    }),
    []
  );

  if (!isValidRange) {
    return (
      <div className="py-4 text-center">
        <p className="text-hint text-sm mb-2">Проверьте настройки часов работы</p>
        <p className="text-hint text-xs opacity-80">Время окончания должно быть позже начала</p>
      </div>
    );
  }

  return (
    <div
      className="time-picker-clean py-2"
      role="group"
      aria-label="Выберите время записи"
    >
      <div className="mx-auto flex min-h-[320px] w-full max-w-[680px] items-center justify-center overflow-hidden rounded-[36px] px-2 sm:px-6">
        <WheelPickerWrapper className="min-h-[320px] w-full items-center justify-center">
          <div className="flex flex-1 items-center justify-end">
            <WheelPicker
              options={hourOptions}
              value={hour}
              onValueChange={handleHourChange}
              infinite={false}
              visibleCount={5}
              optionItemHeight={72}
              classNames={wheelClassNames}
            />
          </div>
          <div className="flex w-[clamp(2.5rem,8vw,4rem)] items-center justify-center shrink-0">
            <span
              className="font-time-display text-[clamp(2rem,6vw,3rem)] font-light opacity-80"
              style={{
                color: "var(--time-soft-gold)",
              }}
            >
              :
            </span>
          </div>
          <div className="flex flex-1 items-center justify-start">
            <WheelPicker
              options={minuteOptions}
              value={minute}
              onValueChange={handleMinuteChange}
              infinite={false}
              visibleCount={5}
              optionItemHeight={72}
              classNames={wheelClassNames}
            />
          </div>
        </WheelPickerWrapper>
      </div>
      {busy && (
        <p className="mt-4 text-center text-sm tracking-[0.08em] text-[color:color-mix(in_srgb,#ff7b7b_85%,white_15%)]">
          Это время занято. Выберите другое.
        </p>
      )}
    </div>
  );
}
