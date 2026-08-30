import { useState } from "react";
import Topbar from "../components/Topbar";

const API = "http://127.0.0.1:8000";

const campaigns = [
  ["CAM_0001", 7, 7, "₹5,294", "78.79", "HIGH"],
  ["CAM_0002", 6, 6, "₹4,382", "78.34", "HIGH"],
  ["CAM_0003", 6, 6, "₹11,758", "80.10", "CRITICAL"],
  ["CAM_0004", 10, 10, "₹5,531", "80.26", "CRITICAL"],
  ["CAM_0005", 5, 5, "₹5,628", "79.49", "HIGH"],
];

export default function Campaigns() {
  const [selectedCampaign, setSelectedCampaign] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function investigateCampaign(campaignId) {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API}/api/campaigns/?limit=50`
      );

      if (!response.ok) {
        throw new Error("Unable to fetch campaign data.");
      }

      const data = await response.json();

      // Backend may return either an array
      // or an object containing campaigns.
      const list = Array.isArray(data)
        ? data
        : data.campaigns || data.data || [];

      const backendCampaign = list.find(
        (item) =>
          item.campaign_id === campaignId ||
          item.id === campaignId ||
          item.campaign === campaignId
      );

      const localCampaign = campaigns.find(
        (item) => item[0] === campaignId
      );

      setSelectedCampaign({
        campaign_id: campaignId,

        accounts:
          backendCampaign?.accounts ??
          localCampaign?.[1] ??
          0,

        transactions:
          backendCampaign?.transactions ??
          localCampaign?.[2] ??
          0,

        average_amount:
          backendCampaign?.avg_amount ??
          backendCampaign?.average_amount ??
          localCampaign?.[3] ??
          "—",

        graph_risk:
          backendCampaign?.graph_risk ??
          localCampaign?.[4] ??
          "—",

        risk_level:
          backendCampaign?.risk_level ??
          backendCampaign?.level ??
          localCampaign?.[5] ??
          "HIGH",

        raw: backendCampaign || localCampaign,
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <Topbar
        eyebrow="COORDINATED FRAUD"
        title="Campaigns, not just transactions."
        description="Identify clusters of accounts behaving together across merchants and time."
      />

      <section className="campaign-feature">
        <div>
          <div className="eyebrow">
            MOST SIGNIFICANT CAMPAIGN
          </div>

          <h2>CAM_0004</h2>

          <p>
            Ten accounts connected through a common
            merchant relationship with highly similar
            transaction behavior.
          </p>
        </div>

        <div className="campaign-score">
          <span>NETWORK RISK</span>
          <strong>80.26</strong>
        </div>
      </section>

      {error && (
        <div className="simulation-error">
          <strong>Investigation Error</strong>
          <p>{error}</p>
          <small>
            Make sure FastAPI is running on port 8000.
          </small>
        </div>
      )}

      <section className="table-panel">
        <div className="table-header campaign-table">
          <span>CAMPAIGN</span>
          <span>ACCOUNTS</span>
          <span>TRANSACTIONS</span>
          <span>AVG AMOUNT</span>
          <span>GRAPH RISK</span>
          <span>LEVEL</span>
          <span></span>
        </div>

        {campaigns.map((campaign) => (
          <div
            className="transaction-row campaign-table"
            key={campaign[0]}
          >
            <strong className="mono">
              {campaign[0]}
            </strong>

            <span>{campaign[1]}</span>

            <span>{campaign[2]}</span>

            <span>{campaign[3]}</span>

            <strong>{campaign[4]}</strong>

            <span
              className={`decision ${campaign[5].toLowerCase()}`}
            >
              {campaign[5]}
            </span>

            <button
              className="investigate-btn"
              onClick={() =>
                investigateCampaign(campaign[0])
              }
              disabled={loading}
            >
              {loading
                ? "Investigating..."
                : "Investigate →"}
            </button>
          </div>
        ))}
      </section>

      {selectedCampaign && (
        <section className="investigation-panel">
          <div className="investigation-header">
            <div>
              <div className="eyebrow">
                CAMPAIGN INVESTIGATION
              </div>

              <h2>
                {selectedCampaign.campaign_id}
              </h2>
            </div>

            <button
              className="close-btn"
              onClick={() =>
                setSelectedCampaign(null)
              }
            >
              Close ×
            </button>
          </div>

          <div className="investigation-grid">
            <div>
              <span>CONNECTED ACCOUNTS</span>
              <strong>
                {selectedCampaign.accounts}
              </strong>
            </div>

            <div>
              <span>TRANSACTIONS</span>
              <strong>
                {selectedCampaign.transactions}
              </strong>
            </div>

            <div>
              <span>AVERAGE AMOUNT</span>
              <strong>
                {selectedCampaign.average_amount}
              </strong>
            </div>

            <div>
              <span>GRAPH RISK</span>
              <strong>
                {selectedCampaign.graph_risk}
              </strong>
            </div>
          </div>

          <div className="investigation-analysis">
            <div className="eyebrow">
              NETWORK ASSESSMENT
            </div>

            <h3>
              {selectedCampaign.risk_level} RISK CAMPAIGN
            </h3>

            <p>
              AegisPay identified coordinated behaviour
              across connected accounts and transaction
              activity. The campaign should be reviewed
              as a network rather than as isolated
              transactions.
            </p>
          </div>
        </section>
      )}
    </>
  );
}