import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  fetchProducts,
  getProductPhotoUrl,
  deleteProduct,
  patchProduct,
  type Product,
} from "../api/client";
import { BackLink, Button, Page, PageTitle, Panel, Card } from "../components/ui";
import { hapticLight } from "../lib/telegram";

type FilterType = "all" | "active" | "hidden";

function ProductCard({
  product,
  onEdit,
  onDelete,
  onToggleActive,
  toggling,
}: {
  product: Product;
  onEdit: () => void;
  onDelete: (e: React.MouseEvent<HTMLButtonElement>) => void;
  onToggleActive: () => void;
  toggling: boolean;
}) {
  const [imgFailed, setImgFailed] = useState(false);
  const mainPhoto = product.photos[0];
  const showImg = mainPhoto && !imgFailed;
  const photoCount = product.photos.length;

  return (
    <Card className="h-full rounded-2xl overflow-hidden flex flex-col shadow-glow">
      <div className="relative h-36 w-full flex-shrink-0 flex items-center justify-center overflow-hidden bg-[var(--tg-theme-secondary-bg-color)]">
        {showImg ? (
          <>
            <img
              src={getProductPhotoUrl(product.id, mainPhoto.id)}
              alt={product.name}
              className="w-full h-full object-cover"
              loading="lazy"
              onError={() => setImgFailed(true)}
            />
            {photoCount > 1 && (
              <span className="absolute bottom-1.5 right-1.5 px-1.5 py-0.5 rounded-full text-xs bg-black/50 text-white">
                {photoCount}
              </span>
            )}
          </>
        ) : (
          <span
            className="w-16 h-16 rounded-2xl flex items-center justify-center text-2xl font-bold"
            style={{
              background: `linear-gradient(135deg, var(--tg-theme-accent) 0%, color-mix(in srgb, var(--tg-theme-accent) 70%, var(--tg-theme-secondary-bg-color)) 100%)`,
              color: "var(--tg-theme-button-text-color, #050309)",
            }}
          >
            {product.name[0]}
          </span>
        )}
      </div>
      <div className="p-3 flex flex-col gap-2">
        <div className="flex items-center justify-between gap-2">
          <span className="font-medium text-[var(--tg-theme-text-color)] truncate">
            {product.name}
          </span>
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              hapticLight();
              onToggleActive();
            }}
            disabled={toggling}
            className={`shrink-0 w-10 h-6 rounded-full transition-colors disabled:opacity-50 ${
              product.is_active
                ? "bg-[var(--tg-theme-accent)]"
                : "bg-[var(--tg-theme-hint-color)]/40"
            }`}
            aria-label={product.is_active ? "Скрыть" : "Показать"}
          >
            <span
              className={`block w-5 h-5 rounded-full bg-white shadow-sm transition-transform ${
                product.is_active ? "translate-x-1" : "translate-x-0.5"
              }`}
            />
          </button>
        </div>
        <div className="text-[var(--tg-theme-accent)] font-semibold">
          {product.price.toLocaleString("uz-UZ")} сум
        </div>
        <div className="flex gap-2">
          <Button
            tone="secondary"
            className="flex-1 text-sm py-2"
            onClick={() => {
              hapticLight();
              onEdit();
            }}
          >
            Редактировать
          </Button>
          <Button
            tone="secondary"
            className="text-sm py-2 text-red-400 hover:text-red-300"
            onClick={(e) => {
              hapticLight();
              onDelete(e);
            }}
          >
            Удалить
          </Button>
        </div>
      </div>
    </Card>
  );
}

export function ManagerPanel() {
  const navigate = useNavigate();
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<FilterType>("all");
  const [togglingId, setTogglingId] = useState<number | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [deleteConfirm, setDeleteConfirm] = useState<Product | null>(null);
  const cancelButtonRef = useRef<HTMLButtonElement>(null);
  const deleteButtonRef = useRef<HTMLButtonElement>(null);

  const filtered = products.filter((p) => {
    const matchSearch = !search.trim() || p.name.toLowerCase().includes(search.toLowerCase());
    const matchFilter =
      filter === "all" || (filter === "active" && p.is_active) || (filter === "hidden" && !p.is_active);
    return matchSearch && matchFilter;
  });

  const loadProducts = () => {
    setLoading(true);
    setError(null);
    fetchProducts(false)
      .then(setProducts)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadProducts();
  }, []);

  const handleDeleteClick = (product: Product, buttonEl: HTMLButtonElement | null) => {
    hapticLight();
    deleteButtonRef.current = buttonEl;
    setDeleteConfirm(product);
  };

  useEffect(() => {
    if (deleteConfirm) {
      cancelButtonRef.current?.focus();
    } else if (deleteButtonRef.current) {
      deleteButtonRef.current.focus();
      deleteButtonRef.current = null;
    }
  }, [deleteConfirm]);

  const handleToggleActive = async (product: Product) => {
    setTogglingId(product.id);
    try {
      await patchProduct(product.id, { is_active: !product.is_active });
      hapticLight();
      setProducts((prev) =>
        prev.map((p) => (p.id === product.id ? { ...p, is_active: !p.is_active } : p))
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setTogglingId(null);
    }
  };

  const handleDeleteConfirm = async () => {
    if (!deleteConfirm) return;
    deleteButtonRef.current = null;
    setDeletingId(deleteConfirm.id);
    setDeleteConfirm(null);
    try {
      await deleteProduct(deleteConfirm.id);
      hapticLight();
      setProducts((prev) => prev.filter((p) => p.id !== deleteConfirm.id));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <Page className="p-4">
      <div className="flex items-center justify-between gap-4 mb-6">
        <BackLink
          onClick={() => {
            hapticLight();
            navigate(-1);
          }}
        >
          ← Назад
        </BackLink>
        <PageTitle>Управление товарами</PageTitle>
      </div>

      {error && (
        <Panel className="mb-4 p-3 text-red-400 text-sm" role="alert" aria-live="polite">{error}</Panel>
      )}

      {!loading && products.length > 0 && (
        <div className="mb-4 space-y-2">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Поиск по названию"
            className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-secondary-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
            aria-label="Поиск по названию"
          />
          <div className="flex gap-2">
            {(["all", "active", "hidden"] as const).map((f) => (
              <button
                key={f}
                type="button"
                onClick={() => {
                  hapticLight();
                  setFilter(f);
                }}
                className={`flex-1 py-2 rounded-lg text-sm font-medium ${
                  filter === f
                    ? "bg-[var(--tg-theme-accent)] text-[var(--tg-theme-button-text-color)]"
                    : "bg-[var(--tg-theme-secondary-bg-color)] text-[var(--tg-theme-hint-color)]"
                }`}
              >
                {f === "all" ? "Все" : f === "active" ? "Активные" : "Скрытые"}
              </button>
            ))}
          </div>
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-2 gap-4 items-stretch">
          {[1, 2, 3, 4].map((i) => (
            <div
              key={i}
              className="rounded-2xl h-48 skeleton-shimmer glass-panel"
            />
          ))}
        </div>
      ) : (
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-4 items-stretch">
            {filtered.map((p) => (
              <ProductCard
                key={p.id}
                product={p}
                onEdit={() => navigate(`/manager/product/${p.id}`)}
                onDelete={(e) => handleDeleteClick(p, e.currentTarget)}
                onToggleActive={() => handleToggleActive(p)}
                toggling={togglingId === p.id}
              />
            ))}
          </div>
          <Button
            className="w-full mt-4"
            onClick={() => {
              hapticLight();
              navigate("/manager/product/new");
            }}
          >
            + Добавить товар
          </Button>
        </div>
      )}

      {deleteConfirm && (
        <div
          className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4"
          role="dialog"
          aria-modal="true"
          aria-labelledby="delete-confirm-title"
        >
          <Panel className="max-w-sm w-full p-4 space-y-4">
            <h2 id="delete-confirm-title" className="text-[var(--tg-theme-text-color)] font-medium">
              Удалить товар «{deleteConfirm.name}»?
            </h2>
            <div className="flex gap-2">
              <Button
                ref={cancelButtonRef}
                className="flex-1"
                tone="secondary"
                onClick={() => {
                  hapticLight();
                  setDeleteConfirm(null);
                }}
              >
                Отмена
              </Button>
              <Button
                className="flex-1 bg-red-600 hover:bg-red-500"
                onClick={() => {
                  hapticLight();
                  handleDeleteConfirm();
                }}
              >
                Удалить
              </Button>
            </div>
          </Panel>
        </div>
      )}
      {deletingId !== null && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" role="status" aria-live="polite">
          <span className="text-white">Удаление...</span>
        </div>
      )}
    </Page>
  );
}
