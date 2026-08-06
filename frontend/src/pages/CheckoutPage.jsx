import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useCart } from "../features/cart/useCart.js";
import { useAddressesQuery, useCreateAddressMutation } from "../features/checkout/useAddresses.js";
import { useCreateOrderMutation } from "../features/checkout/useCreateOrderMutation.js";
import { usePayOrderMutation } from "../features/checkout/usePayOrderMutation.js";
import AddressSelector from "../features/checkout/components/AddressSelector.jsx";
import { EMPTY_ADDRESS_FORM, addressFormError } from "../features/checkout/components/AddressForm.jsx";
import CardForm, { EMPTY_CARD_FORM, cardFormError } from "../features/checkout/components/CardForm.jsx";
import OrderSummary from "../features/checkout/components/OrderSummary.jsx";

function CheckoutPage() {
  const navigate = useNavigate();
  const { items, subtotalCents, currency, isLoading: cartLoading, isError: cartError, refetch } = useCart();
  const addressesQuery = useAddressesQuery();
  const createAddressMutation = useCreateAddressMutation();
  const createOrderMutation = useCreateOrderMutation();
  const payOrderMutation = usePayOrderMutation();

  const [selection, setSelection] = useState({ mode: "new", address: EMPTY_ADDRESS_FORM });
  const [card, setCard] = useState(EMPTY_CARD_FORM);
  const [formError, setFormError] = useState(null);
  const [phase, setPhase] = useState("form");

  useEffect(() => {
    if (!addressesQuery.data) return;
    const addresses = addressesQuery.data.items;
    if (addresses.length === 0) return;
    const defaultAddress = addresses.find((a) => a.is_default) ?? addresses[0];
    setSelection((current) =>
      current.mode === "new" && current.address === EMPTY_ADDRESS_FORM
        ? { mode: "saved", addressId: defaultAddress.id }
        : current
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [addressesQuery.data]);

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError(null);

    if (selection.mode === "new") {
      const error = addressFormError(selection.address);
      if (error) {
        setFormError(error);
        return;
      }
    }

    const cardError = cardFormError(card);
    if (cardError) {
      setFormError(cardError);
      return;
    }

    setPhase("processing");

    try {
      let shippingAddressId = selection.addressId;
      if (selection.mode === "new") {
        const savedAddresses = addressesQuery.data?.items ?? [];
        const created = await createAddressMutation.mutateAsync({
          ...selection.address,
          label: null,
          is_default: savedAddresses.length === 0,
        });
        shippingAddressId = created.id;
      }

      const order = await createOrderMutation.mutateAsync({ shippingAddressId });
      const paidOrder = await payOrderMutation.mutateAsync({ orderId: order.id, card });

      if (paidOrder.status === "paid") {
        navigate(`/orders/${paidOrder.id}`);
        return;
      }

      setPhase("failed");
    } catch (error) {
      setPhase("form");
      setFormError(error.message);
    }
  }

  if (cartLoading || addressesQuery.isLoading) {
    return <div className="mx-auto max-w-3xl px-4 py-16 text-center text-sm text-gray-500">Loading checkout…</div>;
  }

  if (cartError) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <p className="text-sm text-gray-500">Couldn't load your cart.</p>
        <button type="button" onClick={() => refetch()} className="mt-2 text-sm underline">
          Try again
        </button>
      </div>
    );
  }

  if (addressesQuery.isError) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <p className="text-sm text-gray-500">Couldn't load your saved addresses.</p>
        <button type="button" onClick={() => addressesQuery.refetch()} className="mt-2 text-sm underline">
          Try again
        </button>
      </div>
    );
  }

  if (items.length === 0 && phase === "form") {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <p className="text-lg font-medium text-gray-700">Your cart is empty</p>
        <p className="mt-1 text-sm text-gray-500">Add some items to your cart before checking out.</p>
        <Link to="/" className="mt-4 inline-block text-sm font-medium underline">
          Continue shopping
        </Link>
      </div>
    );
  }

  if (phase === "processing") {
    return (
      <div className="mx-auto max-w-3xl px-4 py-24 text-center">
        <p className="text-lg font-medium">Processing your payment…</p>
        <p className="mt-1 text-sm text-gray-500">This will only take a moment.</p>
      </div>
    );
  }

  if (phase === "failed") {
    return (
      <div className="mx-auto max-w-3xl px-4 py-24 text-center">
        <p className="text-lg font-medium text-red-700">Payment failed</p>
        <p className="mt-1 text-sm text-gray-500">
          Your card was declined and your order was not completed. No charge was made.
        </p>
        <Link to="/" className="mt-4 inline-block text-sm font-medium underline">
          Back to shop
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <h1 className="text-xl font-semibold">Checkout</h1>

      <form onSubmit={handleSubmit} className="mt-6 grid grid-cols-1 gap-8 lg:grid-cols-3">
        <div className="space-y-8 lg:col-span-2">
          <section>
            <h2 className="text-sm font-semibold">Shipping address</h2>
            <div className="mt-3">
              <AddressSelector addresses={addressesQuery.data?.items ?? []} selection={selection} onChange={setSelection} />
            </div>
          </section>

          <section>
            <h2 className="text-sm font-semibold">Payment</h2>
            <div className="mt-3">
              <CardForm values={card} onChange={setCard} />
            </div>
          </section>

          {formError && <p className="text-sm text-red-600">{formError}</p>}

          <button
            type="submit"
            className="w-full rounded bg-black py-2.5 text-sm font-medium text-white sm:w-auto sm:px-8"
          >
            Place order
          </button>
        </div>

        <div>
          <OrderSummary items={items} subtotalCents={subtotalCents} currency={currency} />
        </div>
      </form>
    </div>
  );
}

export default CheckoutPage;
