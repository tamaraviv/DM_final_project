// app.js - GDP Timeline Graph Dashboard Logic

document.addEventListener('DOMContentLoaded', () => {
    let gdpData = null;
    let currentMode = 'raw'; // 'raw' or 'interpolated'
    let chartInstance = null;

    // Element References
    const btnRaw = document.getElementById('btn-raw');
    const btnInterpolated = document.getElementById('btn-interpolated');
    const chartTitle = document.getElementById('chart-title');
    const chartSubtitle = document.getElementById('chart-subtitle');

    // Chart.js Plugin to Draw Background Highlights for Historical Events
    const historicalHighlightsPlugin = {
        id: 'historicalHighlights',
        beforeDraw: (chart) => {
            const { ctx, chartArea, scales: { x, y } } = chart;
            if (!chartArea || !x || !y) return;

            ctx.save();
            
            // Function to draw vertical highlight band
            const drawBand = (startYear, endYear, fillColor, label, labelColor) => {
                const startX = x.getPixelForValue(startYear);
                const endX = x.getPixelForValue(endYear);
                const width = endX - startX;
                
                if (width <= 0) return;
                
                // Draw filled rectangle
                ctx.fillStyle = fillColor;
                ctx.fillRect(startX, chartArea.top, width, chartArea.bottom - chartArea.top);

                // Add text label at the top
                ctx.fillStyle = labelColor;
                ctx.font = 'bold 9px sans-serif';
                ctx.textAlign = 'center';
                ctx.fillText(label, startX + width / 2, chartArea.top + 15);
            };

            // Function to draw vertical dashed line
            const drawDashedLine = (year, strokeColor, label, labelColor) => {
                const lineX = x.getPixelForValue(year);
                
                ctx.strokeStyle = strokeColor;
                ctx.lineWidth = 1.5;
                ctx.setLineDash([5, 5]);
                
                ctx.beginPath();
                ctx.moveTo(lineX, chartArea.top);
                ctx.lineTo(lineX, chartArea.bottom);
                ctx.stroke();
                ctx.setLineDash([]); // Reset line dash

                // Add text label
                ctx.fillStyle = labelColor;
                ctx.font = 'bold 9px sans-serif';
                ctx.textAlign = 'left';
                ctx.fillText(label, lineX + 6, chartArea.top + 28);
            };

            // Draw World War I band (1914 - 1918)
            drawBand(1914, 1918, 'rgba(244, 63, 94, 0.08)', 'WORLD WAR I', 'rgba(244, 63, 94, 0.6)');

            // Draw World War II band (1939 - 1945)
            drawBand(1939, 1945, 'rgba(244, 63, 94, 0.12)', 'WORLD WAR II', 'rgba(244, 63, 94, 0.7)');

            // Draw Great Depression start line (1929)
            drawDashedLine(1929, 'rgba(251, 191, 36, 0.4)', 'GREAT DEPRESSION', 'rgba(251, 191, 36, 0.7)');

            ctx.restore();
        }
    };

    // Load Data and Initialize Dashboard
    if (window.gdpData) {
        gdpData = window.gdpData;
        initChart();
        setupEventListeners();
    } else {
        // Fallback to fetch if window.gdpData is missing
        fetch('gdp_data.json')
            .then(response => {
                if (!response.ok) {
                    throw new Error("Could not load gdp_data.json");
                }
                return response.json();
            })
            .then(data => {
                gdpData = data;
                initChart();
                setupEventListeners();
            })
            .catch(error => {
                console.error("Error initializing app:", error);
                chartTitle.textContent = "Error Loading GDP Data";
                chartSubtitle.textContent = "Check if gdp_data.js or gdp_data.json exists. Error: " + error.message;
            });
    }


    // Create and configure Chart.js line chart
    function initChart() {
        const ctx = document.getElementById('gdpChart').getContext('2d');
        const config = getChartConfig();
        
        // Register the background highlights plugin
        Chart.register(historicalHighlightsPlugin);
        
        chartInstance = new Chart(ctx, config);
    }

    // Build the Chart.js configuration object based on the current mode
    function getChartConfig() {
        const datasets = gdpData.countries.map(country => {
            const dataValues = currentMode === 'raw' 
                ? gdpData.raw[country] 
                : gdpData.interpolated[country];

            const color = gdpData.colors[country];
            
            // Base dataset options
            const dataset = {
                label: country,
                data: dataValues,
                borderColor: color,
                backgroundColor: color + '22', // transparent fill
                borderWidth: 2,
                pointBackgroundColor: color,
                pointBorderColor: '#0f172a', // dark border matching slate bg
                pointBorderWidth: 1,
                pointRadius: currentMode === 'raw' ? 3.5 : 0, // no dots for interp line except at real points
                pointHoverRadius: 5.5,
                spanGaps: false, // DO NOT span gaps. Maintain breaks for missing data in raw view.
                tension: 0.1, // subtle curve, mostly linear
            };

            // Custom enhancement for interpolated view:
            // Display lines continuously but add small dots ONLY on years with real (non-interpolated) data.
            if (currentMode === 'interpolated') {
                dataset.pointRadius = gdpData.raw[country].map(val => val !== null ? 3.5 : 0);
            }

            return dataset;
        });

        return {
            type: 'line',
            data: {
                labels: gdpData.years,
                datasets: datasets
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false
                },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            color: '#e2e8f0', // slate-200
                            font: {
                                family: 'Inter',
                                size: 11,
                                weight: '500'
                            },
                            padding: 15,
                            usePointStyle: true,
                            pointStyle: 'circle'
                        }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.9)',
                        titleColor: '#f8fafc',
                        bodyColor: '#e2e8f0',
                        borderColor: 'rgba(255, 255, 255, 0.08)',
                        borderWidth: 1,
                        padding: 12,
                        titleFont: {
                            family: 'Inter',
                            size: 13,
                            weight: 'bold'
                        },
                        bodyFont: {
                            family: 'Inter',
                            size: 11
                        },
                        cornerRadius: 8,
                        callbacks: {
                            label: function(context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                if (context.parsed.y !== null) {
                                    label += '$' + Math.round(context.parsed.y).toLocaleString() + ' GDPPC';
                                } else {
                                    label += 'No Data';
                                }
                                
                                // In interpolated mode, denote if a point was interpolated
                                if (currentMode === 'interpolated') {
                                    const countryName = context.dataset.label;
                                    const yearIdx = context.dataIndex;
                                    const isReal = gdpData.raw[countryName][yearIdx] !== null;
                                    if (!isReal) {
                                        label += ' (Interpolated)';
                                    }
                                }
                                return label;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: {
                            color: 'rgba(51, 65, 85, 0.3)', // slate-700
                            borderColor: 'rgba(51, 65, 85, 0.3)'
                        },
                        ticks: {
                            color: '#94a3b8', // slate-400
                            font: {
                                family: 'Inter'
                            }
                        },
                        title: {
                            display: true,
                            text: 'Year',
                            color: '#64748b',
                            font: {
                                family: 'Inter',
                                size: 12,
                                weight: 'bold'
                            }
                        }
                    },
                    y: {
                        grid: {
                            color: 'rgba(51, 65, 85, 0.3)',
                            borderColor: 'rgba(51, 65, 85, 0.3)'
                        },
                        ticks: {
                            color: '#94a3b8',
                            font: {
                                family: 'Inter'
                            },
                            callback: function(value) {
                                return '$' + value.toLocaleString();
                            }
                        },
                        title: {
                            display: true,
                            text: 'GDP per Capita (2011 $)',
                            color: '#64748b',
                            font: {
                                family: 'Inter',
                                size: 12,
                                weight: 'bold'
                            }
                        }
                    }
                }
            }
        };
    }

    // Set up interactive UI controls
    function setupEventListeners() {
        btnRaw.addEventListener('click', () => {
            if (currentMode === 'raw') return;
            
            currentMode = 'raw';
            btnRaw.classList.add('active');
            btnRaw.setAttribute('aria-selected', 'true');
            btnInterpolated.classList.remove('active');
            btnInterpolated.setAttribute('aria-selected', 'false');
            
            updateChartInfo(
                "GDP Timeline (1910–1950): Raw Data with Historical Gaps",
                "Showing raw GDP per capita (GDPPC) values exactly as recorded in the Maddison Project Database. Missing periods are plotted as gaps (breaks in the lines) to maintain historical accuracy."
            );
        });

        btnInterpolated.addEventListener('click', () => {
            if (currentMode === 'interpolated') return;
            
            currentMode = 'interpolated';
            btnInterpolated.classList.add('active');
            btnInterpolated.setAttribute('aria-selected', 'true');
            btnRaw.classList.remove('active');
            btnRaw.setAttribute('aria-selected', 'false');
            
            updateChartInfo(
                "GDP Timeline (1910–1950): Interpolated Trends for Comparative Analysis",
                "Showing GDP per capita trends with linear interpolation applied to missing segments between known data points. Note: Extrapolation outside available data boundaries is disabled to preserve trend bounds."
            );
        });
    }

    // Update UI text and refresh chart data
    function updateChartInfo(title, subtitle) {
        chartTitle.textContent = title;
        chartSubtitle.textContent = subtitle;
        
        if (chartInstance) {
            const config = getChartConfig();
            
            // Update chart datasets
            chartInstance.data.datasets = config.data.datasets;
            
            // Adjust point radius and styling based on mode
            chartInstance.data.datasets.forEach((dataset, idx) => {
                const configDataset = config.data.datasets[idx];
                dataset.pointRadius = configDataset.pointRadius;
            });
            
            chartInstance.update();
        }
    }
});
