const live = document.querySelector("#live");
const sync = document.querySelector("#sync-status");
let refreshing = false;

document.addEventListener("submit", (event) => {
  const prompt = event.target.dataset.confirm;
  if (prompt && !window.confirm(prompt)) event.preventDefault();
});

async function refresh(manual = false) {
  if (!live || refreshing || (!manual && (document.hidden || live.contains(document.activeElement)))) return;
  refreshing = true;
  const url = new URL(window.location.href);
  url.searchParams.set("partial", "1");
  try {
    const response = await fetch(url, { cache: "no-store" });
    if (!response.ok) throw new Error("Refresh failed");
    const fragment = await response.text();
    if (manual || !live.contains(document.activeElement)) {
      if (live.innerHTML.trim() !== fragment.trim()) live.innerHTML = fragment;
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
