let chartInstances = {};

document.addEventListener("DOMContentLoaded", () => {
    initVarianceChart();
    initShapChart();
});

function switchTab(tabId) {
    document.querySelectorAll(".tab-content").forEach(el => el.classList.add("hidden"));
    document.querySelectorAll(".tab-button").forEach(el => el.classList.remove("active"));

    const target = document.getElementById(tabId);
    if (target) target.classList.remove("hidden");

    const btn = document.getElementById(`btn-${tabId}`);
    if (btn) btn.classList.add("active");

    Object.values(chartInstances).forEach(c => c.resize());
}

function initVarianceChart() {
    const ctx = document.getElementById("varianceChart").getContext("2d");
    chartInstances.variance = new Chart(ctx, {
        type: "bar",
        data: {
            labels: ["0.0% (Exact Match)", "<0.1% Variance", "0.1% - 0.3%", "0.3% - 0.5% (SLA Limit)", ">0.5% (Flagged)"],
            datasets: [{
                label: "Transaction Count",
                data: [142500, 4800, 1120, 380, 120],
                backgroundColor: [
                    "rgba(52, 211, 153, 0.8)",
                    "rgba(56, 189, 248, 0.8)",
                    "rgba(129, 140, 248, 0.8)",
                    "rgba(251, 191, 36, 0.8)",
                    "rgba(239, 68, 68, 0.8)"
                ],
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { ticks: { color: "#94a3b8" }, grid: { display: false } },
                y: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(51, 65, 85, 0.25)" } }
            }
        }
    });
}

function initShapChart() {
    const ctx = document.getElementById("shapChart").getContext("2d");
    chartInstances.shap = new Chart(ctx, {
        type: "bar",
        data: {
            labels: ["velocity_1h", "amount ($)", "cross_border", "hour_of_day"],
            datasets: [{
                label: "SHAP Impact Value (+ Risk / - Safe)",
                data: [+0.48, +0.32, +0.18, -0.05],
                backgroundColor: [
                    "rgba(239, 68, 68, 0.8)",
                    "rgba(245, 158, 11, 0.8)",
                    "rgba(56, 189, 248, 0.8)",
                    "rgba(52, 211, 153, 0.8)"
                ],
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(51, 65, 85, 0.25)" } },
                y: { ticks: { color: "#f8fafc" }, grid: { display: false } }
            }
        }
    });
}
