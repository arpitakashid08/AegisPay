import Topbar from "../components/Topbar";

export default function Dashboard({ setPage }) {
  return (
    <>
      <Topbar
        eyebrow="AEGISPAY / OVERVIEW"
        title="Intelligence that protects."
        description="A unified view of transaction risk, behavioral anomalies and coordinated fraud networks."
      />

      <section className="hero-panel">
        <div className="hero-copy">
          <div className="eyebrow">
            FRAUD INTELLIGENCE
          </div>

          <h2>
            See the signal
            <br />
            behind every transaction.
          </h2>

          <p>
            AegisPay combines machine learning,
            behavioral analysis and graph intelligence
            to identify suspicious activity before it
            becomes a larger campaign.
          </p>

          <button
            className="primary-button"
            onClick={() => setPage("network")}
          >
            Explore network intelligence →
          </button>
        </div>

        <div className="network-art">
          <div className="orbit orbit-one" />
          <div className="orbit orbit-two" />
          <div className="orbit orbit-three" />

          <div className="network-center">
            <span>AEGIS</span>
            <strong>96.4</strong>
            <small>NETWORK RISK</small>
          </div>

          <div className="network-node n1" />
          <div className="network-node n2" />
          <div className="network-node n3" />
          <div className="network-node n4" />
          <div className="network-node n5" />
        </div>
      </section>

      <section className="metric-row">
        <div className="metric">
          <span>TRANSACTIONS ANALYZED</span>
          <strong>100,000</strong>
          <small>Current dataset</small>
        </div>

        <div className="metric">
          <span>HIGH RISK</span>
          <strong>9,983</strong>
          <small>Requires attention</small>
        </div>

        <div className="metric">
          <span>CAMPAIGNS DETECTED</span>
          <strong>7</strong>
          <small>Coordinated networks</small>
        </div>

        <div className="metric">
          <span>AVG RISK</span>
          <strong>19.79</strong>
          <small>Out of 100</small>
        </div>
      </section>

      <section className="split-section">
        <div className="section-heading">
          <div>
            <div className="eyebrow">
              DECISION INTELLIGENCE
            </div>
            <h3>What AegisPay sees.</h3>
          </div>
        </div>

        <div className="decision-list">
          <div>
            <span className="decision-number">01</span>
            <div>
              <strong>Machine learning</strong>
              <p>
                XGBoost estimates transaction fraud probability.
              </p>
            </div>
          </div>

          <div>
            <span className="decision-number">02</span>
            <div>
              <strong>Behavioral anomalies</strong>
              <p>
                Isolation Forest identifies unusual transaction behavior.
              </p>
            </div>
          </div>

          <div>
            <span className="decision-number">03</span>
            <div>
              <strong>Network relationships</strong>
              <p>
                Graph intelligence reveals coordinated activity across accounts.
              </p>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}