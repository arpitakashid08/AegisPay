export default function Topbar({ eyebrow, title, description }) {
  return (
    <header className="topbar">
      <div>
        <div className="eyebrow">
          {eyebrow}
        </div>

        <h1>{title}</h1>

        {description && (
          <p>{description}</p>
        )}
      </div>

      <div className="topbar-right">
        <div className="live-status">
          <span />
          LIVE
        </div>

        <div className="profile">
          AP
        </div>
      </div>
    </header>
  );
}