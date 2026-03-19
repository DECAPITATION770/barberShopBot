import { useEffect } from "react";
import { showBackButton, hideBackButton } from "../lib/telegram";

/**
 * Единая точка управления Telegram BackButton.
 * При размонтировании автоматически скрывает кнопку и отписывается от handler.
 */
export function useBackButton(handler: () => void) {
  useEffect(() => {
    showBackButton(handler);
    return () => hideBackButton(handler);
  }, [handler]);
}
