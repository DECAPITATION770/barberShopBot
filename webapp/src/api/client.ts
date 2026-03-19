const API_BASE = import.meta.env.VITE_API_URL || "/api";

/** Заголовок обходит ngrok "Visit Site" — иначе WebView Telegram может не загрузить API */
const NGrokHeaders: HeadersInit = {
  "ngrok-skip-browser-warning": "1",
};

const DEBUG_API = import.meta.env.DEV;

const USER_FRIENDLY_ERROR = "Что-то пошло не так. Попробуйте позже.";

async function apiFetch(url: string, init?: RequestInit): Promise<Response> {
  const fullUrl = url.startsWith("http") ? url : `${window.location.origin}${url}`;
  if (DEBUG_API) {
    console.debug("[API] Request:", init?.method ?? "GET", fullUrl);
  }
  const res = await fetch(url, {
    ...init,
    headers: { ...NGrokHeaders, ...init?.headers },
  });
  if (DEBUG_API) {
    console.debug("[API] Response:", res.status, res.ok ? "OK" : res.statusText, fullUrl);
  }
  return res;
}

function toUserFriendlyError(e: unknown): Error {
  if (e instanceof Error && e.name === "ActiveBookingError") return e;
  return new Error(USER_FRIENDLY_ERROR);
}

export interface Barber {
  id: number;
  name: string;
  photo_file_id: string | null;
}

export interface Service {
  id: number;
  name: string;
  duration_minutes: number;
  price: number | null;
}

export interface Settings {
  work_start: string;
  work_end: string;
  slot_step_minutes: number;
}

export interface MyBooking {
  id: number;
  employee_id: number;
  employee_name: string;
  service_id: number;
  service_name: string;
  datetime: string;
  client_name: string;
  client_phone: string;
}

export class ActiveBookingError extends Error {
  bookingId: number;
  constructor(message: string, bookingId: number) {
    super(message);
    this.name = "ActiveBookingError";
    this.bookingId = bookingId;
  }
}

export async function fetchBarbers(): Promise<Barber[]> {
  try {
    const res = await apiFetch(`${API_BASE}/barbers`);
    if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
    return res.json();
  } catch (e) {
    throw toUserFriendlyError(e);
  }
}

export async function fetchBarberServices(barberId: number): Promise<Service[]> {
  try {
    const res = await apiFetch(`${API_BASE}/barbers/${barberId}/services`);
    if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
    return res.json();
  } catch (e) {
    throw toUserFriendlyError(e);
  }
}

export async function fetchSettings(): Promise<Settings> {
  try {
    const res = await apiFetch(`${API_BASE}/settings`);
    if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
    return res.json();
  } catch (e) {
    throw toUserFriendlyError(e);
  }
}

export function getBarberPhotoUrl(barberId: number): string {
  const base = API_BASE.startsWith("http") ? API_BASE : `${window.location.origin}${API_BASE}`;
  return `${base.replace(/\/$/, "")}/barbers/${barberId}/photo`;
}

export async function fetchMyBooking(telegramId: number): Promise<MyBooking | null> {
  try {
    const res = await apiFetch(`${API_BASE}/bookings/my?telegram_id=${telegramId}`);
    if (res.status === 404) return null;
    if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
    return res.json();
  } catch (e) {
    throw toUserFriendlyError(e);
  }
}

export async function cancelBooking(
  bookingId: number,
  telegramId: number
): Promise<void> {
  try {
    const res = await apiFetch(
      `${API_BASE}/bookings/${bookingId}/cancel?telegram_id=${telegramId}`,
      { method: "POST" }
    );
    if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
  } catch (e) {
    throw toUserFriendlyError(e);
  }
}

export async function fetchBusySlots(
  employeeId: number,
  date: string
): Promise<string[]> {
  try {
    const res = await apiFetch(
      `${API_BASE}/bookings/slots?employee_id=${employeeId}&date=${date}`
    );
    if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
    const data = await res.json();
    return data.busy_slots || [];
  } catch (e) {
    throw toUserFriendlyError(e);
  }
}

export interface Product {
  id: number;
  name: string;
  description: string | null;
  price: number;
  characteristics: Record<string, string>;
  is_active: boolean;
  photos: { id: number; file_id: string; sort_order: number }[];
}

function getInitDataHeader(): HeadersInit {
  const initData = window.Telegram?.WebApp?.initData;
  if (!initData) return {};
  return { "X-Telegram-Init-Data": initData };
}

export async function fetchProducts(activeOnly = true): Promise<Product[]> {
  const res = await apiFetch(
    `${API_BASE}/products${activeOnly ? "?active_only=true" : ""}`
  );
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
  return res.json();
}

export function getProductPhotoUrl(productId: number, photoId: number): string {
  const base = API_BASE.startsWith("http") ? API_BASE : `${window.location.origin}${API_BASE}`;
  return `${base.replace(/\/$/, "")}/products/${productId}/photos/${photoId}`;
}

export async function fetchProduct(id: number): Promise<Product | null> {
  const res = await apiFetch(`${API_BASE}/products/${id}`);
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
  return res.json();
}

export async function createProduct(data: {
  name: string;
  description?: string;
  price: number;
  characteristics?: Record<string, string>;
  is_active?: boolean;
}): Promise<{ id: number; success: boolean }> {
  const res = await apiFetch(`${API_BASE}/products`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...getInitDataHeader(),
    },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
  return res.json();
}

export async function updateProduct(
  id: number,
  data: Partial<{
    name: string;
    description: string;
    price: number;
    characteristics: Record<string, string>;
    is_active: boolean;
  }>
): Promise<void> {
  const res = await apiFetch(`${API_BASE}/products/${id}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      ...getInitDataHeader(),
    },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
}

export async function deleteProduct(id: number): Promise<void> {
  const res = await apiFetch(`${API_BASE}/products/${id}`, {
    method: "DELETE",
    headers: getInitDataHeader(),
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
}

export async function addProductPhoto(
  productId: number,
  fileId: string,
  sortOrder = 0
): Promise<{ id: number }> {
  const res = await apiFetch(`${API_BASE}/products/${productId}/photos`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...getInitDataHeader(),
    },
    body: JSON.stringify({ file_id: fileId, sort_order: sortOrder }),
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
  return res.json();
}

export interface AdminBooking {
  id: number;
  datetime: string;
  employee_id: number;
  employee_name: string;
  service_id: number;
  service_name: string;
  service_price: number | null;
  client_name: string;
  client_phone: string;
  client_telegram_id: number | null;
}

export async function fetchAdminBookings(): Promise<AdminBooking[]> {
  const res = await apiFetch(`${API_BASE}/bookings/admin`, {
    headers: getInitDataHeader(),
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
  return res.json();
}

export async function adminCancelBooking(bookingId: number): Promise<void> {
  const res = await apiFetch(`${API_BASE}/bookings/admin/${bookingId}/cancel`, {
    method: "POST",
    headers: getInitDataHeader(),
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
}

export async function checkManagerAccess(): Promise<boolean> {
  try {
    const res = await apiFetch(`${API_BASE}/products/manager-check`, {
      headers: getInitDataHeader(),
    });
    return res.ok;
  } catch {
    return false;
  }
}

export async function uploadProductPhoto(file: File): Promise<string> {
  const formData = new FormData();
  formData.append("file", file);
  const url = `${API_BASE.replace(/\/$/, "")}/products/upload-photo`;
  const res = await fetch(url, {
    method: "POST",
    headers: { ...NGrokHeaders, ...getInitDataHeader() },
    body: formData,
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
  const data = await res.json();
  return data.file_id;
}

export async function patchProduct(
  id: number,
  data: Partial<{ name: string; description: string; price: number; characteristics: Record<string, string>; is_active: boolean }>
): Promise<void> {
  const res = await apiFetch(`${API_BASE}/products/${id}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      ...getInitDataHeader(),
    },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
}

export async function reorderProductPhotos(productId: number, photoIds: number[]): Promise<void> {
  const res = await apiFetch(`${API_BASE}/products/${productId}/photos/reorder`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      ...getInitDataHeader(),
    },
    body: JSON.stringify({ photo_ids: photoIds }),
  });
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
}

export async function deleteProductPhoto(
  productId: number,
  photoId: number
): Promise<void> {
  const res = await apiFetch(
    `${API_BASE}/products/${productId}/photos/${photoId}`,
    {
      method: "DELETE",
      headers: getInitDataHeader(),
    }
  );
  if (!res.ok) throw new Error(USER_FRIENDLY_ERROR);
}

export async function createBooking(data: {
  employee_id: number;
  service_id: number;
  client_name: string;
  client_phone: string;
  client_telegram_id?: number;
  datetime: string;
}): Promise<{ booking_id: number; success: boolean }> {
  const res = await apiFetch(`${API_BASE}/bookings`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  try {
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      if (body?.error === "active_booking_exists" && body?.booking_id != null) {
        throw new ActiveBookingError(
          body.detail || "У вас уже есть активная запись.",
          body.booking_id
        );
      }
      throw new Error(USER_FRIENDLY_ERROR);
    }
    return res.json();
  } catch (e) {
    if (e instanceof ActiveBookingError) throw e;
    throw toUserFriendlyError(e);
  }
}
