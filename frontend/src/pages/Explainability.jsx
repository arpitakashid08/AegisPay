import Topbar from "../components/Topbar";

function scoreClass(score) {
  const value = Number(score || 0);

  if (value >= 75) return "critical";
  if (value >= 45) return "high";
  if (value >= 25) return "medium";

  return "low";
}

function formatMoney(value) {
  if (
    value === null ||
    value === undefined ||
    value === ""
  ) {
    return "—";
  }

  const number = Number(value);

  if (Number.isNaN(number)) {
    return "—";
  }

  return `₹${number.toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

function formatScore(value) {
  const number = Number(value || 0);

  if (Number.isNaN(number)) {
    return "0.00";
  }

  return number.toFixed(2);
}

function DataRow({ label, value }) {
  return (
    <div className="explain-data-row">
      <span>{label}</span>

      <strong>
        {value === null ||
        value === undefined ||
        value === ""
          ? "—"
          : value}
      </strong>
    </div>
  );
}

function RiskBar({
  label,
  value,
  description,
}) {
  const numericValue = Number(value || 0);

  return (
    <div className="explain-risk-row">

      <div className="explain-risk-top">

        <div>
          <span className="explain-risk-label">
            {label}
          </span>

          <small>
            {description}
          </small>
        </div>

        <strong>
          {formatScore(numericValue)}
        </strong>

      </div>

      <div className="explain-risk-track">

        <div
          className={`explain-risk-fill ${scoreClass(
            numericValue
          )}`}
          style={{
            width: `${Math.min(
              Math.max(numericValue, 0),
              100
            )}%`,
          }}
        />

      </div>

    </div>
  );
}

export default function Explainability({
  result,
  setPage,
}) {

  /*
   * Fallback to sessionStorage.
   * This means Explainability works even if
   * App did not pass a result.
   */

  let investigation = result || null;

  if (!investigation) {
    try {
      const saved =
        sessionStorage.getItem(
          "aegispay_investigation"
        );

      if (saved) {
        investigation = JSON.parse(saved);
      }
    } catch (error) {
      console.error(
        "Explainability storage error:",
        error
      );
    }
  }

  if (!investigation) {
    return (
      <>
        <Topbar
          eyebrow="EXPLAINABILITY"
          title="Why AegisPay made this decision."
          description="Understand the signals behind a fraud detection decision."
        />

        <section className="explainability-page">

          <div className="explain-empty">

            <span className="eyebrow">
              EXPLAINABILITY
            </span>

            <h1>
              No investigation selected.
            </h1>

            <p>
              Run a transaction from Attack Lab
              or Transactions first.
            </p>

            <button
              className="explain-back-button"
              onClick={() => {
                if (setPage) {
                  setPage("attack");
                }
              }}
            >
              ← Go to Attack Lab
            </button>

          </div>

        </section>
      </>
    );
  }

  const details =
    investigation.details || {};

  const riskScore =
    Number(investigation.risk_score || 0);

  const fraudProbability =
    Number(
      investigation.fraud_probability || 0
    );

  const anomalyScore =
    Number(
      investigation.anomaly_score || 0
    );

  const behaviorScore =
    Number(
      investigation.behavior_score || 0
    );

  const graphRisk =
    Number(
      investigation.graph_risk || 0
    );

  const decision =
    investigation.decision ||
    "UNKNOWN";

  const riskLevel =
    investigation.risk_level ||
    "UNKNOWN";

  const explanation =
    Array.isArray(
      investigation.explanation
    )
      ? investigation.explanation
      : [];

  return (
    <>
      <Topbar
        eyebrow="TRANSACTION EXPLAINABILITY"
        title="Why AegisPay made this decision."
        description="A transparent breakdown of the fraud detection, behavioral, anomaly and network signals behind the decision."
      />

      <div className="explainability-page">

        {/* DECISION */}

        <section className="explain-decision">

          <div className="decision-left">

            <span className="eyebrow">
              AEGISPAY DECISION
            </span>

            <h2>
              {decision}
            </h2>

            <p>
              This transaction was classified
              as{" "}
              <strong>
                {riskLevel}
              </strong>{" "}
              risk.
            </p>

          </div>

          <div
            className={`decision-score ${scoreClass(
              riskScore
            )}`}
          >
            <span>
              RISK SCORE
            </span>

            <strong>
              {formatScore(riskScore)}
            </strong>

            <small>
              / 100
            </small>
          </div>

        </section>


        {/* TRANSACTION */}

        <section className="explain-section">

          <div className="explain-section-heading">

            <span className="eyebrow">
              TRANSACTION
            </span>

            <h2>
              Transaction overview
            </h2>

          </div>

          <div className="explain-summary-grid">

            <DataRow
              label="Transaction ID"
              value={
                investigation.transaction_id
              }
            />

            <DataRow
              label="User ID"
              value={details.user_id}
            />

            <DataRow
              label="Merchant ID"
              value={
                details.merchant_id
              }
            />

            <DataRow
              label="Amount"
              value={formatMoney(
                details.amount
              )}
            />

            <DataRow
              label="Merchant Risk"
              value={formatScore(
                details.merchant_risk_score
              )}
            />

            <DataRow
              label="Transactions / 10 min"
              value={
                details.transactions_last_10min
              }
            />

            <DataRow
              label="Transactions / 24 hours"
              value={
                details.transactions_last_24h
              }
            />

          </div>

        </section>


        {/* RISK SIGNALS */}

        <section className="explain-section">

          <div className="explain-section-heading">

            <span className="eyebrow">
              RISK SIGNALS
            </span>

            <h2>
              How the score was calculated
            </h2>

            <p>
              AegisPay combines multiple
              independent signals.
            </p>

          </div>

          <div className="explain-risk-container">

            <RiskBar
              label="ML FRAUD PROBABILITY"
              value={fraudProbability}
              description="Probability generated by the fraud detection model."
            />

            <RiskBar
              label="ANOMALY SCORE"
              value={anomalyScore}
              description="Measures how unusual this transaction is."
            />

            <RiskBar
              label="BEHAVIOR SCORE"
              value={behaviorScore}
              description="Measures deviation from historical user behavior."
            />

            <RiskBar
              label="NETWORK RISK"
              value={graphRisk}
              description="Measures risk from transaction relationships."
            />

          </div>

          <div className="explain-calculation">

            <div className="calculation-title">
              INTEGRATED RISK SCORE
            </div>

            <div className="calculation-formula">

              <span>
                ML Fraud <strong>× 45%</strong>
              </span>

              <span>+</span>

              <span>
                Anomaly <strong>× 20%</strong>
              </span>

              <span>+</span>

              <span>
                Behavior <strong>× 20%</strong>
              </span>

              <span>+</span>

              <span>
                Network <strong>× 15%</strong>
              </span>

              <span>=</span>

              <strong className="calculation-result">
                {formatScore(riskScore)}
              </strong>

            </div>

          </div>

        </section>


        {/* EXPLANATION */}

        <section className="explain-section">

          <div className="explain-section-heading">

            <span className="eyebrow">
              EXPLANATION
            </span>

            <h2>
              Why AegisPay flagged this
            </h2>

          </div>

          <div className="explanation-table">

            <div className="explanation-table-header">
              <span>NO.</span>
              <span>RISK INDICATOR</span>
            </div>

            {explanation.length > 0 ? (
              explanation.map(
                (reason, index) => (
                  <div
                    className="explanation-table-row"
                    key={index}
                  >
                    <span className="reason-number">
                      {String(
                        index + 1
                      ).padStart(2, "0")}
                    </span>

                    <strong>
                      {reason}
                    </strong>
                  </div>
                )
              )
            ) : (
              <div className="explanation-table-row">

                <span className="reason-number">
                  01
                </span>

                <strong>
                  No significant fraud
                  indicators detected.
                </strong>

              </div>
            )}

          </div>

        </section>


        {/* BEHAVIOR */}

        <section className="explain-section">

          <div className="explain-section-heading">

            <span className="eyebrow">
              BEHAVIORAL CONTEXT
            </span>

            <h2>
              Transaction behavior
            </h2>

          </div>

          <div className="explain-context-table">

            <DataRow
              label="Transaction amount"
              value={formatMoney(
                details.amount
              )}
            />

            <DataRow
              label="User average transaction"
              value={formatMoney(
                details.avg_user_transaction
              )}
            />

            <DataRow
              label="Transactions in last 10 minutes"
              value={
                details.transactions_last_10min
              }
            />

            <DataRow
              label="Transactions in last 24 hours"
              value={
                details.transactions_last_24h
              }
            />

            <DataRow
              label="Merchant risk score"
              value={formatScore(
                details.merchant_risk_score
              )}
            />

          </div>

        </section>


        {/* THRESHOLDS */}

        <section className="explain-section">

          <div className="explain-section-heading">

            <span className="eyebrow">
              DECISION ENGINE
            </span>

            <h2>
              Decision thresholds
            </h2>

          </div>

          <div className="threshold-grid">

            <div
              className={`threshold-item ${
                riskScore >= 75
                  ? "selected"
                  : ""
              }`}
            >
              <span>
                75 — 100
              </span>

              <strong>
                BLOCK
              </strong>

              <p>
                Critical risk.
              </p>
            </div>

            <div
              className={`threshold-item ${
                riskScore >= 45 &&
                riskScore < 75
                  ? "selected"
                  : ""
              }`}
            >
              <span>
                45 — 74.99
              </span>

              <strong>
                REVIEW
              </strong>

              <p>
                High risk.
              </p>
            </div>

            <div
              className={`threshold-item ${
                riskScore >= 25 &&
                riskScore < 45
                  ? "selected"
                  : ""
              }`}
            >
              <span>
                25 — 44.99
              </span>

              <strong>
                MEDIUM
              </strong>

              <p>
                Moderate risk.
              </p>
            </div>

            <div
              className={`threshold-item ${
                riskScore < 25
                  ? "selected"
                  : ""
              }`}
            >
              <span>
                0 — 24.99
              </span>

              <strong>
                ALLOW
              </strong>

              <p>
                Low risk.
              </p>
            </div>

          </div>

        </section>


        {/* FINAL */}

        <section className="explain-final">

          <div>

            <span className="eyebrow">
              FINAL ASSESSMENT
            </span>

            <h2>
              AegisPay decision
            </h2>

            <p>
              The detection engine produced a{" "}
              <strong>
                {formatScore(riskScore)}
              </strong>{" "}
              risk score and classified
              this transaction as{" "}
              <strong>
                {riskLevel}
              </strong>.
            </p>

          </div>

          <div
            className={`final-decision ${scoreClass(
              riskScore
            )}`}
          >
            {decision}
          </div>

        </section>

      </div>
    </>
  );
}