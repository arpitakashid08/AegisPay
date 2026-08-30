import Topbar from "../components/Topbar";

const transactions = [
  {
    id: "TXN_92831",
    user: "USR_07429",
    amount: "₹8,420",
    merchant: "MERCHANT_075B30",
    risk: 94,
    decision: "BLOCK",
  },
  {
    id: "TXN_92832",
    user: "USR_02444",
    amount: "₹7,980",
    merchant: "MERCHANT_075B30",
    risk: 88,
    decision: "BLOCK",
  },
  {
    id: "TXN_92833",
    user: "USR_00105",
    amount: "₹8,150",
    merchant: "MERCHANT_075B30",
    risk: 81,
    decision: "REVIEW",
  },
  {
    id: "TXN_92834",
    user: "USR_92381",
    amount: "₹1,240",
    merchant: "MERCHANT_91A21C",
    risk: 18,
    decision: "ALLOW",
  },
];

export default function Transactions() {
  return (
    <>
      <Topbar
        eyebrow="TRANSACTION INTELLIGENCE"
        title="Every transaction tells a story."
        description="Monitor transaction-level risk decisions and investigate suspicious activity."
      />

      <div className="toolbar">
        <input
          placeholder="Search transaction, user or merchant..."
        />

        <button>All decisions</button>
        <button>All risk levels</button>
      </div>

      <section className="table-panel">
        <div className="table-header">
          <span>TRANSACTION</span>
          <span>ACCOUNT</span>
          <span>MERCHANT</span>
          <span>AMOUNT</span>
          <span>RISK</span>
          <span>DECISION</span>
        </div>

        {transactions.map((tx) => (
          <div className="transaction-row" key={tx.id}>
            <span className="mono">{tx.id}</span>
            <span className="mono">{tx.user}</span>
            <span className="mono">{tx.merchant}</span>
            <strong>{tx.amount}</strong>

            <span className="risk-value">
              {tx.risk}
            </span>

            <span
              className={`decision ${tx.decision.toLowerCase()}`}
            >
              {tx.decision}
            </span>
          </div>
        ))}
      </section>
    </>
  );
}