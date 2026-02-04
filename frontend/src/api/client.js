const BASE_URL = "http://127.0.0.1:8000";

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
