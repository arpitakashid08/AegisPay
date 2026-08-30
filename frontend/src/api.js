const API_BASE = "http://127.0.0.1:8000";

async function request(endpoint, options = {}) {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  let data;

  try {
    data = await response.json();
  } catch {
    data = {};
  }

  if (!response.ok) {
    throw new Error(
      data.detail ||
        data.message ||
        `API request failed: ${response.status}`
    );
  }

  return data;
}

export async function analyzeTransaction(transaction) {
  return request("/api/fraud/analyze", {
    method: "POST",
    body: JSON.stringify(transaction),
  });
}

export async function getFraudStatus() {
  return request("/api/fraud/status");
}

export async function getTransactions(limit = 50) {
  return request(`/api/transactions/?limit=${limit}`);
}

export async function analyzeTransactionFromTransactions(transaction) {
  return request("/api/transactions/analyze", {
    method: "POST",
    body: JSON.stringify(transaction),
  });
}

export async function getTransactionStatus() {
  return request("/api/transactions/status");
}

export async function getCampaigns(limit = 50) {
  return request(`/api/campaigns/?limit=${limit}`);
}

export async function getCampaignStatus() {
  return request("/api/campaigns/status");
}