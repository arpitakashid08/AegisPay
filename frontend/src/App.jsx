import { useState } from "react";

import Sidebar from "./components/Sidebar";

import Dashboard from "./pages/Dashboard";
import Transactions from "./pages/Transactions";
import Network from "./pages/Network";
import AttackLab from "./pages/AttackLab";
import Campaigns from "./pages/Campaigns";
import Explainability from "./pages/Explainability";
import RiskEngine from "./pages/RiskEngine";
import Reports from "./pages/Reports";

import "./index.css";

function App() {

  const [page, setPage] =
    useState("dashboard");

  const [investigation, setInvestigation] =
    useState(() => {

      try {

        const saved =
          sessionStorage.getItem(
            "aegispay_investigation"
          );

        return saved
          ? JSON.parse(saved)
          : null;

      } catch {
        return null;
      }

    });


  function saveInvestigation(result) {

    setInvestigation(result);

    try {

      sessionStorage.setItem(
        "aegispay_investigation",
        JSON.stringify(result)
      );

    } catch (error) {

      console.error(
        "Could not save investigation:",
        error
      );

    }
  }


  function renderPage() {

    switch (page) {

      case "dashboard":
        return (
          <Dashboard
            setPage={setPage}
          />
        );

      case "transactions":
        return (
          <Transactions
            setPage={setPage}
            setInvestigation={
              saveInvestigation
            }
          />
        );

      case "network":
        return (
          <Network
            setPage={setPage}
            investigation={
              investigation
            }
          />
        );

      case "attack":
        return (
          <AttackLab
            setPage={setPage}
            setInvestigation={
              saveInvestigation
            }
          />
        );

      case "campaigns":
        return (
          <Campaigns
            setPage={setPage}
            setInvestigation={
              saveInvestigation
            }
          />
        );

      case "explain":
        return (
          <Explainability
            result={
              investigation
            }
            setPage={setPage}
          />
        );

      case "risk":
        return (
          <RiskEngine
            setPage={setPage}
          />
        );

      case "reports":
        return (
          <Reports
            result={
              investigation
            }
            setPage={setPage}
          />
        );

      default:
        return (
          <Dashboard
            setPage={setPage}
          />
        );
    }
  }


  return (
    <div className="app-shell">

      <Sidebar
        page={page}
        setPage={setPage}
      />

      <main className="main-content">
        {renderPage()}
      </main>

    </div>
  );
}

export default App;
