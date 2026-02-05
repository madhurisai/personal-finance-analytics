import { useEffect, useState } from "react";
import {
  getSummary,
  getTransactions,
  getRecurring,
  getAnomalies,
  uploadCsv,
} from "./api/client";

export default function App() {
  const userId = 1; // later you can replace with login
  const month = 2;
  const year = 2026;

  const [summary, setSummary] = useState(null);
  const [txns, setTxns] = useState([]);
  const [recurring, setRecurring] = useState([]);
  const [anomalies, setAnomalies] = useState([]);
  const [uploadMsg, setUploadMsg] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        setError("");
        const s = await getSummary(userId, month, year);
        const t = await getTransactions(userId);
        const r = await getRecurring(userId, 3);
        const a = await getAnomalies(userId, 2, 30);

        setSummary(s);
        setTxns(t.slice(0, 10));
        setRecurring(r);
        setAnomalies(a);
      } catch (e) {
        setError(e.message || "Something went wrong");
      }
    }
    load();
  }, []);

  return (
    <div
      style={{
        fontFamily: "system-ui",
        padding: 24,
        maxWidth: 950,
        margin: "0 auto",
      }}
    >
      <h1>Personal Finance Dashboard</h1>
      <p style={{ color: "#555" }}>
        User {userId} • {month}/{year}
      </p>

      {error && (
        <div
          style={{
            background: "#fee",
            padding: 12,
            borderRadius: 8,
            marginBottom: 12,
          }}
        >
          {error}
        </div>
      )}

      {!summary ? (
        <p>Loading summary...</p>
      ) : (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(3, 1fr)",
            gap: 12,
            marginTop: 16,
          }}
        >
          <Card title="Income" value={'$${summary.total_income.toFixed(2)}'} />
          <Card title="Expense" value={'$${summary.total_expense.toFixed(2)}'} />
          <Card title="Savings" value={'$${summary.savings.toFixed(2)}'} />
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
                <td style={td} colSpan={5}>
                  No transactions yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <h2 style={{ marginTop: 28 }}>Recurring / Subscriptions</h2>
      <div style={{ border: "1px solid #eee", borderRadius: 10, padding: 12 }}>
        {recurring.length === 0 ? (
          <p>No recurring merchants found yet (need repeats across months).</p>
        ) : (
          <ul style={{ margin: 0, paddingLeft: 18 }}>
            {recurring.slice(0, 10).map((x) => (
              <li key={x.merchant} style={{ marginBottom: 6 }}>
                <b>{x.merchant}</b> — {x.active_months} months • avg $
                {x.avg_monthly_spend.toFixed(2)}/mo • total $
                {x.total_spent.toFixed(2)}
              </li>
            ))}
          </ul>
        )}
      </div>

      <h2 style={{ marginTop: 28 }}>Spending Anomalies</h2>
      <div style={{ border: "1px solid #eee", borderRadius: 10, padding: 12 }}>
        {anomalies.length === 0 ? (
          <p>No anomalies detected in the last 30 days.</p>
        ) : (
          <ul style={{ margin: 0, paddingLeft: 18 }}>
            {anomalies.map((x) => (
              <li key={x.day} style={{ marginBottom: 6 }}>
                <b>{x.day}</b>: spent ${x.day_spend.toFixed(2)} (avg $
                {x.avg_daily_spend.toFixed(2)})
              </li>
            ))}
          </ul>
        )}
      </div>

      <h2 style={{ marginTop: 28 }}>CSV Import</h2>
      <div style={{ border: "1px solid #eee", borderRadius: 10, padding: 12 }}>
        <input
          type="file"
          accept=".csv"
          onChange={async (e) => {
            const file = e.target.files?.[0];
            if (!file) return;

            try {
              setUploadMsg("Uploading...");
              const res = await uploadCsv(userId, file);
              setUploadMsg(
                'Inserted: ${res.inserted}. Errors: ${res.errors?.length || 0}'
              );
              // Optional: refresh transactions after upload
              const t = await getTransactions(userId);
              setTxns(t.slice(0, 10));
            } catch (err) {
              setUploadMsg(err.message || "Upload failed");
            }
          }}
        />
        {uploadMsg && <p style={{ marginTop: 10 }}>{uploadMsg}</p>}
        <p style={{ color: "#666", fontSize: 13, marginTop: 8 }}>
          CSV columns: txn_date, amount, txn_type, merchant, notes, category_id(optional)
        </p>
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