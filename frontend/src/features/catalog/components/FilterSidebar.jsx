import { useQuery } from "@tanstack/react-query";
import { fetchCategories } from "../../../api/categories.js";
import { useFacetsQuery } from "../useFacetsQuery.js";

function centsToDollarsInput(cents) {
  return cents ? String(Math.round(Number(cents) / 100)) : "";
}

function FilterSidebar({ filters, onChange, onReset }) {
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: fetchCategories });
  const { data: facets, isLoading: facetsLoading } = useFacetsQuery(filters.category[0]);

  const selectedCategory = filters.category[0] ?? "";
  const selectedSize = filters.size[0] ?? "";
  const selectedColor = filters.color[0] ?? "";

  return (
    <aside className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="font-semibold">Filters</h2>
        <button type="button" onClick={onReset} className="text-sm text-gray-500 hover:underline">
          Clear all
        </button>
      </div>

      <div>
        <h3 className="text-sm font-medium mb-2">Category</h3>
        <ul className="space-y-1 text-sm">
          <li>
            <label className="flex items-center gap-2">
              <input
                type="radio"
                name="category"
                checked={selectedCategory === ""}
                onChange={() => onChange("category", [])}
              />
              All categories
            </label>
          </li>
          {(categories ?? []).map((top) => (
            <li key={top.slug}>
              <label className="flex items-center gap-2 font-medium">
                <input
                  type="radio"
                  name="category"
                  checked={selectedCategory === top.slug}
                  onChange={() => onChange("category", [top.slug])}
                />
                {top.name}
              </label>
              {top.children.length > 0 && (
                <ul className="ml-6 mt-1 space-y-1">
                  {top.children.map((sub) => (
                    <li key={sub.slug}>
                      <label className="flex items-center gap-2">
                        <input
                          type="radio"
                          name="category"
                          checked={selectedCategory === sub.slug}
                          onChange={() => onChange("category", [sub.slug])}
                        />
                        {sub.name}
                      </label>
                    </li>
                  ))}
                </ul>
              )}
            </li>
          ))}
        </ul>
      </div>

      <div>
        <h3 className="text-sm font-medium mb-2">Size</h3>
        <select
          className="w-full border rounded px-2 py-1 text-sm disabled:opacity-50"
          value={selectedSize}
          disabled={facetsLoading}
          onChange={(e) => onChange("size", e.target.value ? [e.target.value] : [])}
        >
          <option value="">Any size</option>
          {(facets?.sizes ?? []).map((size) => (
            <option key={size} value={size}>
              {size}
            </option>
          ))}
        </select>
      </div>

      <div>
        <h3 className="text-sm font-medium mb-2">Color</h3>
        <select
          className="w-full border rounded px-2 py-1 text-sm disabled:opacity-50"
          value={selectedColor}
          disabled={facetsLoading}
          onChange={(e) => onChange("color", e.target.value ? [e.target.value] : [])}
        >
          <option value="">Any color</option>
          {(facets?.colors ?? []).map((color) => (
            <option key={color.name} value={color.name}>
              {color.name}
            </option>
          ))}
        </select>
      </div>

      <div>
        <h3 className="text-sm font-medium mb-2">Price</h3>
        <div className="flex items-center gap-2" key={`${filters.min_price}-${filters.max_price}`}>
          <input
            type="number"
            min="0"
            placeholder={facets?.min_price_cents ? `$${centsToDollarsInput(facets.min_price_cents)}` : "Min"}
            className="w-full border rounded px-2 py-1 text-sm"
            defaultValue={centsToDollarsInput(filters.min_price)}
            onBlur={(e) =>
              onChange("min_price", e.target.value ? String(Math.round(Number(e.target.value) * 100)) : "")
            }
          />
          <span className="text-gray-400">–</span>
          <input
            type="number"
            min="0"
            placeholder={facets?.max_price_cents ? `$${centsToDollarsInput(facets.max_price_cents)}` : "Max"}
            className="w-full border rounded px-2 py-1 text-sm"
            defaultValue={centsToDollarsInput(filters.max_price)}
            onBlur={(e) =>
              onChange("max_price", e.target.value ? String(Math.round(Number(e.target.value) * 100)) : "")
            }
          />
        </div>
      </div>
    </aside>
  );
}

export default FilterSidebar;
