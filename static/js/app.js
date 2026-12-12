document.querySelectorAll("[data-booking-form]").forEach(function (form) {
  const method = form.querySelector("[name=delivery_method]");
  const address = form.querySelector("[data-field=delivery_address]");
  const input = address ? address.querySelector("textarea, input") : null;
  const price = form.querySelector("[data-delivery-price]");
  function updateDelivery() {
    const delivery = method && method.value === "delivery";
    if (address) address.hidden = !delivery;
    if (input) input.required = delivery;
    if (price) price.textContent = delivery ? price.dataset.deliveryPrice : "0 ₽";
  }
  if (method) {
    method.addEventListener("change", updateDelivery);
    updateDelivery();
  }
});
