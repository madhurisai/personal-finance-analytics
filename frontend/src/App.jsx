import { useEffect, useState } from "react";
import { getSummary, getTransactions } from "./api/client";

export default function App() {
  const userId = 1;         // for now (later we’ll make login)
  const month = 2;
  const year = 2026;

  const [summary, setSummary] = useState(null);
  const [txns, setTxns] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        setError("");
        const s = await getSummary(userId, month, year);
        const t = await getTransactions(userId);
        setSummary(s);
        setTxns(t.slice(0, 8)); // show last 8
      } catch (e) {
        setError(e.message);
      }
    }
    load();
  }, []);

  return (
    <div style={{ fontFamily: "system-ui", padding: 24, maxWidth: 900, margin: "0 auto" }}>
      <h1>Personal Finance Dashboard</h1>
      <p style={{ color: "#555" }}>User {userId} • {month}/{year}</p>

      {error && (
        <div style={{ background: "#fee", padding: 12, borderRadius: 8, marginBottom: 12 }}>
          {error}
        </div>
      )}

      {!summary ? (
        <p>Loading...</p>
      ) : (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12, marginTop: 16 }}>
          <Card title="Income" value={`$${summary.total_income.toFixed(2)}`} />
          <Card title="Expense" value={`$${summary.total_expense.toFixed(2)}`} />
          <Card title="Savings" value={`$${summary.savings.toFixed(2)}`} />
        </div>
      )}

      <h2 style={{ marginTop: 28 }}>Recent Transactions</h2>

      <div style={{ border: "1px solid #eee", borderRadius: 10, overflow: "hidden" }}>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead style={{ background: "#fafafa" }}>
            <tr>
              <th style={th}>Date</th>
              <th style={th}>Type</th>
              <th style={th}>Amount</th>
              <th style={th}>Merchant</th>
              <th style={th}>Notes</th>
            </tr>
          </thead>
          <tbody>
            {txns.map((t) => (
              <tr key={t.id}>
                <td style={td}>{t.txn_date}</td>
                <td style={td}>{t.txn_type}</td>
                <td style={td}>${Number(t.amount).toFixed(2)}</td>
                <td style={td}>{t.merchant || "-"}</td>
                <td style={td}>{t.notes || "-"}</td>
              </tr>
            ))}
            {txns.length === 0 && (
              <tr>
                <td style={td} colSpan={5}>No transactions yet.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function Card({ title, value }) {
  return (
    <div style={{ border: "1px solid #eee", borderRadius: 12, padding: 16 }}>
      <div style={{ color: "#666", fontSize: 14 }}>{title}</div>
      <div style={{ fontSize: 24, fontWeight: 700, marginTop: 8 }}>{value}</div>
    </div>
  );
}

const th = { textAlign: "left", padding: "10px 12px", fontSize: 14, color: "#666" };
const td = { padding: "10px 12px", borderTop: "1px solid #eee", fontSize: 14 };

