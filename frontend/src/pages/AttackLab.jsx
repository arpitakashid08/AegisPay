import { useState } from "react";
import Topbar from "../components/Topbar";

const API_URL =
  "http://127.0.0.1:8000/api/fraud/analyze";

const attacks = [
  {
    name: "Account Takeover",
    code: "ATO",
    description:
      "Simulate compromised credentials, a new device and abnormal account behavior.",
    payload: {
      amount: 4708.5,
      merchant_category: "electronics",
      account_age_days: 420,
      device_age_days: 8,
      location: "Pune",
      location_changed: 1,
      new_beneficiary: 1,
      transactions_last_10min: 7,
      transactions_last_24h: 23,
      failed_auth_attempts: 5,
      hour: 2,
      day_of_week: 3,
      avg_user_transaction: 1200,
      user_transaction_std: 500,
      merchant_risk_score: 0.28,
    },
  },

  {
    name: "AI Scam",
    code: "AIS",
    description:
      "Generate transaction patterns associated with AI-assisted social engineering scams.",
    payload: {
      amount: 18500,
      merchant_category: "financial_services",
      account_age_days: 680,
      device_age_days: 210,
      location: "Mumbai",
      location_changed: 0,
      new_beneficiary: 1,
      transactions_last_10min: 6,
      transactions_last_24h: 18,
      failed_auth_attempts: 2,
      hour: 1,
      day_of_week: 4,
      avg_user_transaction: 3200,
      user_transaction_std: 900,
      merchant_risk_score: 0.42,
    },
  },

  {
    name: "Synthetic Identity",
    code: "SYN",
    description:
      "Test fraud signals associated with newly created or fabricated identities.",
    payload: {
      amount: 9200,
      merchant_category: "online_services",
      account_age_days: 12,
      device_age_days: 5,
      location: "Delhi",
      location_changed: 1,
      new_beneficiary: 1,
      transactions_last_10min: 4,
      transactions_last_24h: 15,
      failed_auth_attempts: 3,
      hour: 3,
      day_of_week: 2,
      avg_user_transaction: 900,
      user_transaction_std: 300,
      merchant_risk_score: 0.55,
    },
  },

  {
    name: "Fake Merchant",
    code: "FM",
    description:
      "Simulate suspicious merchant behavior, abnormal amounts and merchant concentration.",
    payload: {
      amount: 14500,
      merchant_category: "high_risk_merchant",
      account_age_days: 800,
      device_age_days: 300,
      location: "Bengaluru",
      location_changed: 0,
      new_beneficiary: 0,
      transactions_last_10min: 5,
      transactions_last_24h: 31,
      failed_auth_attempts: 1,
      hour: 23,
      day_of_week: 6,
      avg_user_transaction: 2500,
      user_transaction_std: 700,
      merchant_risk_score: 0.88,
    },
  },

  {
    name: "Coordinated Fraud",
    code: "CF",
    description:
      "Generate connected account behavior resembling a coordinated fraud campaign.",
    payload: {
      amount: 11300,
      merchant_category: "gift_cards",
      account_age_days: 75,
      device_age_days: 20,
      location: "Mumbai",
      location_changed: 1,
      new_beneficiary: 1,
      transactions_last_10min: 9,
      transactions_last_24h: 42,
      failed_auth_attempts: 4,
      hour: 4,
      day_of_week: 5,
      avg_user_transaction: 1800,
      user_transaction_std: 450,
      merchant_risk_score: 0.76,
    },
  },
];

function formatMoney(value) {
  const number = Number(value);

  if (
    value === null ||
    value === undefined ||
    value === "" ||
    Number.isNaN(number)
  ) {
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

function scoreClass(score) {
  const value = Number(score || 0);

  if (value >= 75) return "critical";
  if (value >= 45) return "high";
  if (value >= 25) return "medium";

  return "low";
}

function RiskBar({ label, value }) {
  const number = Number(value || 0);

  return (
    <div className="risk-bar-row">

      <div className="risk-bar-heading">
        <span>{label}</span>

        <strong>
          {formatScore(number)}
        </strong>
      </div>

      <div className="risk-bar-track">

        <div
          className={`risk-bar-fill ${scoreClass(
            number
          )}`}
          style={{
            width: `${Math.min(
              Math.max(number, 0),
              100
            )}%`,
          }}
        />

      </div>

    </div>
  );
}

export default function AttackLab({
  setPage,
  setInvestigation,
}) {

  const [selectedAttack, setSelectedAttack] =
    useState(null);

  const [result, setResult] =
    useState(null);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  async function runSimulation(attack) {

    setSelectedAttack(attack);
    setResult(null);
    setError("");
    setLoading(true);

    try {

      const response = await fetch(
        API_URL,
        {
          method: "POST",

          headers: {
            "Content-Type":
              "application/json",
          },

          body: JSON.stringify(
            attack.payload
          ),
        }
      );

      if (!response.ok) {

        const text =
          await response.text();

        throw new Error(
          text ||
            `Backend returned ${response.status}`
        );
      }

      const data =
        await response.json();

      const finalResult = {
        ...data,

        transaction_id:
          data.transaction_id ||
          `LAB_${Date.now()}`,
      };

      console.log(
        "AEGISPAY RESULT:",
        finalResult
      );

      setResult(finalResult);

      try {
        sessionStorage.setItem(
          "aegispay_investigation",
          JSON.stringify(
            finalResult
          )
        );
      } catch (storageError) {
        console.error(
          "Storage error:",
          storageError
        );
      }

      if (setInvestigation) {
        setInvestigation(
          finalResult
        );
      }

    } catch (err) {

      console.error(
        "Attack Lab error:",
        err
      );

      setError(
        `Detection engine unavailable: ${
          err.message ||
          "Unable to connect to FastAPI."
        }`
      );

    } finally {

      setLoading(false);

    }
  }

  function openExplainability() {

    if (!result) {
      return;
    }

    if (setPage) {
      setPage("explain");
    }

  }

  function openReports() {

    if (!result) {
      return;
    }

    if (setPage) {
      setPage("reports");
    }

  }

  return (
    <>
      <Topbar
        eyebrow="SECURITY SIMULATION"
        title="Attack the system. Learn the signal."
        description="Generate controlled fraud scenarios and observe how AegisPay detects them."
      />

      <section className="attack-hero">

        <div className="attack-image">

          <div className="attack-overlay">

            <span>
              CONTROLLED ENVIRONMENT
            </span>

            <strong>
              ATTACK LAB
            </strong>

          </div>

        </div>

        <div className="attack-intro">

          <div className="eyebrow">
            ADVERSARIAL TESTING
          </div>

          <h2>
            Build the attack.
            <br />
            Study the response.
          </h2>

          <p>
            Test AegisPay against synthetic
            fraud scenarios without touching
            production transactions.
          </p>

        </div>

      </section>


      <section className="attack-grid">

        {attacks.map((attack) => (

          <button
            type="button"
            className={`attack-card ${
              selectedAttack?.code ===
              attack.code
                ? "active"
                : ""
            }`}
            key={attack.code}
            onClick={() =>
              runSimulation(attack)
            }
            disabled={loading}
          >

            <span className="attack-code">
              {attack.code}
            </span>

            <h3>
              {attack.name}
            </h3>

            <p>
              {attack.description}
            </p>

            <span className="attack-action">

              {loading &&
              selectedAttack?.code ===
                attack.code
                ? "Running simulation..."
                : "Run simulation →"}

            </span>

          </button>

        ))}

      </section>


      {error && (

        <section className="simulation-error">

          <span className="eyebrow">
            SIMULATION ERROR
          </span>

          <h3>
            Detection engine unavailable.
          </h3>

          <p>
            {error}
          </p>

        </section>

      )}


      {loading && (

        <section className="simulation-loading">

          <div className="loading-line" />

          <span>
            ANALYZING SYNTHETIC TRANSACTION
          </span>

          <strong>
            Running AegisPay detection pipeline...
          </strong>

        </section>

      )}


      {result && !loading && (

        <section className="simulation-result">

          <div className="result-heading">

            <div>

              <span className="eyebrow">
                SIMULATION RESULT
              </span>

              <h2>
                {selectedAttack?.name ||
                  "Fraud Analysis"}
              </h2>

              <p className="result-subtitle">
                Synthetic fraud scenario
                analyzed by the AegisPay
                detection engine.
              </p>

            </div>

            <div
              className={`risk-badge ${scoreClass(
                result.risk_score
              )}`}
            >

              <span>
                {result.risk_level ||
                  "UNKNOWN"}
              </span>

              <strong>
                {formatScore(
                  result.risk_score
                )}
              </strong>

            </div>

          </div>


          <div className="result-meta">

            <div>
              <span>
                TRANSACTION
              </span>

              <strong>
                {result.transaction_id ||
                  "—"}
              </strong>
            </div>

            <div>
              <span>
                AMOUNT
              </span>

              <strong>
                {formatMoney(
                  result.details?.amount ??
                    selectedAttack?.payload
                      ?.amount
                )}
              </strong>
            </div>

            <div>
              <span>
                USER
              </span>

              <strong>
                {result.details?.user_id ||
                  "USR_SYNTHETIC"}
              </strong>
            </div>

            <div>
              <span>
                MERCHANT RISK
              </span>

              <strong>
                {formatScore(
                  result.details
                    ?.merchant_risk_score ??
                    selectedAttack?.payload
                      ?.merchant_risk_score
                )}
              </strong>
            </div>

          </div>


          <div className="decision-panel">

            <div>

              <span className="eyebrow">
                AEGISPAY DECISION
              </span>

              <h3>
                {result.decision ||
                  "UNKNOWN"}
              </h3>

              <p>
                Risk classification:{" "}
                <strong>
                  {result.risk_level ||
                    "UNKNOWN"}
                </strong>
              </p>

            </div>

            <div
              className={`decision-mark ${scoreClass(
                result.risk_score
              )}`}
            >
              {result.decision ===
              "BLOCK"
                ? "×"
                : result.decision ===
                  "REVIEW"
                ? "!"
                : "✓"}
            </div>

          </div>


          <div className="risk-signals">

            <div className="section-label">
              RISK SIGNALS
            </div>

            <RiskBar
              label="ML FRAUD PROBABILITY"
              value={
                result.fraud_probability
              }
            />

            <RiskBar
              label="ANOMALY SCORE"
              value={
                result.anomaly_score
              }
            />

            <RiskBar
              label="BEHAVIOR SCORE"
              value={
                result.behavior_score
              }
            />

            <RiskBar
              label="NETWORK RISK"
              value={
                result.graph_risk
              }
            />

          </div>


          <div className="explanation-panel">

            <div className="section-label">
              WHY AEGISPAY FLAGGED THIS
            </div>

            <div className="reason-list">

              {Array.isArray(
                result.explanation
              ) &&
              result.explanation.length >
                0 ? (

                result.explanation.map(
                  (reason, index) => (

                    <div
                      className="reason"
                      key={index}
                    >

                      <span>
                        {String(
                          index + 1
                        ).padStart(2, "0")}
                      </span>

                      <p>
                        {reason}
                      </p>

                    </div>

                  )
                )

              ) : (

                <div className="reason">

                  <span>
                    01
                  </span>

                  <p>
                    No significant fraud
                    indicators detected.
                  </p>

                </div>

              )}

            </div>

          </div>


          <div className="context-panel">

            <div className="section-label">
              TRANSACTION CONTEXT
            </div>

            <div className="context-grid">

              <div className="context-item">
                <span>USER</span>

                <strong>
                  {result.details?.user_id ||
                    "Synthetic user"}
                </strong>
              </div>

              <div className="context-item">
                <span>MERCHANT</span>

                <strong>
                  {result.details?.merchant_id ||
                    "Synthetic merchant"}
                </strong>
              </div>

              <div className="context-item">
                <span>AMOUNT</span>

                <strong>
                  {formatMoney(
                    result.details?.amount ??
                      selectedAttack?.payload
                        ?.amount
                  )}
                </strong>
              </div>

              <div className="context-item">
                <span>
                  TRANSACTIONS / 10M
                </span>

                <strong>
                  {result.details
                    ?.transactions_last_10min ??
                    selectedAttack?.payload
                      ?.transactions_last_10min ??
                    "—"}
                </strong>
              </div>

              <div className="context-item">
                <span>
                  TRANSACTIONS / 24H
                </span>

                <strong>
                  {result.details
                    ?.transactions_last_24h ??
                    selectedAttack?.payload
                      ?.transactions_last_24h ??
                    "—"}
                </strong>
              </div>

              <div className="context-item">
                <span>
                  MERCHANT RISK
                </span>

                <strong>
                  {formatScore(
                    result.details
                      ?.merchant_risk_score ??
                      selectedAttack?.payload
                        ?.merchant_risk_score
                  )}
                </strong>
              </div>

            </div>

          </div>


          <div className="pipeline-panel">

            <div className="section-label">
              DETECTION PIPELINE
            </div>

            <div className="pipeline-grid">

              <div className="pipeline-item">
                <span>01</span>

                <strong>
                  XGBoost
                </strong>

                <p>
                  Fraud probability
                </p>
              </div>

              <div className="pipeline-item">
                <span>02</span>

                <strong>
                  Isolation Forest
                </strong>

                <p>
                  Anomaly detection
                </p>
              </div>

              <div className="pipeline-item">
                <span>03</span>

                <strong>
                  Behavioral Analysis
                </strong>

                <p>
                  User activity deviation
                </p>
              </div>

              <div className="pipeline-item">
                <span>04</span>

                <strong>
                  Network Risk
                </strong>

                <p>
                  Merchant relationship
                </p>
              </div>

            </div>

          </div>


          <div className="final-assessment">

            <div>

              <span className="eyebrow">
                FINAL ASSESSMENT
              </span>

              <h3>
                {result.decision ||
                  "UNKNOWN"}
              </h3>

              <p>
                AegisPay produced a{" "}
                <strong>
                  {formatScore(
                    result.risk_score
                  )}
                </strong>{" "}
                risk score.
              </p>

            </div>

            <div
              className={`final-score ${scoreClass(
                result.risk_score
              )}`}
            >

              {formatScore(
                result.risk_score
              )}

              <small>
                /100
              </small>

            </div>

          </div>


          {/* ACTIONS */}

          <div
            style={{
              display: "flex",
              gap: "12px",
              marginTop: "24px",
              flexWrap: "wrap",
            }}
          >

            <button
              type="button"
              className="primary-button"
              onClick={
                openExplainability
              }
            >
              View explainability →
            </button>

            <button
              type="button"
              className="secondary-button"
              onClick={
                openReports
              }
            >
              Open report →
            </button>

          </div>

        </section>

      )}

    </>
  );
}