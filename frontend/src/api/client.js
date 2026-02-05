const BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function getSummary(userId, month, year) {
  const res = await fetch(`${BASE_URL}/analytics/summary?user_id=${userId}&month=${month}&year=${year}`);
  if (!res.ok) throw new Error("Failed to load summary");
  return res.json();
}

export async function getTransactions(userId) {
  const res = await fetch(`${BASE_URL}/transactions?user_id=${userId}`);
  if (!res.ok) throw new Error("Failed to load transactions");
  return res.json();
}

export async function getByCategory(userId, month, year) {
  const res = await fetch(`${BASE_URL}/analytics/by-category?user_id=${userId}&month=${month}&year=${year}&txn_type=expense`);
  if (!res.ok) throw new Error("Failed to load category breakdown");
  return res.json();
}

export async function getRecurring(userId, minMonths = 3) {
  const res = await fetch('${BASE_URL}/analytics/recurring?user_id=${userId}&min_months=${minMonths}');
  if (!res.ok) throw new Error("Failed to load recurring");
  return res.json();
}

export async function getAnomalies(userId, factor = 2, lookbackDays = 30) {
  const res = await fetch('${BASE_URL}/analytics/anomalies?user_id=${userId}&factor=${factor}&lookback_days=${lookbackDays}');
  if (!res.ok) throw new Error("Failed to load anomalies");
  return res.json();
}

export async function uploadCsv(userId, file) {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch('${BASE_URL}/import/csv?user_id=${userId}', {
    method: "POST",
    body: form,
  });

  if (!res.ok) throw new Error("CSV upload failed");
  return res.json();
}