import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { fetchProduct, getProductPhotoUrl, type Product } from "../api/client";
import { BackLink, Button, Page, PageTitle, Panel } from "../components/ui";
import { hapticLight } from "../lib/telegram";

export function ProductDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [product, setProduct] = useState<Product | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [photoIndex, setPhotoIndex] = useState(0);

  useEffect(() => {
    const pid = parseInt(id!, 10);
    if (isNaN(pid)) {
      setLoading(false);
      return;
    }
    fetchProduct(pid)
      .then(setProduct)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <Page className="p-4">
        <div className="h-8 w-24 rounded-lg skeleton-shimmer glass-panel mb-4" />
        <div className="rounded-2xl aspect-square skeleton-shimmer glass-panel mb-4" />
        <div className="h-8 w-3/4 rounded-lg skeleton-shimmer glass-panel mb-2" />
        <div className="h-6 w-1/3 rounded-lg skeleton-shimmer glass-panel mb-4" />
        <div className="h-20 rounded-lg skeleton-shimmer glass-panel mb-4" />
        <div className="h-12 rounded-xl skeleton-shimmer glass-panel" />
      </Page>
    );
  }

  if (error || !product) {
    const retry = () => {
      setError(null);
      setLoading(true);
      const pid = parseInt(id!, 10);
      if (!isNaN(pid)) {
        fetchProduct(pid)
          .then(setProduct)
          .catch((e) => setError(e.message))
          .finally(() => setLoading(false));
      } else {
        setLoading(false);
      }
    };
    return (
      <Page className="p-4">
        <BackLink onClick={() => navigate(-1)}>← Назад</BackLink>
        <Panel className="mt-4 p-4 text-red-400" role="alert" aria-live="polite">{error || "Товар не найден"}</Panel>
        <Button className="mt-4 w-full" onClick={retry}>
          Повторить
        </Button>
      </Page>
    );
  }

  const photos = product.photos;

  return (
    <ProductDetailContent
      product={product}
      photos={photos}
      photoIndex={photoIndex}
      setPhotoIndex={(i) => {
        hapticLight();
        setPhotoIndex(i);
      }}
      navigate={navigate}
    />
  );
}

function ProductDetailContent({
  product,
  photos,
  photoIndex,
  setPhotoIndex,
  navigate,
}: {
  product: Product;
  photos: Product["photos"];
  photoIndex: number;
  setPhotoIndex: (i: number) => void;
  navigate: (n: number) => void;
}) {
  const [imgFailed, setImgFailed] = useState<Set<number>>(new Set());
  const scrollRef = useRef<HTMLDivElement>(null);
  const currentPhoto = photos[photoIndex];
  const showImg = currentPhoto && !imgFailed.has(currentPhoto.id);

  useEffect(() => {
    setImgFailed(new Set());
  }, [product.id]);

  useEffect(() => {
    if (photos.length <= 1 || !scrollRef.current) return;
    const el = scrollRef.current;
    el.scrollTo({ left: photoIndex * el.offsetWidth, behavior: "smooth" });
  }, [photoIndex, photos.length]);

  const handleScroll = () => {
    if (!scrollRef.current || photos.length <= 1) return;
    const el = scrollRef.current;
    const idx = Math.round(el.scrollLeft / el.offsetWidth);
    if (idx >= 0 && idx < photos.length && idx !== photoIndex) setPhotoIndex(idx);
  };

  return (
    <Page className="p-4 pb-8">
      <div className="flex items-center justify-between gap-4 mb-4">
        <BackLink
          onClick={() => {
            hapticLight();
            navigate(-1);
          }}
        >
          ← Назад
        </BackLink>
      </div>

      <div className="space-y-4">
        <div className="relative rounded-2xl overflow-hidden bg-[var(--tg-theme-bg-color)] aspect-square">
          {photos.length > 1 ? (
            <div
              ref={scrollRef}
              className="flex overflow-x-auto overflow-y-hidden snap-x snap-mandatory h-full w-full scrollbar-hide touch-pan-x"
              onScroll={handleScroll}
            >
              {photos.map((ph, i) => (
                <div
                  key={ph.id}
                  className="min-w-full flex-shrink-0 snap-center flex items-center justify-center"
                >
                  {imgFailed.has(ph.id) ? (
                    <span
                      className="w-24 h-24 rounded-full flex items-center justify-center text-4xl font-semibold"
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
                      onError={() => setImgFailed((s) => new Set(s).add(ph.id))}
                    />
                  )}
                </div>
              ))}
            </div>
          ) : showImg ? (
            <div className="w-full h-full flex items-center justify-center">
              <img
                src={getProductPhotoUrl(product.id, currentPhoto!.id)}
                alt={product.name}
                className="w-full h-full object-cover"
                onError={() => setImgFailed((s) => new Set(s).add(currentPhoto!.id))}
              />
            </div>
          ) : (
            <span
              className="w-24 h-24 rounded-full flex items-center justify-center text-4xl font-semibold"
              style={{
                background: `linear-gradient(135deg, var(--tg-theme-accent) 0%, color-mix(in srgb, var(--tg-theme-accent) 70%, var(--tg-theme-secondary-bg-color)) 100%)`,
                color: "var(--tg-theme-button-text-color, #050309)",
              }}
            >
              {product.name[0]}
            </span>
          )}
        </div>

        {photos.length > 1 && (
          <div className="flex gap-2 overflow-x-auto pb-2">
            {photos.map((ph, i) => (
              <button
                key={ph.id}
                type="button"
                onClick={() => setPhotoIndex(i)}
                className={`shrink-0 w-14 h-14 rounded-lg overflow-hidden border-2 transition-colors ${
                  i === photoIndex
                    ? "border-[var(--tg-theme-accent)]"
                    : "border-transparent opacity-70"
                }`}
              >
                <img
                  src={getProductPhotoUrl(product.id, ph.id)}
                  alt={`${product.name} — фото ${i + 1}`}
                  className="w-full h-full object-cover"
                />
              </button>
            ))}
          </div>
        )}

        <div>
          <PageTitle className="mb-2">{product.name}</PageTitle>
          <div className="text-[var(--tg-theme-accent)] font-semibold text-xl mb-3">
            {product.price.toLocaleString("uz-UZ")} сум
          </div>
          {product.description && (
            <p className="text-[var(--tg-theme-text-color)] mb-4">{product.description}</p>
          )}
          {product.characteristics && Object.keys(product.characteristics).length > 0 && (
            <div className="space-y-2 mb-4">
              {Object.entries(product.characteristics).map(([k, v]) => (
                <div key={k} className="flex gap-2 text-sm">
                  <span className="text-[var(--tg-theme-hint-color)]">{k}:</span>
                  <span>{v}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </Page>
  );
}
