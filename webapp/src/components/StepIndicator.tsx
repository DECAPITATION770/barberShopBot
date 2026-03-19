const STEPS = [
  { label: "Мастер", short: "М", icon: "✂" },
  { label: "Услуга", short: "У", icon: "📋" },
  { label: "Время", short: "В", icon: "🕐" },
  { label: "Готово", short: "Г", icon: "✓" },
] as const;

interface StepIndicatorProps {
  currentStep: number;
}

export function StepIndicator({ currentStep }: StepIndicatorProps) {
  return (
    <div className="flex items-center justify-center gap-1 mb-6">
      {STEPS.map(({ label, short, icon }, i) => {
        const step = i + 1;
        const active = step === currentStep;
        const done = step < currentStep;
        return (
          <div key={label} className="flex items-center">
            <div className="flex flex-col items-center">
              <div
                className={`w-9 h-9 rounded-full flex items-center justify-center text-sm font-medium transition-all duration-200 min-w-[36px] ${
                  active ? "btn-accent" : done ? "card-theme opacity-80" : "card-theme text-hint"
                }`}
                aria-current={active ? "step" : undefined}
              >
                {done ? "✓" : <span className="sm:hidden">{icon}</span>}
                {done ? "" : <span className="hidden sm:inline">{step}</span>}
              </div>
              <span className={`text-xs mt-1 sm:block ${active ? "" : "text-hint"} hidden sm:block`}>
                {label}
              </span>
              <span className={`text-[10px] mt-0.5 sm:hidden ${active ? "font-medium" : "text-hint"}`}>
                {short}
              </span>
            </div>
            {i < STEPS.length - 1 && (
              <div
                className={`w-4 sm:w-6 h-0.5 mx-0.5 flex-shrink-0 ${done ? "bg-[var(--tg-theme-accent)] opacity-60" : "card-theme"}`}
              />
            )}
          </div>
        );
      })}
    </div>
  );
}
