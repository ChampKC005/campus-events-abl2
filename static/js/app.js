const live = document.querySelector("#live");
const sync = document.querySelector("#sync-status");
let refreshing = false;

document.addEventListener("submit", (event) => {
  const prompt = event.target.dataset.confirm;
  if (prompt && !window.confirm(prompt)) event.preventDefault();
});

const sortable = "table[data-sortable]";
const sortStates = new Map();
const collator = new Intl.Collator(undefined, { numeric: true, sensitivity: "base" });
let lastFragment = live?.innerHTML.trim();

function tables() {
  return [...document.querySelectorAll(sortable)];
}

function sortTable(table, { index, direction }) {
  const body = table.tBodies[0];
  const rows = [...body.rows]
    .filter((row) => row.cells[index] && !row.querySelector(".empty"))
    .map((row) => {
      const cell = row.cells[index];
      return { row, value: cell.textContent.trim(), empty: cell.hasAttribute("data-sort-empty") };
    });
  const numeric = rows.every(({ value, empty }) => empty || (value && Number.isFinite(Number(value))));
  const descending = direction === "descending";
  rows.sort((a, b) => {
    if (a.empty || b.empty) return Number(a.empty) - Number(b.empty);
    const order = numeric ? Number(a.value) - Number(b.value) : collator.compare(a.value, b.value);
    return descending ? -order : order;
  });
  body.append(...rows.map(({ row }) => row));
  for (const header of table.tHead.rows[0].cells) {
    if (header.cellIndex === index) header.setAttribute("aria-sort", direction);
    else header.removeAttribute("aria-sort");
  }
}

document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-sort-column]");
  if (!button) return;
  const table = button.closest(sortable);
  const tableIndex = tables().indexOf(table);
  const index = Number(button.dataset.sortColumn);
  const previous = sortStates.get(tableIndex);
  const direction = previous?.index === index && previous.direction === "ascending"
    ? "descending" : "ascending";
  const state = { index, direction };
  sortStates.set(tableIndex, state);
  sortTable(table, state);
});

function editingLiveTable() {
  const focused = document.activeElement;
  return live.contains(focused) && !focused.matches("[data-sort-column]");
}

function replaceLiveFragment(fragment) {
  const focused = document.activeElement.closest("[data-sort-column]");
  const focusedTableIndex = focused ? tables().indexOf(focused.closest(sortable)) : -1;
  live.innerHTML = fragment;
  tables().forEach((table, index) => {
    const state = sortStates.get(index);
    if (state && live.contains(table)) sortTable(table, state);
    if (index === focusedTableIndex) {
      table.querySelector(`[data-sort-column="${focused.dataset.sortColumn}"]`)?.focus({ preventScroll: true });
    }
  });
}

async function refresh() {
  if (!live || refreshing || document.hidden || editingLiveTable()) return;
  refreshing = true;
  const url = new URL(window.location.href);
  url.searchParams.set("partial", "1");
  try {
    const response = await fetch(url, { cache: "no-store" });
    if (!response.ok) throw new Error("Refresh failed");
    const fragment = (await response.text()).trim();
    if (!editingLiveTable()) {
      if (lastFragment !== fragment) {
        replaceLiveFragment(fragment);
        lastFragment = fragment;
      }
      sync.textContent = "Live MySQL";
    }
  } catch {
    sync.textContent = "Refresh failed";
  } finally {
    refreshing = false;
  }
}

document.querySelector("[data-refresh]")?.addEventListener("click", () => window.location.reload());
if (live) setInterval(refresh, 5000);
