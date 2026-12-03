// FixTrack Chart.js Dashboard Visualizations

document.addEventListener('DOMContentLoaded', function () {
    const categoryCtx = document.getElementById('categoryChart');
    const priorityCtx = document.getElementById('priorityChart');
    const trendsCtx = document.getElementById('trendsChart');

    if (!categoryCtx && !priorityCtx && !trendsCtx) return;

    fetch('/api/analytics')
        .then(response => response.json())
        .then(data => {
            // 1. Issues by Category (Doughnut / Bar)
            if (categoryCtx && data.categories) {
                const labels = Object.keys(data.categories);
                const values = Object.values(data.categories);

                new Chart(categoryCtx, {
                    type: 'doughnut',
                    data: {
                        labels: labels.length ? labels : ['None'],
                        datasets: [{
                            data: values.length ? values : [0],
                            backgroundColor: [
                                '#5033E6',
                                '#0284C7',
                                '#10B981',
                                '#F59E0B',
                                '#8B5CF6',
                                '#EC4899',
                                '#6B7280'
                            ],
                            borderWidth: 2,
                            borderColor: '#ffffff'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: { boxWidth: 12, font: { family: 'Plus Jakarta Sans', size: 12 } }
                            }
                        },
                        cutout: '68%'
                    }
                });
            }

            // 2. Issues by Priority (Bar)
            if (priorityCtx && data.priorities) {
                const labels = ['Low', 'Medium', 'High', 'Critical'];
                const values = labels.map(p => data.priorities[p] || 0);

                new Chart(priorityCtx, {
                    type: 'bar',
                    data: {
                        labels: labels,
                        datasets: [{
                            label: 'Issues Count',
                            data: values,
                            backgroundColor: [
                                'rgba(16, 185, 129, 0.85)',
                                'rgba(59, 130, 246, 0.85)',
                                'rgba(245, 158, 11, 0.85)',
                                'rgba(239, 68, 68, 0.85)'
                            ],
                            borderRadius: 8
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                ticks: { stepSize: 1, font: { family: 'Plus Jakarta Sans' } },
                                grid: { color: '#F1F5F9' }
                            },
                            x: {
                                grid: { display: false },
                                font: { family: 'Plus Jakarta Sans' }
                            }
                        }
                    }
                });
            }

            // 3. Monthly Trends (Line)
            if (trendsCtx && data.monthly) {
                const months = Object.keys(data.monthly);
                const counts = Object.values(data.monthly);

                new Chart(trendsCtx, {
                    type: 'line',
                    data: {
                        labels: months.length ? months : ['Current Month'],
                        datasets: [{
                            label: 'Reported Issues',
                            data: counts.length ? counts : [0],
                            borderColor: '#5033E6',
                            backgroundColor: 'rgba(80, 51, 230, 0.08)',
                            fill: true,
                            tension: 0.35,
                            pointBackgroundColor: '#5033E6',
                            pointRadius: 4,
                            pointHoverRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            y: {
                                beginAtZero: true,
                                ticks: { stepSize: 1, font: { family: 'Plus Jakarta Sans' } },
                                grid: { color: '#F1F5F9' }
                            },
                            x: {
                                grid: { display: false },
                                font: { family: 'Plus Jakarta Sans' }
                            }
                        }
                    }
                });
            }
        })
        .catch(error => console.error("Error loading analytics data:", error));
});
