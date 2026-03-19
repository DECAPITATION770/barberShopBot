import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { fetchProducts, getProductPhotoUrl, type Product } from "../api/client";
import { BackLink, Page, PageTitle, Panel } from "../components/ui";
import { hapticLight } from "../lib/telegram";

function ProductCard({ product, onClick }: { product: Product; onClick: () => void }) {
  const [imgFailed, setImgFailed] = useState<Set<number>>(new Set());
  const photos = product.photos;
  const hasPhotos = photos.length > 0;
  const photoCount = photos.length;

  return (
    <button
      type="button"
      onClick={onClick}
      className="h-full w-full rounded-2xl overflow-hidden transition-all duration-200 touch-manipulation text-left flex flex-col bg-[var(--tg-theme-secondary-bg-color)] border border-[var(--tg-theme-hint-color)]/20 shadow-glow hover:ring-2 hover:ring-[var(--tg-theme-accent)]/50"
    >
      <div className="relative aspect-square w-full min-h-[120px] flex items-center justify-center overflow-hidden bg-[var(--tg-theme-bg-color)]">
        {hasPhotos ? (
          <>
            <div className="flex overflow-x-auto overflow-y-hidden snap-x snap-mandatory h-full w-full scrollbar-hide touch-pan-x">
              {photos.map((ph, i) => (
                <div
                  key={ph.id}
                  className="min-w-full flex-shrink-0 snap-center flex items-center justify-center"
                >
                  {imgFailed.has(ph.id) ? (
                    <span
                      className="w-20 h-20 rounded-2xl flex items-center justify-center text-3xl font-bold"
                      style={{
                        background: `linear-gradient(135deg, var(--tg-theme-accent) 0%, color-mix(in srgb, var(--tg-theme-accent) 70%, var(--tg-theme-secondary-bg-color)) 100%)`,
                        color: "var(--tg-theme-button-text-color, #050309)",
                      }}
                    >
                      {product.name[0]}
                    </span>
                  ) : (
                    <img
                      src={getProductPhotoUrl(product.id, ph.id)}
                      alt={`${product.name} — фото ${i + 1}`}
                      className="w-full h-full object-cover"
                      loading={i === 0 ? "eager" : "lazy"}
                      onError={() => setImgFailed((s) => new Set(s).add(ph.id))}
                    />
                  )}
                </div>
              ))}
            </div>
            {photoCount > 1 && (
              <span className="absolute bottom-2 right-2 px-2 py-0.5 rounded-full text-xs bg-black/50 text-white pointer-events-none">
                {photoCount}
              </span>
            )}
          </>
        ) : (
          <span
            className="w-20 h-20 rounded-2xl flex items-center justify-center text-3xl font-bold shadow-inner"
            style={{
              background: `linear-gradient(135deg, var(--tg-theme-accent) 0%, color-mix(in srgb, var(--tg-theme-accent) 70%, var(--tg-theme-secondary-bg-color)) 100%)`,
              color: "var(--tg-theme-button-text-color, #050309)",
            }}
          >
            {product.name[0]}
          </span>
        )}
      </div>
      <div className="p-3 flex flex-col gap-1 flex-shrink-0">
        <span className="font-semibold text-[var(--tg-theme-text-color)] line-clamp-2">
          {product.name}
        </span>
        <div className="text-[var(--tg-theme-accent)] font-bold text-lg">
          {product.price.toLocaleString("uz-UZ")} сум
        </div>
      </div>
    </button>
  );
}

type SortOption = "name" | "price_asc" | "price_desc";

export function CatalogView() {
  const navigate = useNavigate();
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState<SortOption>("name");

  useEffect(() => {
    fetchProducts(true)
      .then(setProducts)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const filtered = products.filter(
    (p) =>
      !search.trim() ||
      p.name.toLowerCase().includes(search.toLowerCase()) ||
      (p.description || "").toLowerCase().includes(search.toLowerCase())
  );
  const sorted = [...filtered].sort((a, b) => {
    if (sort === "name") return a.name.localeCompare(b.name);
    if (sort === "price_asc") return a.price - b.price;
    return b.price - a.price;
  });

  return (
    <Page className="p-4">
      <div className="flex items-center justify-between gap-4 mb-4">
        <BackLink
          onClick={() => {
            hapticLight();
            if (window.history.length > 1) {
              navigate(-1);
            } else if (window.Telegram?.WebApp?.close) {
              window.Telegram.WebApp.close();
            } else {
              navigate("/");
            }
          }}
        >
          ← Назад
        </BackLink>
        <PageTitle>Каталог</PageTitle>
      </div>

      {!loading && products.length > 0 && (
        <div className="mb-4 space-y-2">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Поиск по названию..."
            aria-label="Поиск по названию"
            className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-secondary-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
          />
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value as SortOption)}
            className="w-full rounded-lg px-3 py-2 bg-[var(--tg-theme-secondary-bg-color)] border border-[var(--tg-theme-hint-color)]/30 text-[var(--tg-theme-text-color)]"
            aria-label="Сортировка товаров"
          >
            <option value="name">По названию</option>
            <option value="price_asc">Сначала дешевле</option>
            <option value="price_desc">Сначала дороже</option>
          </select>
        </div>
      )}

      {error && (
        <Panel className="mb-4 p-3 text-red-400 text-sm" role="alert" aria-live="polite">{error}</Panel>
      )}

      {loading ? (
        <div className="grid grid-cols-2 gap-4 items-stretch">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div
              key={i}
              className="rounded-2xl aspect-square min-h-[120px] skeleton-shimmer bg-[var(--tg-theme-secondary-bg-color)]"
            />
          ))}
        </div>
      ) : sorted.length === 0 ? (
        <Panel className="p-6 text-center text-[var(--tg-theme-hint-color)]">
          {filtered.length === 0 && search
            ? "Ничего не найдено"
            : "Пока нет товаров в каталоге"}
        </Panel>
      ) : (
        <div className="grid grid-cols-2 gap-4 items-stretch">
          {sorted.map((p) => (
            <ProductCard
              key={p.id}
              product={p}
              onClick={() => {
                hapticLight();
                navigate(`/catalog/product/${p.id}`);
              }}
            />
          ))}
        </div>
      )}
    </Page>
  );
}
