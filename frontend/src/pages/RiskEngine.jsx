import Topbar from "../components/Topbar";

const engines = [
  {
    number: "01",
    name: "XGBoost",
    score: "50%",
    description:
      "Supervised fraud probability from transaction features.",
  },
  {
    number: "02",
    name: "Isolation Forest",
    score: "25%",
    description:
      "Unsupervised anomaly detection for unusual behavior.",
  },
  {
    number: "03",
    name: "Behavior Engine",
    score: "25%",
    description:
      "Behavioral risk based on transaction patterns.",
  },
  {
    number: "04",
    name: "Graph Intelligence",
    score: "NETWORK",
    description:
      "Relationship-level detection for coordinated fraud campaigns.",
  },
];

export default function RiskEngine() {
  return (
    <>
      <Topbar
        eyebrow="DECISION ENGINE"
        title="Multiple signals. One decision."
        description="AegisPay combines independent intelligence layers into a unified risk score."
      />

      <section className="engine-visual">
        <div className="engine-core">
          <span>FINAL</span>
          <strong>19.79</strong>
          <small>RISK SCORE</small>
        </div>

        <div className="engine-ring r1" />
        <div className="engine-ring r2" />
        <div className="engine-ring r3" />
      </section>

      <section className="engine-list">
        {engines.map((engine) => (
          <div className="engine-row" key={engine.number}>
            <span>{engine.number}</span>

            <div>
              <h3>{engine.name}</h3>
              <p>{engine.description}</p>
            </div>

            <strong>{engine.score}</strong>
          </div>
        ))}
      </section>

      <div className="decision-thresholds">
        <div>
          <span>0–44</span>
          <strong>ALLOW</strong>
        </div>

        <div>
          <span>45–74</span>
          <strong>REVIEW</strong>
        </div>

        <div>
          <span>75–100</span>
          <strong>BLOCK</strong>
        </div>
      </div>
    </>
  );
}