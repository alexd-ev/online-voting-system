const candidates = [
    { id: "Java", textId: "Javatext" },
    { id: "C/C++", textId: "C/C++text" },
    { id: "Python", textId: "Pythontext" },
    { id: "OCaml", textId: "OCamltext" },
    { id: "PDDL", textId: "PDDLtext" },
    { id: "Prolog", textId: "Prologtext" },
    { id: "Answer Set Programming", textId: "Answer Set Programmingtext" },
    { id: "PHP", textId: "PHPtext" }
];

// Replace this with your actual AWS API Gateway Invoke URL
const API_URL = "<your_api_gateway_endpoint_url>"; // Example: "https://your-api-id.execute-api.region.amazonaws.com"
let voteChart = null;

function extractCount(data) {
    if (!data) return 0;
    if (typeof data.count === "number") return data.count;
    if (data.body) {
        const parsed = typeof data.body === "string" ? JSON.parse(data.body) : data.body;
        if (typeof parsed.count === "number") return parsed.count;
    }
    console.warn("Unexpected API response format:", data);
    return 0;
}

// Fetch current vote counts for all candidates
async function loadVotes() {
    try {
        const requests = candidates.map(candidate =>
            fetch(API_URL, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ id: candidate.id, type: "get" })
            })
                .then(res => res.json())
                .then(data => {
                    document.getElementById(candidate.textId).value = extractCount(data);
                })
        );

        await Promise.all(requests);
        renderChart();
    } catch (err) {
        console.error("Error loading votes:", err);
    }
}

// Submit a vote for a specific candidate
async function castVote(candidateId) {
    const voteButtons = document.querySelectorAll(".vote-btn");
    voteButtons.forEach(btn => {
        btn.disabled = true;
    });

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id: candidateId, type: "update" })
        });
        const data = await response.json();

        const target = candidates.find(c => c.id === candidateId);
        if (target) {
            document.getElementById(target.textId).value = extractCount(data);
        }

        renderChart();
    } catch (err) {
        console.error("Error submitting vote:", err);
    } finally {
        // Always re-enable buttons after the request completes
        voteButtons.forEach(btn => {
            btn.disabled = false;
        });
    }
}

// Create or update the Chart.js bar chart
function renderChart() {
    const counts = candidates.map(c => Number(document.getElementById(c.textId).value) || 0);

    if (voteChart) {
        voteChart.data.datasets[0].data = counts;
        voteChart.update();
        return;
    }

    const ctx = document.getElementById("bar-chart").getContext("2d");
    voteChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: candidates.map(c => c.id),
            datasets: [{
                label: "Number of votes",
                backgroundColor: [
                    "#dc3545", "#0d6efd", "#ffc107", "#198754",
                    "#6f42c1", "#fd7e14", "#20c997", "#0dcaf0"
                ],
                data: counts
            }]
        },
        options: {
            legend: { display: false },
            scales: {
                yAxes: [{
                    ticks: { beginAtZero: true, stepSize: 1 }
                }]
            }
        }
    });
}

// Attach event listeners and load initial data once the DOM is ready
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".vote-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            const candidateId = btn.getAttribute("data-id");
            castVote(candidateId);
        });
    });

    document.getElementById("refresh-btn").addEventListener("click", loadVotes);

    loadVotes();
});
