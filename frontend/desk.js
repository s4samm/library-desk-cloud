const student = document.querySelector("#student");
const refresh = document.querySelector("#refresh");
const status = document.querySelector("#status");
const items = document.querySelector("#items");
const loans = document.querySelector("#loans");
const itemsEmpty = document.querySelector("#items-empty");
const loansEmpty = document.querySelector("#loans-empty");
const itemTemplate = document.querySelector("#item-template");
const loanTemplate = document.querySelector("#loan-template");
const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: "medium" });

function showStatus(message = "", isError = false) {
  status.textContent = message;
  status.classList.toggle("is-error", isError);
}

function lockDesk(locked) {
  student.disabled = locked;
  refresh.disabled = locked;
  document.querySelectorAll("[data-action]").forEach((button) => {
    button.disabled = locked || button.dataset.available === "false";
  });
}

async function request(path, body) {
  const headers = { Authorization: `Bearer ${student.value}` };
  const options = { headers };
  if (body) {
    headers["Content-Type"] = "application/json";
    options.method = "POST";
    options.body = JSON.stringify(body);
  }

  const response = await fetch(`/api/${path}`, options);
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = typeof data?.detail === "string" ? data.detail : `Request failed (${response.status}).`;
    throw new Error(detail);
  }
  return data;
}

function renderItems(records) {
  items.replaceChildren(...records.map((record) => {
    const fragment = itemTemplate.content.cloneNode(true);
    fragment.querySelector("[data-title]").textContent = record.title;
    fragment.querySelector("[data-copy]").textContent = record.item_id;
    const availability = fragment.querySelector("[data-availability]");
    availability.textContent = record.available ? "Available" : "On loan";
    availability.classList.toggle("available", record.available);
    const button = fragment.querySelector("button");
    button.dataset.id = record.item_id;
    button.dataset.available = record.available;
    button.setAttribute("aria-label", `Borrow ${record.title}`);
    return fragment;
  }));
  itemsEmpty.hidden = records.length > 0;
  itemsEmpty.textContent = "No items in the catalog.";
}

function renderLoans(records) {
  loans.replaceChildren(...records.map((record) => {
    const fragment = loanTemplate.content.cloneNode(true);
    fragment.querySelector("[data-title]").textContent = record.title;
    const borrowed = new Date(record.borrowed_at);
    fragment.querySelector("[data-borrowed]").textContent = Number.isNaN(borrowed.valueOf())
      ? record.item_id
      : `Borrowed ${dateFormat.format(borrowed)}`;
    const button = fragment.querySelector("button");
    button.dataset.id = record.loan_id;
    button.setAttribute("aria-label", `Return ${record.title}`);
    return fragment;
  }));
  loansEmpty.hidden = records.length > 0;
  loansEmpty.textContent = "You have no active loans.";
}

async function reload() {
  const [catalog, activeLoans] = await Promise.all([request("items"), request("loans/me")]);
  renderItems(catalog);
  renderLoans(activeLoans);
}

async function refreshDesk(clearLoans = false) {
  if (clearLoans) {
    loans.replaceChildren();
    loansEmpty.hidden = false;
    loansEmpty.textContent = "Loading loans…";
  }
  lockDesk(true);
  showStatus();
  try {
    await reload();
  } catch (error) {
    itemsEmpty.textContent = "Catalog unavailable.";
    loansEmpty.textContent = "Loans unavailable.";
    showStatus(error.message, true);
  } finally {
    lockDesk(false);
  }
}

async function act(button) {
  const { action, id } = button.dataset;
  const borrowing = action === "borrow";
  const payload = borrowing ? { item_id: id } : { loan_id: Number(id) };
  const verb = borrowing ? "Borrowed" : "Returned";
  lockDesk(true);
  showStatus();

  let record;
  try {
    record = await request(action, payload);
  } catch (error) {
    await reload().catch(() => {});
    showStatus(error.message, true);
  }

  if (record) {
    try {
      await reload();
      showStatus(`${verb} ${record.title}.`);
    } catch (error) {
      showStatus(`${verb} ${record.title}. Refresh to load the updated records.`, true);
    }
  }

  lockDesk(false);
  status.focus();
}

document.querySelector(".desk-grid").addEventListener("click", (event) => {
  const button = event.target.closest("button[data-action]");
  if (button && !button.disabled) act(button);
});
student.addEventListener("change", () => refreshDesk(true));
refresh.addEventListener("click", () => refreshDesk());
refreshDesk();
