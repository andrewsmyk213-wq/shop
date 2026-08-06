function CardForm({ values, onChange }) {
  function set(field) {
    return (event) => onChange({ ...values, [field]: event.target.value });
  }

  return (
    <div>
      <p className="mb-3 rounded border border-gray-200 bg-gray-50 px-3 py-2 text-xs text-gray-600">
        This is a simulated payment. Card numbers ending in <span className="font-mono">4242</span> succeed; card
        numbers ending in <span className="font-mono">0002</span> are declined.
      </p>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div className="sm:col-span-2">
          <label htmlFor="name_on_card" className="block text-sm font-medium">
            Name on card
          </label>
          <input
            id="name_on_card"
            type="text"
            value={values.nameOnCard}
            onChange={set("nameOnCard")}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
        </div>

        <div className="sm:col-span-2">
          <label htmlFor="card_number" className="block text-sm font-medium">
            Card number
          </label>
          <input
            id="card_number"
            type="text"
            inputMode="numeric"
            placeholder="4242 4242 4242 4242"
            value={values.cardNumber}
            onChange={set("cardNumber")}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm font-mono"
          />
        </div>

        <div>
          <label htmlFor="expiry" className="block text-sm font-medium">
            Expiry (MM/YY)
          </label>
          <input
            id="expiry"
            type="text"
            placeholder="12/30"
            value={values.expiry}
            onChange={set("expiry")}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <label htmlFor="cvc" className="block text-sm font-medium">
            CVC
          </label>
          <input
            id="cvc"
            type="text"
            inputMode="numeric"
            placeholder="123"
            value={values.cvc}
            onChange={set("cvc")}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
        </div>
      </div>
    </div>
  );
}

export const EMPTY_CARD_FORM = { nameOnCard: "", cardNumber: "", expiry: "", cvc: "" };

export function cardFormError(values) {
  const digitsOnly = values.cardNumber.replace(/\s+/g, "");
  if (!values.nameOnCard.trim()) return "Name on card is required";
  if (digitsOnly.length < 12 || !/^\d+$/.test(digitsOnly)) return "Enter a valid card number";
  if (!/^\d{2}\/\d{2}$/.test(values.expiry)) return "Expiry must be in MM/YY format";
  if (!/^\d{3,4}$/.test(values.cvc)) return "Enter a valid CVC";
  return null;
}

export default CardForm;
