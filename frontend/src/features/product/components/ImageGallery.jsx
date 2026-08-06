import { useMemo, useState } from "react";

function ImageGallery({ images, productName }) {
  const sorted = useMemo(() => [...images].sort((a, b) => a.position - b.position), [images]);
  const [activeIndex, setActiveIndex] = useState(0);
  const active = sorted[activeIndex] ?? sorted[0];

  if (sorted.length === 0) {
    return (
      <div className="flex aspect-square items-center justify-center rounded-lg bg-gray-100 text-sm text-gray-400">
        No image
      </div>
    );
  }

  return (
    <div>
      <div className="aspect-square overflow-hidden rounded-lg bg-gray-100 shadow-sm">
        <img
          key={active.url}
          src={active.url}
          alt={active.alt_text || productName}
          className="h-full w-full animate-fade-in object-cover"
        />
      </div>

      {sorted.length > 1 && (
        <div className="mt-3 flex gap-2 overflow-x-auto">
          {sorted.map((image, index) => (
            <button
              key={`${image.url}-${index}`}
              type="button"
              onClick={() => setActiveIndex(index)}
              aria-label={`Show image ${index + 1}`}
              className={[
                "h-16 w-16 flex-shrink-0 overflow-hidden rounded border-2 transition-all duration-200",
                index === activeIndex
                  ? "border-black"
                  : "border-transparent opacity-80 hover:border-gray-300 hover:opacity-100",
              ].join(" ")}
            >
              <img src={image.url} alt="" className="h-full w-full object-cover" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export default ImageGallery;
