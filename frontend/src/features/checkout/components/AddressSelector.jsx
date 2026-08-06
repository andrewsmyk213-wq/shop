import AddressForm from "./AddressForm.jsx";

function AddressSelector({ addresses, selection, onChange }) {
  const hasSavedAddresses = addresses.length > 0;

  function selectSaved(addressId) {
    onChange({ mode: "saved", addressId });
  }

  function switchToNew() {
    onChange({ mode: "new", address: selection.mode === "new" ? selection.address : undefined });
  }

  function switchToSaved() {
    const defaultAddress = addresses.find((a) => a.is_default) ?? addresses[0];
    selectSaved(defaultAddress.id);
  }

  return (
    <div>
      {hasSavedAddresses && selection.mode === "saved" && (
        <div className="space-y-2">
          {addresses.map((address) => (
            <label
              key={address.id}
              className={`flex cursor-pointer items-start gap-3 rounded border px-3 py-3 text-sm transition-all duration-200 ${
                selection.addressId === address.id
                  ? "border-black shadow-soft"
                  : "border-gray-200 hover:border-gray-300"
              }`}
            >
              <input
                type="radio"
                name="shipping-address"
                checked={selection.addressId === address.id}
                onChange={() => selectSaved(address.id)}
                className="mt-1"
              />
              <div>
                <p className="font-medium">
                  {address.label ? `${address.label} — ` : ""}
                  {address.full_name}
                </p>
                <p className="text-gray-600">
                  {address.line1}
                  {address.line2 ? `, ${address.line2}` : ""}, {address.city}
                  {address.state ? `, ${address.state}` : ""} {address.postal_code}, {address.country}
                </p>
              </div>
            </label>
          ))}

          <button type="button" onClick={switchToNew} className="text-sm font-medium text-black underline">
            + Add a new address
          </button>
        </div>
      )}

      {selection.mode === "new" && (
        <div>
          <AddressForm values={selection.address} onChange={(address) => onChange({ mode: "new", address })} />
          {hasSavedAddresses && (
            <button type="button" onClick={switchToSaved} className="mt-3 text-sm font-medium text-black underline">
              Use a saved address instead
            </button>
          )}
        </div>
      )}
    </div>
  );
}

export default AddressSelector;
