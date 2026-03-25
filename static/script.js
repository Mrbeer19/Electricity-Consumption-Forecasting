document.addEventListener('DOMContentLoaded', () => {
    const historyChartCtx = document.getElementById('historyChart').getContext('2d');
    const predictBtn = document.getElementById('predictBtn');
    const loading = document.getElementById('loading');
    const result = document.getElementById('result');
    const errorMsg = document.getElementById('errorMsg');
    const predictedValue = document.getElementById('predictedValue');
    const nextMonthLabel = document.getElementById('nextMonthLabel');
    const downloadBtn = document.getElementById('downloadBtn');

    let historyChart;

    // Fetch historical data on load
    function fetchDashboardData() {
        fetch('/api/data')
            .then(res => res.json())
            .then(response => {
                if(response.error) {
                    showError(response.error);
                    return;
                }
                renderChart(response.data);
                
                if (response.data && response.data.length > 0) {
                    const lastMonth = response.data[response.data.length - 1].Month;
                    let [y, m] = lastMonth.split('-').map(Number);
                    if (m === 12) {
                        y++; m = 1;
                    } else {
                        m++;
                    }
                    const newMonthStr = `${y}-${m.toString().padStart(2, '0')}`;
                    const newMonthInput = document.getElementById('newMonth');
                    if (newMonthInput) newMonthInput.value = newMonthStr;
                }
            })
            .catch(err => {
                console.error(err);
                showError("Failed to fetch dashboard data.");
            });
    }

    fetchDashboardData();

    function renderChart(data) {
        if (historyChart) {
            historyChart.destroy();
        }
        const labels = data.map(d => d.Month);
        const billData = data.map(d => d.Bill);
        const usageData = data.map(d => d.Usage);

        historyChart = new Chart(historyChartCtx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Electricity Bill (THB)',
                        data: billData,
                        borderColor: '#58a6ff',
                        backgroundColor: 'rgba(88, 166, 255, 0.1)',
                        borderWidth: 3,
                        tension: 0.4,
                        fill: true,
                        yAxisID: 'y'
                    },
                    {
                        label: 'Usage (kWh)',
                        data: usageData,
                        borderColor: '#ec4899',
                        backgroundColor: 'rgba(236, 72, 153, 0.1)',
                        borderWidth: 2,
                        tension: 0.4,
                        borderDash: [5, 5],
                        yAxisID: 'y1'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                color: '#8b949e',
                interaction: {
                    mode: 'index',
                    intersect: false,
                },
                plugins: {
                    legend: {
                        labels: { color: '#e6edf3' }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(22, 27, 34, 0.9)',
                        titleColor: '#e6edf3',
                        bodyColor: '#e6edf3',
                        borderColor: 'rgba(255,255,255,0.1)',
                        borderWidth: 1
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255,255,255,0.05)' },
                        ticks: { color: '#8b949e' }
                    },
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        grid: { color: 'rgba(255,255,255,0.1)' },
                        ticks: { color: '#58a6ff' }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        grid: { drawOnChartArea: false },
                        ticks: { color: '#ec4899' }
                    }
                }
            }
        });
    }

    // Handle prediction
    predictBtn.addEventListener('click', () => {
        // Reset states
        result.classList.add('hidden');
        errorMsg.classList.add('hidden');
        predictBtn.disabled = true;
        
        // Show loading
        loading.classList.remove('hidden');

        fetch('/api/predict', {
            method: 'POST'
        })
        .then(res => res.json())
        .then(data => {
            loading.classList.add('hidden');
            predictBtn.disabled = false;

            if(data.error) {
                showError(data.error);
            } else {
                nextMonthLabel.textContent = data.next_month;
                
                // Animate number
                animateValue(predictedValue, 0, data.predicted_bill, 1500);
                result.classList.remove('hidden');

                // Optionally, add the prediction point to the chart
                if (historyChart) {
                    const labels = historyChart.data.labels;
                    if (labels[labels.length - 1] !== data.next_month) {
                        historyChart.data.labels.push(data.next_month);
                        historyChart.data.datasets[0].data.push(data.predicted_bill);
                        // Null for usage so it doesn't draw a disconnected dot or drops to 0
                        historyChart.data.datasets[1].data.push(null);
                        
                        historyChart.update();
                    }
                }
            }
        })
        .catch(err => {
            console.error(err);
            loading.classList.add('hidden');
            predictBtn.disabled = false;
            showError("An error occurred during prediction.");
        });
    });

    // Handle Download Chart
    if (downloadBtn) {
        downloadBtn.addEventListener('click', () => {
            if (!historyChart) return;
            
            // 1. Create a temporary canvas to add a background (so it's not transparent)
            const canvas = document.getElementById('historyChart');
            const tempCanvas = document.createElement('canvas');
            const tempCtx = tempCanvas.getContext('2d');
            
            tempCanvas.width = canvas.width;
            tempCanvas.height = canvas.height;
            
            // Fill background
            tempCtx.fillStyle = '#161b22'; // Match --glass-bg
            tempCtx.fillRect(0, 0, tempCanvas.width, tempCanvas.height);
            
            // Draw the chart on top
            tempCtx.drawImage(canvas, 0, 0);
            
            // 2. Trigger download
            const image = tempCanvas.toDataURL('image/png');
            const link = document.createElement('a');
            link.download = `electricity_prediction_${new Date().toISOString().split('T')[0]}.png`;
            link.href = image;
            link.click();
        });
    }

    function showError(msg) {
        errorMsg.textContent = msg;
        errorMsg.classList.remove('hidden');
    }

    function animateValue(obj, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            // Ease out cubic
            const easeProgress = 1 - Math.pow(1 - progress, 3);
            const currentVal = start + easeProgress * (end - start);
            
            // Format number neatly
            obj.innerHTML = currentVal.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
            
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }

    // Handle Add Data form submission
    const addRecordForm = document.getElementById('addRecordForm');
    const addMsg = document.getElementById('addMsg');
    
    if (addRecordForm) {
        addRecordForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const payload = {
                Month: document.getElementById('newMonth').value,
                Usage: document.getElementById('newUsage').value,
                Temperature: document.getElementById('newTemp').value,
                Residents: document.getElementById('newResidents').value,
                Bill: document.getElementById('newBill').value
            };

            const btn = addRecordForm.querySelector('button[type="submit"]');
            btn.disabled = true;

            fetch('/api/add_data', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            })
            .then(res => res.json())
            .then(data => {
                btn.disabled = false;
                if(data.error) {
                    showAddMsg(data.error, 'error');
                } else {
                    showAddMsg(data.message, 'success');
                    addRecordForm.reset();
                    // Fetch new data to update chart
                    fetchDashboardData();
                }
            })
            .catch(err => {
                btn.disabled = false;
                showAddMsg("Failed to add data.", 'error');
            });
        });
    }

    function showAddMsg(msg, type) {
        if (!addMsg) return;
        addMsg.textContent = msg;
        addMsg.className = `msg ${type}`;
        addMsg.classList.remove('hidden');
        setTimeout(() => addMsg.classList.add('hidden'), 5000);
    }
});
