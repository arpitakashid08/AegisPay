# AegisPay

AegisPay is an AI-powered fraud detection and financial intelligence platform designed to detect suspicious transactions, identify coordinated fraud patterns, explain fraud decisions, and provide investigators with actionable intelligence.

The platform combines machine learning, anomaly detection, behavioral analysis, and network intelligence into a unified fraud detection pipeline.

AegisPay also includes an Attack Lab that allows users to simulate controlled fraud scenarios and observe how the detection engine responds.

---

## Overview

Financial fraud is rarely identified through a single signal.

A transaction may appear normal when evaluated individually but become suspicious when factors such as transaction velocity, unusual behavior, merchant risk, account characteristics, location changes, and network relationships are considered together.

AegisPay addresses this by combining multiple detection layers:

- Machine Learning Fraud Detection
- Anomaly Detection
- Behavioral Analysis
- Network Risk Analysis
- Rule-based Decision Engine
- Explainability
- Fraud Investigation Reports
- Fraud Campaign Intelligence
- Adversarial Attack Simulation

The final result is a risk score and decision that can be used to determine whether a transaction should be allowed, reviewed, or blocked.

---

## Key Features

### Transaction Fraud Detection

Analyze individual transactions using multiple fraud signals.

The system evaluates factors including:

- Transaction amount
- Merchant category
- Account age
- Device age
- Location changes
- New beneficiaries
- Transaction velocity
- Failed authentication attempts
- Transaction timing
- Historical user transaction behavior
- Merchant risk

---

### AI Fraud Detection

The machine learning layer produces a fraud probability for each transaction.

AegisPay can combine this probability with additional signals before producing the final risk score.

---

### Anomaly Detection

AegisPay identifies transactions that deviate significantly from normal transaction patterns.

The anomaly layer can detect unusual:

- Transaction amounts
- Transaction frequency
- User behavior
- Timing
- Merchant interactions

---

### Behavioral Analysis

The behavioral layer compares the current transaction against historical user behavior.

This helps identify situations such as:

- Sudden spending spikes
- Unusual transaction frequency
- Abnormal transaction timing
- Unusual merchant activity
- Changes from established transaction patterns

---

### Network Intelligence

Fraud often involves multiple connected accounts rather than a single transaction.

AegisPay represents relationships between:

- Users
- Accounts
- Merchants
- Transactions
- Fraud campaigns

This allows the system to identify coordinated activity and suspicious clusters.

---

### Campaign Detection

The platform can identify groups of transactions that may belong to the same fraud campaign.

Campaign signals can include:

- Merchant concentration
- Similar transaction amounts
- Temporal clustering
- Shared behavioral patterns
- Connected accounts

---

### Explainability

AegisPay provides an explanation for why a transaction was classified as risky.

The Explainability interface displays:

- Final risk score
- Fraud probability
- Anomaly score
- Behavioral score
- Network risk
- Transaction context
- Risk indicators
- Decision thresholds
- Final decision

This makes the detection process easier to understand and investigate.

---

### Attack Lab

Attack Lab provides a controlled environment for testing the fraud detection engine.

Available synthetic scenarios include:

- Account Takeover
- AI Scam
- Synthetic Identity
- Fake Merchant
- Coordinated Fraud

Each scenario sends a synthetic transaction to the fraud detection API and displays the resulting detection signals.

No production transactions are affected.

---

### Investigation Reports

AegisPay generates investigation reports from analyzed transactions.

Reports contain:

- Transaction ID
- Decision
- Risk level
- Risk score
- Transaction details
- Merchant risk
- Transaction velocity
- Fraud probability
- Anomaly score
- Behavioral score
- Network risk
- Explanation
- Detection pipeline

Reports can be exported locally for further analysis.

---

## Risk Decision Model

AegisPay uses a unified risk score to classify transactions.

The current decision thresholds are:

| Risk Score | Classification | Decision |
|------------|----------------|----------|
| 0 - 24.99 | Low | ALLOW |
| 25 - 44.99 | Medium | MONITOR |
| 45 - 74.99 | High | REVIEW |
| 75 - 100 | Critical | BLOCK |

The integrated risk model can combine multiple signals such as:

- ML Fraud Probability
- Anomaly Score
- Behavioral Score
- Network Risk

The Explainability interface shows how these signals contribute to the final assessment.

---

## System Architecture

The platform follows a frontend-backend architecture.

```text
                    AegisPay
                       |
          +------------+------------+
          |                         |
      Frontend                  Backend
          |                         |
       React                   FastAPI
          |                         |
          |              +----------+----------+
          |              |          |          |
          |           Fraud      Network    Campaign
          |          Engine     Intelligence Detection
          |              |
          |        +-----+-----+
          |        |     |     |
          |       ML  Anomaly Behavior
          |        |     |     |
          |        +-----+-----+
          |              |
          |        Risk Decision
          |              |
          +-------- API Response
                         |
              +----------+----------+
              |          |          |
          Dashboard   Reports   Explainability