import Topbar from "../components/Topbar";

export default function Network({ setPage }) {
  return (
    <>
      <Topbar
        eyebrow="GRAPH INTELLIGENCE"
        title="Fraud is rarely isolated."
        description="AegisPay maps relationships between accounts, merchants and transactions to uncover coordinated behavior."
      />

      <section className="network-page">

        <div className="graph-large">

          <div className="graph-title">
            LIVE FRAUD NETWORK
          </div>

          <div className="graph-lines">
            <div className="line l1" />
            <div className="line l2" />
            <div className="line l3" />
            <div className="line l4" />
            <div className="line l5" />
          </div>

          <div className="graph-node center-node">
            MERCHANT
            <strong>075B30</strong>
          </div>

          <div className="graph-node account a1">
            USR_07429
          </div>

          <div className="graph-node account a2">
            USR_02444
          </div>

          <div className="graph-node account a3">
            USR_08917
          </div>

          <div className="graph-node account a4">
            USR_00105
          </div>

          <div className="graph-node account a5">
            USR_09623
          </div>

        </div>

        <aside className="network-analysis">

          <div className="eyebrow">
            CAM_0007
          </div>

          <h3>
            Coordinated fraud
          </h3>

          <div className="big-score">
            96.38
            <small>/100</small>
          </div>

          <div className="analysis-item">
            <span>
              Merchant concentration
            </span>

            <strong>
              100%
            </strong>
          </div>

          <div className="analysis-item">
            <span>
              Amount similarity
            </span>

            <strong>
              92.6%
            </strong>
          </div>

          <div className="analysis-item">
            <span>
              Temporal clustering
            </span>

            <strong>
              100%
            </strong>
          </div>

          <div className="analysis-item">
            <span>
              Campaign signal
            </span>

            <strong>
              100%
            </strong>
          </div>

          <button
            className="primary-button"
            onClick={() => {
              if (setPage) {
                setPage("campaigns");
              }
            }}
          >
            Investigate campaign →
          </button>

        </aside>

      </section>
    </>
  );
}