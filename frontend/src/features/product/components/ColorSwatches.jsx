function ColorSwatches({ colors, selected, onSelect }) {
  return (
    <div>
      <h3 className="mb-2 text-sm font-medium">Color{selected ? `: ${selected}` : ""}</h3>
      <div className="flex flex-wrap gap-2">
        {colors.map((color) => (
          <button
            key={color.name}
            type="button"
            title={color.name}
            onClick={() => onSelect(color.name)}
            aria-pressed={selected === color.name}
            className={[
              "h-8 w-8 rounded-full border-2",
              selected === color.name ? "border-black" : "border-transparent hover:border-gray-300",
            ].join(" ")}
            style={{ backgroundColor: color.hex || "#e5e5e5" }}
          >
            <span className="sr-only">{color.name}</span>
          </button>
        ))}
      </div>
    </div>
  );
}

export default ColorSwatches;
