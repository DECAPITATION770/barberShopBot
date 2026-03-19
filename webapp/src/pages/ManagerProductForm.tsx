import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  fetchProduct,
  createProduct,
  updateProduct,
  addProductPhoto,
  deleteProductPhoto,
  uploadProductPhoto,
  reorderProductPhotos,
  getProductPhotoUrl,
  type Product,
} from "../api/client";
import {
  BackLink,
  Button,
  Page,
  PageTitle,
  Panel,
  Section,
  FieldLabel,
} from "../components/ui";
import { hapticLight } from "../lib/telegram";
import { formatPriceInput } from "../lib/priceFormat";

const CHAR_PRESETS = ["Объём", "Цвет", "Материал", "Вес"];

function CharacteristicsEditor({
  value,
  onChange,
}: {
  value: Record<string, string>;
  onChange: (v: Record<string, string>) => void;
}) {
  const entries = Object.entries(value);
  const addRow = (preset?: string) => {
    let key = preset ?? `Ключ ${Object.keys(value).length + 1}`;
    if (key in value) {
      let n = 2;
      while (`${key} ${n}` in value) n++;
      key = `${key} ${n}`;
    }
    onChange({ ...value, [key]: "" });
  };
  const updateKey = (oldKey: string, newKey: string) => {
    const next = { ...value };
    delete next[oldKey];
    next[newKey] = value[oldKey];
    onChange(next);
  };
  const updateVal = (key: string, val: string) => {
    onChange({ ...value, [key]: val });
  };
  const remove = (key: string) => {
    const next = { ...value };
    delete next[key];
    onChange(next);
  };

  return (
    <div className="space-y-3">
      {entries.map(([k, v]) => (
        <div key={k} className="flex flex-col gap-2">
          <div className="flex gap-2 items-center">
            <input
              type="text"
              value={k}
              onChange={(e) => updateKey(k, e.target.value)}
              className="flex-1 min-w-0 rounded-lg px-3 py-2 bg-[var(--tg-theme-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
              placeholder="Ключ (напр. Объём)"
            />
            <button
              type="button"
              onClick={() => remove(k)}
              className="shrink-0 w-9 h-9 rounded-lg flex items-center justify-center text-red-400 hover:text-red-300 hover:bg-red-500/10"
              aria-label="Удалить"
            >
              ×
            </button>
          </div>
          <input
            type="text"
            value={v}
            onChange={(e) => updateVal(k, e.target.value)}
            className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
            placeholder="Значение (напр. 250 мл)"
          />
        </div>
      ))}
      <div className="flex flex-wrap gap-2">
        {CHAR_PRESETS.map((p) => (
          <Button key={p} type="button" tone="secondary" className="text-sm" onClick={() => addRow(p)}>
            + {p}
          </Button>
        ))}
        <Button type="button" tone="secondary" className="text-sm" onClick={() => addRow()}>
          + Свой ключ
        </Button>
      </div>
    </div>
  );
}

export function ManagerProductForm() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const isNew = id === "new";

  const [product, setProduct] = useState<Product | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [price, setPrice] = useState("");
  const [characteristics, setCharacteristics] = useState<Record<string, string>>({});
  const [isActive, setIsActive] = useState(true);
  const [pendingPhotos, setPendingPhotos] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [uploadingPhoto, setUploadingPhoto] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isNew) {
      setLoading(false);
      return;
    }
    const pid = parseInt(id!, 10);
    if (isNaN(pid)) {
      setLoading(false);
      return;
    }
    fetchProduct(pid)
      .then((p) => {
        if (p) {
          setProduct(p);
          setName(p.name);
          setDescription(p.description || "");
          setPrice(formatPriceInput(String(p.price)));
          setCharacteristics(p.characteristics || {});
          setIsActive(p.is_active);
        }
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [id, isNew]);

  const handleSave = async () => {
    const priceNum = parseInt(price.replace(/\s/g, ""), 10);
    if (!name.trim()) {
      setError("Введите название");
      return;
    }
    if (isNaN(priceNum) || priceNum < 0) {
      setError("Введите корректную цену");
      return;
    }
    setSaving(true);
    setError(null);
    try {
      if (isNew) {
        const res = await createProduct({
          name: name.trim(),
          description: description.trim() || undefined,
          price: priceNum,
          characteristics: Object.fromEntries(
            Object.entries(characteristics).filter(([, v]) => v.trim())
          ),
          is_active: isActive,
        });
        for (let i = 0; i < pendingPhotos.length; i++) {
          await addProductPhoto(res.id, pendingPhotos[i], i);
        }
        hapticLight();
        const tg = window.Telegram?.WebApp as { showPopup?: (p: { title: string; message: string }) => void };
        tg?.showPopup?.({ title: "Товар создан", message: "Товар успешно добавлен в каталог" });
        navigate(`/manager/product/${res.id}`, { replace: true });
      } else if (product) {
        await updateProduct(product.id, {
          name: name.trim(),
          description: description.trim() || undefined,
          price: priceNum,
          characteristics: Object.fromEntries(
            Object.entries(characteristics).filter(([, v]) => v.trim())
          ),
          is_active: isActive,
        });
        hapticLight();
        const tg = window.Telegram?.WebApp as { showPopup?: (p: { title: string; message: string }) => void };
        tg?.showPopup?.({ title: "Товар сохранён", message: "Изменения применены" });
        setProduct({
          ...product,
          name: name.trim(),
          description: description.trim() || null,
          price: priceNum,
          characteristics: Object.fromEntries(
            Object.entries(characteristics).filter(([, v]) => v.trim())
          ),
          is_active: isActive,
        });
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setSaving(false);
    }
  };

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    e.target.value = "";
    setUploadingPhoto(true);
    setError(null);
    try {
      const fileId = await uploadProductPhoto(file);
      hapticLight();
      if (isNew) {
        setPendingPhotos((prev) => [...prev, fileId]);
      } else if (product) {
        const res = await addProductPhoto(product.id, fileId, product.photos.length);
        setProduct({
          ...product,
          photos: [
            ...product.photos,
            { id: res.id, file_id: fileId, sort_order: product.photos.length },
          ],
        });
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка");
    } finally {
      setUploadingPhoto(false);
    }
  };

  const removePendingPhoto = (index: number) => {
    setPendingPhotos((prev) => prev.filter((_, i) => i !== index));
  };

  const handleMovePhoto = async (index: number, direction: "up" | "down") => {
    if (!product || product.photos.length < 2) return;
    const newOrder = [...product.photos];
    const swap = direction === "up" ? index - 1 : index + 1;
    if (swap < 0 || swap >= newOrder.length) return;
    [newOrder[index], newOrder[swap]] = [newOrder[swap], newOrder[index]];
    const photoIds = newOrder.map((p) => p.id);
    setSaving(true);
    try {
      await reorderProductPhotos(product.id, photoIds);
      hapticLight();
      setProduct({
        ...product,
        photos: newOrder.map((p, i) => ({ ...p, sort_order: i })),
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка");
    } finally {
      setSaving(false);
    }
  };

  const handleDeletePhoto = async (photoId: number) => {
    if (!product) return;
    setSaving(true);
    setError(null);
    try {
      await deleteProductPhoto(product.id, photoId);
      hapticLight();
      setProduct({
        ...product,
        photos: product.photos.filter((p) => p.id !== photoId),
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <Page className="p-4">
        <div className="flex items-center gap-4 mb-6">
          <div className="h-6 w-20 rounded skeleton-shimmer glass-panel" />
          <div className="h-8 w-40 rounded skeleton-shimmer glass-panel" />
        </div>
        <Panel className="space-y-4">
          <div className="h-10 rounded-lg skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]" />
          <div className="h-20 rounded-lg skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]" />
          <div className="h-10 rounded-lg skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]" />
          <div className="h-24 rounded-lg skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]" />
          <div className="h-12 rounded-xl skeleton-shimmer glass-panel" />
        </Panel>
      </Page>
    );
  }

  if (!isNew && error && !product) {
    const retry = () => {
      setError(null);
      setLoading(true);
      const pid = parseInt(id!, 10);
      if (!isNaN(pid)) {
        fetchProduct(pid)
          .then((p) => {
            if (p) {
              setProduct(p);
              setName(p.name);
              setDescription(p.description || "");
              setPrice(formatPriceInput(String(p.price)));
              setCharacteristics(p.characteristics || {});
              setIsActive(p.is_active);
            }
          })
          .catch((e) => setError(e.message))
          .finally(() => setLoading(false));
      } else {
        setLoading(false);
      }
    };
    return (
      <Page className="p-4">
        <BackLink onClick={() => navigate("/manager")}>← Назад</BackLink>
        <Panel className="mt-4 p-4 text-red-400" role="alert" aria-live="polite">{error}</Panel>
        <Button className="mt-4 w-full" onClick={retry}>
          Повторить
        </Button>
      </Page>
    );
  }

  return (
    <Page className="p-4 pb-8">
      <div className="flex items-center justify-between gap-4 mb-6">
        <BackLink
          onClick={() => {
            hapticLight();
            navigate("/manager");
          }}
        >
          ← Назад
        </BackLink>
        <div className="flex items-center gap-2">
          <PageTitle>{isNew ? "Новый товар" : "Редактирование"}</PageTitle>
          {!isNew && product && (
            <Button
              type="button"
              tone="secondary"
              className="text-sm py-1"
              onClick={() => {
                hapticLight();
                const base = window.location.origin + window.location.pathname;
                const url = `${base}#/catalog/product/${product.id}`;
                if (window.Telegram?.WebApp?.openLink) {
                  window.Telegram.WebApp.openLink(url);
                } else {
                  window.open(url, "_blank");
                }
              }}
            >
              Как в каталоге
            </Button>
          )}
        </div>
      </div>

      {error && (
        <Panel className="mb-4 p-3 text-red-400 text-sm" role="alert" aria-live="polite">{error}</Panel>
      )}

      <Panel className="space-y-4">
        <Section>
          <FieldLabel>Название</FieldLabel>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
            placeholder="Название товара"
          />
        </Section>
        <Section>
          <FieldLabel>Описание</FieldLabel>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={3}
            className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)] resize-none"
            placeholder="Описание"
          />
        </Section>
        <Section>
          <FieldLabel>Цена (сум)</FieldLabel>
          <input
            type="text"
            value={price}
            onChange={(e) => setPrice(formatPriceInput(e.target.value))}
            className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
            placeholder="0"
          />
        </Section>
        <Section>
          <FieldLabel>Характеристики</FieldLabel>
          <CharacteristicsEditor value={characteristics} onChange={setCharacteristics} />
        </Section>
        <Section>
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={isActive}
              onChange={(e) => setIsActive(e.target.checked)}
              className="rounded"
            />
            <span className="text-sm">Товар активен (отображается в каталоге)</span>
          </label>
        </Section>

        <Section>
          <FieldLabel>Фото</FieldLabel>
          <div className="space-y-3">
            {(isNew ? pendingPhotos : product?.photos ?? []).length > 0 && (
              <div className="flex flex-wrap gap-2">
                {isNew
                  ? pendingPhotos.map((_, i) => (
                      <div key={i} className="relative group">
                        <div className="w-20 h-20 rounded-lg bg-[var(--tg-theme-secondary-bg-color)] flex items-center justify-center text-[var(--tg-theme-hint-color)] text-sm">
                          Фото {i + 1}
                        </div>
                        <button
                          type="button"
                          onClick={() => removePendingPhoto(i)}
                          className="absolute -top-1 -right-1 w-6 h-6 rounded-full bg-red-500 text-white text-sm flex items-center justify-center"
                          aria-label="Удалить фото"
                        >
                          ×
                        </button>
                      </div>
                    ))
                  : product!.photos.map((ph, idx) => (
                      <div key={ph.id} className="relative group flex flex-col items-center gap-1">
                        <img
                          src={getProductPhotoUrl(product!.id, ph.id)}
                          alt={`${product!.name} — фото`}
                          className="w-20 h-20 rounded-lg object-cover"
                        />
                        <div className="flex gap-1">
                          <button
                            type="button"
                            onClick={() => handleMovePhoto(idx, "up")}
                            disabled={saving || idx === 0}
                            className="w-7 h-7 rounded bg-[var(--tg-theme-secondary-bg-color)] flex items-center justify-center text-sm disabled:opacity-40"
                            aria-label="Вверх"
                          >
                            ↑
                          </button>
                          <button
                            type="button"
                            onClick={() => handleMovePhoto(idx, "down")}
                            disabled={saving || idx === product!.photos.length - 1}
                            className="w-7 h-7 rounded bg-[var(--tg-theme-secondary-bg-color)] flex items-center justify-center text-sm disabled:opacity-40"
                            aria-label="Вниз"
                          >
                            ↓
                          </button>
                          <button
                            type="button"
                            onClick={() => handleDeletePhoto(ph.id)}
                            disabled={saving}
                            className="w-7 h-7 rounded bg-red-500/80 text-white flex items-center justify-center text-sm disabled:opacity-50"
                            aria-label="Удалить фото"
                          >
                            ×
                          </button>
                        </div>
                      </div>
                    ))}
              </div>
            )}
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              className="hidden"
              onChange={handleFileSelect}
            />
            <Button
              type="button"
              tone="secondary"
              onClick={() => fileInputRef.current?.click()}
              disabled={uploadingPhoto || saving}
            >
              {uploadingPhoto ? "Загрузка…" : "Добавить фото"}
            </Button>
          </div>
        </Section>

        <Button
          className="w-full"
          onClick={handleSave}
          disabled={saving}
        >
          {saving ? "Сохранение..." : isNew ? "Создать" : "Сохранить"}
        </Button>
      </Panel>
    </Page>
  );
}
