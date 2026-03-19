import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Barber, Service } from "../api/client";

export interface BookingState {
  barber: Barber | null;
  service: Service | null;
  dateTime: Date | null;
  clientName: string;
  clientPhone: string;
  _hasHydrated: boolean;
  setBarber: (b: Barber | null) => void;
  setService: (s: Service | null) => void;
  setDateTime: (d: Date | null) => void;
  setClientName: (n: string) => void;
  setClientPhone: (p: string) => void;
  setHydrated: (v: boolean) => void;
  reset: () => void;
}

export const useBookingStore = create<BookingState>()(
  persist(
    (set) => ({
      barber: null,
      service: null,
      dateTime: null,
      clientName: "",
      clientPhone: "",
      _hasHydrated: false,
      setBarber: (barber) => set({ barber }),
      setService: (service) => set({ service }),
      setDateTime: (dateTime) => set({ dateTime }),
      setClientName: (clientName) => set({ clientName }),
      setClientPhone: (clientPhone) => set({ clientPhone }),
      setHydrated: (v) => set({ _hasHydrated: v }),
      reset: () =>
        set({
          barber: null,
          service: null,
          dateTime: null,
          clientName: "",
          clientPhone: "",
        }),
    }),
    {
      name: "booking-storage",
      merge: (persisted, current) => {
        const p = persisted as Record<string, unknown> | null | undefined;
        const c = current as BookingState;
        return {
          ...c,
          ...p,
          barber: p?.barber != null ? p.barber : c.barber,
          service: p?.service != null ? p.service : c.service,
        } as BookingState;
      },
      partialize: (state) => ({
        barber: state.barber,
        service: state.service,
        dateTime: state.dateTime,
        clientName: state.clientName,
        clientPhone: state.clientPhone,
      }),
      storage: {
        getItem: (name) => {
          const str = sessionStorage.getItem(name);
          if (!str) return null;
          const parsed = JSON.parse(str);
          if (parsed?.state?.dateTime && typeof parsed.state.dateTime === "string") {
            parsed.state.dateTime = new Date(parsed.state.dateTime);
          }
          return parsed;
        },
        setItem: (name, value) => sessionStorage.setItem(name, JSON.stringify(value)),
        removeItem: (name) => sessionStorage.removeItem(name),
      },
      onRehydrateStorage: () => () => {
        useBookingStore.getState().setHydrated(true);
      },
    }
  )
);
