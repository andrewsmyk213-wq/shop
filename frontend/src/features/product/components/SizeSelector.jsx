const TOOLTIP_BY_STATE = {
  "out-of-stock": "Out of stock",
  unavailable: "Not available in this color",
};

function SizeSelector({ sizes, selected, getState, onSelect }) {
  return (
    <div>
      <h3 className="mb-2 text-sm font-medium">Size</h3>
      <div className="flex flex-wrap gap-2">
        {sizes.map((size) => {
          const state = getState(size);
          const disabled = state !== "enabled";

          return (
            <button
              key={size}
              type="button"
              disabled={disabled}
              onClick={() => onSelect(size)}
              title={TOOLTIP_BY_STATE[state]}
              aria-pressed={selected === size}
              className={[
                "min-w-[2.5rem] rounded border px-3 py-1.5 text-sm transition-all duration-200",
                selected === size ? "border-black bg-black text-white shadow-soft" : "border-gray-300",
                disabled
                  ? "cursor-not-allowed border-gray-200 text-gray-300 line-through"
                  : "hover:border-black hover:-translate-y-0.5 active:translate-y-0",
              ].join(" ")}
            >
              {size}
            </button>
          );
        })}
      </div>
    </div>
  );
}

export default SizeSelector;
