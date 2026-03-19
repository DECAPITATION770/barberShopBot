import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { checkManagerAccess } from "../api/client";
import { Button, Page, Panel, PageTitle } from "./ui";
import { hapticLight } from "../lib/telegram";

export function RequireManager({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate();
  const [checked, setChecked] = useState(false);
  const [allowed, setAllowed] = useState(false);

  useEffect(() => {
    checkManagerAccess().then((ok) => {
      setAllowed(ok);
      setChecked(true);
    });
  }, []);

  if (!checked) {
    return (
      <Page className="p-4 flex items-center justify-center">
        <div className="animate-pulse text-[var(--tg-theme-hint-color)]">
          Проверка доступа...
        </div>
      </Page>
    );
  }

  if (!allowed) {
    return (
      <Page className="p-4 flex flex-col items-center justify-center min-h-screen">
        <Panel className="max-w-sm w-full p-6 text-center space-y-4">
          <PageTitle>Доступ запрещён</PageTitle>
          <p className="text-[var(--tg-theme-hint-color)]">
            Вы больше не являетесь менеджером. Обратитесь к администратору для восстановления доступа.
          </p>
          <Button
            className="w-full"
            onClick={() => {
              hapticLight();
              if (window.Telegram?.WebApp) {
                window.Telegram.WebApp.close();
              } else {
                navigate("/");
              }
            }}
          >
            Закрыть
          </Button>
        </Panel>
      </Page>
    );
  }

  return <>{children}</>;
}
