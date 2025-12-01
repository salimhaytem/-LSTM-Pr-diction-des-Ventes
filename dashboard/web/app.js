// ===== Configuration =====
const API_BASE_URL = 'http://localhost:8000';
const DATA_FILE_URL = '/data_static/sales_sample.csv'; // Direct static file access

// ===== State Management =====
let processedData = null; // Data currently displayed (filtered)
let rawData = null;       // All data loaded from CSV
let salesChart = null;
let seasonalityChart = null;
let regionChart = null;
let productChart = null;
let dayChart = null;
let predictionChart = null;

// ===== DOM Elements =====
const fileName = document.getElementById('fileName');
const statsSection = document.getElementById('statsSection');
const previewSection = document.getElementById('previewSection');
const vizSection = document.getElementById('vizSection');
const categorySection = document.getElementById('categorySection');
const predictionSection = document.getElementById('predictionSection');
const resultsSection = document.getElementById('resultsSection');
const filterSection = document.getElementById('filterSection');

// Filters
const startDateInput = document.getElementById('startDate');
const endDateInput = document.getElementById('endDate');
const regionFilter = document.getElementById('regionFilter');
const productFilter = document.getElementById('productFilter');
const resetFiltersBtn = document.getElementById('resetFiltersBtn');

// Prediction
const methodSelect = document.getElementById('methodSelect');
const periodsInput = document.getElementById('periodsInput');
const lookbackInput = document.getElementById('lookbackInput');
const lookbackGroup = document.getElementById('lookbackGroup');
const predictBtn = document.getElementById('predictBtn');

// ===== Utility Functions =====
function showToast(message, type = 'success') {
    const toastContainer = document.getElementById('toastContainer');
    if (!toastContainer) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    const icon = type === 'success' ? '✓' : type === 'error' ? '✗' : '⚠';
    toast.innerHTML = `
        <span style="font-size: 1.5rem;">${icon}</span>
        <span>${message}</span>
    `;

    toastContainer.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function formatNumber(num) {
    if (num === undefined || num === null || isNaN(num)) return '-';
    return new Intl.NumberFormat('fr-FR', {
        maximumFractionDigits: 2
    }).format(num);
}

// ===== Data Processing (Client Side) =====
function processCSVData(results) {
    const data = results.data;

    // Filter empty rows and store raw valid data
    const validData = data.filter(row => row.date && (row.revenue || row.sales)).map(row => {
        let value = row.revenue || row.sales;
        if (typeof value === 'string') {
            value = parseFloat(value.replace(',', '.'));
        }
        return {
            ...row,
            sales: value,
            dateObj: new Date(row.date) // Pre-calculate date object for filtering
        };
    });

    return validData;
}

function aggregateDataByDate(data) {
    const aggregated = {};

    data.forEach(row => {
        const date = row.date;
        if (!aggregated[date]) {
            aggregated[date] = 0;
        }
        aggregated[date] += row.sales;
    });

    return Object.keys(aggregated).map(date => ({
        date: date,
        sales: aggregated[date]
    })).sort((a, b) => new Date(a.date) - new Date(b.date));
}

function calculateStats(data) {
    if (!data || data.length === 0) return {
        total_rows: 0,
        sales_stats: { mean: 0, max: 0 },
        date_range: { start: new Date(), end: new Date() },
        advanced: { growth: 0, bestDay: '-', avgBasket: 0 }
    };

    const sales = data.map(d => d.sales);
    const sum = sales.reduce((a, b) => a + b, 0);
    const mean = sum / sales.length;
    const max = Math.max(...sales);

    const dates = data.map(d => d.dateObj);
    const minDate = new Date(Math.min.apply(null, dates));
    const maxDate = new Date(Math.max.apply(null, dates));

    // Advanced KPIs

    // 1. Avg Basket (Revenue / Count)
    // In this dataset, each row is a transaction/product sale? 
    // If aggregated by date, it's daily revenue. 
    // Assuming raw data rows are transactions.
    const avgBasket = mean; // Since we are processing raw rows, mean IS avg basket per row

    // 2. Best Day
    const dayNames = ['Dimanche', 'Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi'];
    const dayStats = {};
    data.forEach(row => {
        const day = row.dateObj.getDay();
        if (!dayStats[day]) dayStats[day] = 0;
        dayStats[day] += row.sales;
    });
    let bestDayIndex = 0;
    let maxDaySales = -1;
    Object.keys(dayStats).forEach(day => {
        if (dayStats[day] > maxDaySales) {
            maxDaySales = dayStats[day];
            bestDayIndex = day;
        }
    });
    const bestDay = dayNames[bestDayIndex];

    // 3. Growth (Current Month vs Previous Month in the selected range)
    // We'll compare the last 30 days of data vs the 30 days before that.
    const thirtyDaysMs = 30 * 24 * 60 * 60 * 1000;
    const lastDate = maxDate.getTime();
    const splitDate = lastDate - thirtyDaysMs;

    let currentPeriodSum = 0;
    let previousPeriodSum = 0;

    data.forEach(row => {
        const time = row.dateObj.getTime();
        if (time > splitDate && time <= lastDate) {
            currentPeriodSum += row.sales;
        } else if (time > (splitDate - thirtyDaysMs) && time <= splitDate) {
            previousPeriodSum += row.sales;
        }
    });

    let growth = 0;
    if (previousPeriodSum > 0) {
        growth = ((currentPeriodSum - previousPeriodSum) / previousPeriodSum) * 100;
    }

    return {
        total_rows: data.length,
        sales_stats: { mean, max },
        date_range: { start: minDate, end: maxDate },
        advanced: { growth, bestDay, avgBasket }
    };
}

function calculateSeasonality(data) {
    const monthlyStats = {};

    data.forEach(row => {
        const month = row.dateObj.getMonth() + 1; // 1-12

        if (!monthlyStats[month]) {
            monthlyStats[month] = { sum: 0, count: 0 };
        }
        monthlyStats[month].sum += row.sales;
        monthlyStats[month].count += 1;
    });

    const seasonality = Object.keys(monthlyStats).map(month => ({
        month: parseInt(month),
        sales: monthlyStats[month].sum / monthlyStats[month].count
    })).sort((a, b) => a.month - b.month);

    return seasonality;
}

function calculateCategoryStats(data) {
    const regionStats = {};
    const productStats = {};
    const dayStats = {}; // 0-6 (Sunday-Saturday)

    data.forEach(row => {
        // Region
        const region = row.region || 'Inconnu';
        if (!regionStats[region]) regionStats[region] = 0;
        regionStats[region] += row.sales;

        // Product
        const product = row.product || 'Inconnu';
        if (!productStats[product]) productStats[product] = 0;
        productStats[product] += row.sales;

        // Day of week
        const day = row.dateObj.getDay();
        if (!dayStats[day]) dayStats[day] = 0;
        dayStats[day] += row.sales;
    });

    return {
        regions: Object.keys(regionStats).map(k => ({ label: k, value: regionStats[k] })),
        products: Object.keys(productStats).map(k => ({ label: k, value: productStats[k] })).sort((a, b) => b.value - a.value),
        days: Object.keys(dayStats).map(k => ({ day: parseInt(k), value: dayStats[k] })).sort((a, b) => a.day - b.day)
    };
}

// ===== Filter Logic =====
function populateFilters(data) {
    if (!data || data.length === 0) return;

    // Get unique regions and products
    const regions = [...new Set(data.map(d => d.region).filter(Boolean))].sort();
    const products = [...new Set(data.map(d => d.product).filter(Boolean))].sort();

    // Populate Region Select
    regionFilter.innerHTML = '<option value="all">Toutes les régions</option>';
    regions.forEach(r => {
        const option = document.createElement('option');
        option.value = r;
        option.textContent = r;
        regionFilter.appendChild(option);
    });

    // Populate Product Select
    productFilter.innerHTML = '<option value="all">Tous les produits</option>';
    products.forEach(p => {
        const option = document.createElement('option');
        option.value = p;
        option.textContent = p;
        productFilter.appendChild(option);
    });

    // Set Date Range
    const dates = data.map(d => d.dateObj);
    const minDate = new Date(Math.min.apply(null, dates));
    const maxDate = new Date(Math.max.apply(null, dates));

    startDateInput.value = minDate.toISOString().split('T')[0];
    endDateInput.value = maxDate.toISOString().split('T')[0];
}

function filterData() {
    if (!rawData) return [];

    const start = new Date(startDateInput.value);
    const end = new Date(endDateInput.value);
    const region = regionFilter.value;
    const product = productFilter.value;

    return rawData.filter(row => {
        const dateValid = row.dateObj >= start && row.dateObj <= end;
        const regionValid = region === 'all' || row.region === region;
        const productValid = product === 'all' || row.product === product;
        return dateValid && regionValid && productValid;
    });
}

function updateDashboard() {
    try {
        processedData = filterData();

        // Stats
        const stats = calculateStats(processedData);
        displayStats(stats);

        // Preview
        displayPreview(processedData.slice(-10));

        // Main Charts (Need aggregation by date)
        const aggregatedData = aggregateDataByDate(processedData);
        displaySalesChart(aggregatedData);

        const seasonality = calculateSeasonality(processedData);
        displaySeasonalityChart(seasonality);

        // Category Charts
        const categoryStats = calculateCategoryStats(processedData);
        displayCategoryCharts(categoryStats);
    } catch (e) {
        console.error("Error updating dashboard:", e);
        showToast("Erreur lors de la mise à jour du dashboard", "error");
    }
}

// ===== Main Logic =====
async function initDashboard() {
    try {
        console.log('Fetching data from:', DATA_FILE_URL);
        fileName.textContent = 'Chargement en cours...';

        const response = await fetch(DATA_FILE_URL);
        if (!response.ok) throw new Error('Impossible de charger le fichier de données');

        const csvText = await response.text();

        Papa.parse(csvText, {
            header: true,
            dynamicTyping: true,
            skipEmptyLines: true,
            delimiter: ";",
            complete: function (results) {
                if (results.errors.length > 0) console.warn('CSV Errors:', results.errors);

                // Process raw data
                rawData = processCSVData(results);
                console.log('Raw Data Loaded:', rawData.length);

                if (rawData.length === 0) {
                    showToast('Aucune donnée valide trouvée', 'warning');
                    return;
                }

                // Initialize Filters
                populateFilters(rawData);

                // Initial Render
                fileName.textContent = 'sales_sample.csv (Chargé automatiquement)';

                // Make sections visible safely
                if (filterSection) filterSection.style.display = 'block';
                if (statsSection) statsSection.style.display = 'block';
                if (previewSection) previewSection.style.display = 'block';
                if (vizSection) vizSection.style.display = 'block';
                if (categorySection) categorySection.style.display = 'block';
                if (predictionSection) predictionSection.style.display = 'block';

                updateDashboard();

                showToast('Données chargées et traitées avec succès !');
            },
            error: function (error) {
                console.error('PapaParse Error:', error);
                fileName.textContent = 'Erreur de lecture CSV';
                showToast('Erreur lors de la lecture du fichier CSV', 'error');
            }
        });

    } catch (error) {
        console.error('Init Error:', error);
        fileName.textContent = 'Erreur de chargement';
        showToast('Erreur: Impossible de charger les données', 'error');
    }
}

// ===== Event Listeners for Filters =====
if (startDateInput) startDateInput.addEventListener('change', updateDashboard);
if (endDateInput) endDateInput.addEventListener('change', updateDashboard);
if (regionFilter) regionFilter.addEventListener('change', updateDashboard);
if (productFilter) productFilter.addEventListener('change', updateDashboard);

if (resetFiltersBtn) resetFiltersBtn.addEventListener('click', () => {
    populateFilters(rawData); // Resets inputs to default range
    updateDashboard();
    showToast('Filtres réinitialisés');
});

// ===== Display Functions =====
function displayStats(stats) {
    document.getElementById('statTotalRows').textContent = formatNumber(stats.total_rows);
    document.getElementById('statMean').textContent = formatNumber(stats.sales_stats.mean);
    document.getElementById('statMax').textContent = formatNumber(stats.sales_stats.max);

    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    const startDate = stats.date_range.start.toLocaleDateString('fr-FR', options);
    const endDate = stats.date_range.end.toLocaleDateString('fr-FR', options);
    document.getElementById('statPeriod').textContent = `${startDate} - ${endDate}`;

    // Advanced KPIs
    const growthElem = document.getElementById('statGrowth');
    if (growthElem) {
        const growth = stats.advanced.growth;
        const sign = growth > 0 ? '+' : '';
        growthElem.textContent = `${sign}${formatNumber(growth)}%`;
        growthElem.style.color = growth >= 0 ? '#10b981' : '#ef4444';
    }

    const bestDayElem = document.getElementById('statBestDay');
    if (bestDayElem) bestDayElem.textContent = stats.advanced.bestDay;

    const avgBasketElem = document.getElementById('statAvgBasket');
    if (avgBasketElem) avgBasketElem.textContent = formatNumber(stats.advanced.avgBasket);
}

function displayPreview(data) {
    const tbody = document.getElementById('dataTableBody');
    tbody.innerHTML = '';

    data.forEach(row => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${row.date}</td>
            <td>${row.product || '-'}</td>
            <td>${row.region || '-'}</td>
            <td>${formatNumber(row.sales)}</td>
        `;
        tbody.appendChild(tr);
    });
}

function displaySalesChart(data) {
    const ctx = document.getElementById('salesChart').getContext('2d');
    if (salesChart) salesChart.destroy();

    salesChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.map(d => d.date),
            datasets: [{
                label: 'Ventes',
                data: data.map(d => d.sales),
                borderColor: 'rgb(99, 102, 241)',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#94a3b8', maxTicksLimit: 10 } },
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#94a3b8' } }
            },
            interaction: { mode: 'nearest', axis: 'x', intersect: false }
        }
    });
}

function displaySeasonalityChart(data) {
    const ctx = document.getElementById('seasonalityChart').getContext('2d');
    if (seasonalityChart) seasonalityChart.destroy();

    const monthNames = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin', 'Juil', 'Août', 'Sep', 'Oct', 'Nov', 'Déc'];

    seasonalityChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.map(d => monthNames[d.month - 1]),
            datasets: [{
                label: 'Moyenne des ventes',
                data: data.map(d => d.sales),
                backgroundColor: 'rgba(139, 92, 246, 0.6)',
                borderColor: 'rgb(139, 92, 246)',
                borderWidth: 2,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#94a3b8' } },
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#94a3b8' } }
            }
        }
    });
}

function displayCategoryCharts(stats) {
    // Region Chart (Donut)
    const ctxRegion = document.getElementById('regionChart').getContext('2d');
    if (regionChart) regionChart.destroy();

    regionChart = new Chart(ctxRegion, {
        type: 'doughnut',
        data: {
            labels: stats.regions.map(r => r.label),
            datasets: [{
                data: stats.regions.map(r => r.value),
                backgroundColor: [
                    'rgba(99, 102, 241, 0.8)',
                    'rgba(139, 92, 246, 0.8)',
                    'rgba(236, 72, 153, 0.8)',
                    'rgba(16, 185, 129, 0.8)'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right', labels: { color: '#cbd5e1' } }
            }
        }
    });

    // Product Chart (Bar)
    const ctxProduct = document.getElementById('productChart').getContext('2d');
    if (productChart) productChart.destroy();

    productChart = new Chart(ctxProduct, {
        type: 'bar',
        data: {
            labels: stats.products.map(p => p.label),
            datasets: [{
                label: 'Ventes',
                data: stats.products.map(p => p.value),
                backgroundColor: 'rgba(16, 185, 129, 0.6)',
                borderColor: 'rgb(16, 185, 129)',
                borderWidth: 2,
                borderRadius: 4
            }]
        },
        options: {
            indexAxis: 'y', // Horizontal bar chart
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#94a3b8' } },
                y: { grid: { display: false }, ticks: { color: '#94a3b8' } }
            }
        }
    });

    // Day Chart (Bar)
    const ctxDay = document.getElementById('dayChart').getContext('2d');
    if (dayChart) dayChart.destroy();

    const dayNames = ['Dim', 'Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam'];

    // Fill missing days with 0
    const dayData = new Array(7).fill(0);
    stats.days.forEach(d => {
        dayData[d.day] = d.value;
    });

    dayChart = new Chart(ctxDay, {
        type: 'bar',
        data: {
            labels: dayNames,
            datasets: [{
                label: 'Ventes Totales',
                data: dayData,
                backgroundColor: 'rgba(236, 72, 153, 0.6)',
                borderColor: 'rgb(236, 72, 153)',
                borderWidth: 2,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { display: false }, ticks: { color: '#94a3b8' } },
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#94a3b8' } }
            }
        }
    });
}

// ===== Prediction Handlers =====
methodSelect.addEventListener('change', (e) => {
    if (e.target.value === 'lstm') {
        lookbackGroup.style.display = 'block';
    } else {
        lookbackGroup.style.display = 'none';
    }
});

predictBtn.addEventListener('click', async () => {
    const method = methodSelect.value;
    const periods = parseInt(periodsInput.value);
    const lookback = parseInt(lookbackInput.value);

    // Show loading
    predictBtn.disabled = true;
    document.querySelector('.btn-text').style.display = 'none';
    document.querySelector('.btn-loading').style.display = 'flex';

    try {
        const formData = new FormData();
        formData.append('filename', 'sales_sample.csv');
        formData.append('periods', periods);

        if (method === 'lstm') {
            formData.append('lookback', lookback);
        }

        // Use the new "existing" endpoints
        const response = await fetch(`${API_BASE_URL}/predict/${method}/existing`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            displayPredictionResults(data.predictions, method);
            showToast(`Prédiction ${method.toUpperCase()} terminée !`);
        } else {
            throw new Error(data.error || 'Erreur lors de la prédiction');
        }
    } catch (error) {
        console.error('Prediction error:', error);
        showToast(error.message || 'Erreur lors de la prédiction', 'error');
    } finally {
        predictBtn.disabled = false;
        document.querySelector('.btn-text').style.display = 'block';
        document.querySelector('.btn-loading').style.display = 'none';
    }
});

function displayPredictionResults(predictions, method) {
    const tbody = document.getElementById('resultsTableBody');
    tbody.innerHTML = '';

    predictions.forEach(row => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${row.date}</td>
            <td>${formatNumber(row.pred)}</td>
        `;
        tbody.appendChild(tr);
    });

    const ctx = document.getElementById('predictionChart').getContext('2d');
    if (predictionChart) predictionChart.destroy();

    predictionChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: predictions.map(d => d.date),
            datasets: [{
                label: `Prédictions ${method.toUpperCase()}`,
                data: predictions.map(d => d.pred),
                borderColor: 'rgb(236, 72, 153)',
                backgroundColor: 'rgba(236, 72, 153, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointRadius: 3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: true, labels: { color: '#cbd5e1' } } },
            scales: {
                x: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#94a3b8', maxTicksLimit: 10 } },
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, ticks: { color: '#94a3b8' } }
            }
        }
    });

    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ===== Initialize =====
window.addEventListener('DOMContentLoaded', () => {
    initDashboard();
});
