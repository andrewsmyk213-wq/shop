function AddressForm({ values, onChange }) {
  function set(field) {
    return (event) => onChange({ ...values, [field]: event.target.value });
  }

  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
      <div className="sm:col-span-2">
        <label htmlFor="full_name" className="block text-sm font-medium">
          Full name
        </label>
        <input
          id="full_name"
          type="text"
          value={values.full_name}
          onChange={set("full_name")}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
        />
      </div>

      <div className="sm:col-span-2">
        <label htmlFor="line1" className="block text-sm font-medium">
          Address line 1
        </label>
        <input
          id="line1"
          type="text"
          value={values.line1}
          onChange={set("line1")}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
        />
      </div>

      <div className="sm:col-span-2">
        <label htmlFor="line2" className="block text-sm font-medium">
          Address line 2 (optional)
        </label>
        <input
          id="line2"
          type="text"
          value={values.line2}
          onChange={set("line2")}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
        />
      </div>

      <div>
        <label htmlFor="city" className="block text-sm font-medium">
          City
        </label>
        <input
          id="city"
          type="text"
          value={values.city}
          onChange={set("city")}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
        />
      </div>

      <div>
        <label htmlFor="state" className="block text-sm font-medium">
          State
        </label>
        <input
          id="state"
          type="text"
          value={values.state}
          onChange={set("state")}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
        />
      </div>

      <div>
        <label htmlFor="postal_code" className="block text-sm font-medium">
          Postal code
        </label>
        <input
          id="postal_code"
          type="text"
          value={values.postal_code}
          onChange={set("postal_code")}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
        />
      </div>

      <div>
        <label htmlFor="country" className="block text-sm font-medium">
          Country code
        </label>
        <input
          id="country"
          type="text"
          maxLength={2}
          placeholder="US"
          value={values.country}
          onChange={set("country")}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm uppercase"
        />
      </div>

      <div className="sm:col-span-2">
        <label htmlFor="phone" className="block text-sm font-medium">
          Phone (optional)
        </label>
        <input
          id="phone"
          type="tel"
          value={values.phone}
          onChange={set("phone")}
          className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
        />
      </div>
    </div>
  );
}

export const EMPTY_ADDRESS_FORM = {
  full_name: "",
  line1: "",
  line2: "",
  city: "",
  state: "",
  postal_code: "",
  country: "US",
  phone: "",
};

export function addressFormError(values) {
  if (!values.full_name.trim()) return "Full name is required";
  if (!values.line1.trim()) return "Address line 1 is required";
  if (!values.city.trim()) return "City is required";
  if (!values.postal_code.trim()) return "Postal code is required";
  if (values.country.trim().length !== 2) return "Country must be a 2-letter code";
  return null;
}

export default AddressForm;
