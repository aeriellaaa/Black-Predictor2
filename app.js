const btn = document.getElementById('simulate-btn');
const riskText = document.getElementById('risk-level');
const timeText = document.getElementById('time-window');

btn.addEventListener('click', () => {
    // 1. Loading state
    btn.innerText = "Analyzing Power Grid Data...";
    btn.disabled = true;

    setTimeout(() => {
        // 2. Change the data to show a "Prediction"
        riskText.innerText = "HIGH (87%)";
        riskText.classList.replace('text-yellow-500', 'text-red-500');

        timeText.innerText = "Tonight @ 9:15 PM";
        timeText.classList.add('text-red-400');

        btn.innerText = "Scan Complete - Alert Sent";
        btn.classList.replace('bg-cyan-600', 'bg-red-600');

        alert("CRITICAL: Potential Blackout detected in Sector 7!");
    }, 2000);
});