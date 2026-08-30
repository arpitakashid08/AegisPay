const menu = [
  {
    id: "dashboard",
    label: "Overview",
    icon: "◌",
  },
  {
    id: "transactions",
    label: "Transactions",
    icon: "↗",
  },
  {
    id: "network",
    label: "Network Intelligence",
    icon: "⌘",
  },
  {
    id: "attack",
    label: "Attack Lab",
    icon: "△",
  },
  {
    id: "campaigns",
    label: "Campaigns",
    icon: "◎",
  },
  {
    id: "explain",
    label: "Explainability",
    icon: "≋",
  },
  {
    id: "risk",
    label: "Risk Engine",
    icon: "◇",
  },
  {
    id: "reports",
    label: "Reports",
    icon: "▤",
  },
];

export default function Sidebar({ page, setPage }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">
          A
        </div>

        <div>
          <div className="brand-name">AEGISPAY</div>
          <div className="brand-subtitle">
            Financial intelligence
          </div>
        </div>
      </div>

      <div className="nav-label">
        INTELLIGENCE
      </div>

      <nav>
        {menu.map((item) => (
          <button
            key={item.id}
            className={`nav-item ${
              page === item.id ? "active" : ""
            }`}
            onClick={() => setPage(item.id)}
          >
            <span className="nav-icon">
              {item.icon}
            </span>

            <span>{item.label}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="system-status">
          <span className="status-dot" />
          Detection systems operational
        </div>

        <div className="version">
          AegisPay ML v3
        </div>
      </div>
    </aside>
  );
}