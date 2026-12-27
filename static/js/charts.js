document.addEventListener('DOMContentLoaded', () => {
  const data = window.dashboardData;
  if (!data || !window.Chart) return;

  const currency = value => `₹${Number(value).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;
  const colors = ['#5579e5', '#71c9ae', '#f2b76c', '#9d85e8', '#e7847e', '#65b8d1', '#d582b4', '#aab5c5'];
  Chart.defaults.font.family = "'DM Sans', sans-serif";
  Chart.defaults.color = '#98a2b1';

  const cashFlow = document.getElementById('cashFlowChart');
  if (cashFlow) {
    new Chart(cashFlow, {
      type: 'bar',
      data: {
        labels: data.months,
        datasets: [
          { label: 'Income', data: data.income, backgroundColor: '#587ce7', borderRadius: 5, maxBarThickness: 22 },
          { label: 'Expenses', data: data.expenses, backgroundColor: '#7acdb2', borderRadius: 5, maxBarThickness: 22 },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { intersect: false, mode: 'index' },
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: context => `${context.dataset.label}: ${currency(context.raw)}` } },
        },
        scales: {
          x: { grid: { display: false }, border: { display: false }, ticks: { font: { size: 9 } } },
          y: { beginAtZero: true, grid: { color: '#f0f2f6', drawTicks: false }, border: { display: false }, ticks: { font: { size: 9 }, padding: 8, callback: currency } },
        },
      },
    });
  }

  const trend = document.getElementById('spendingTrendChart');
  if (trend) {
    new Chart(trend, {
      type: 'line',
      data: {
        labels: data.months,
        datasets: [{
          label: 'Expenses',
          data: data.expenses,
          borderColor: '#627fe2',
          backgroundColor: context => {
            const chart = context.chart;
            const { ctx, chartArea } = chart;
            if (!chartArea) return 'rgba(98, 127, 226, 0.12)';
            const gradient = ctx.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
            gradient.addColorStop(0, 'rgba(98, 127, 226, 0.24)');
            gradient.addColorStop(1, 'rgba(98, 127, 226, 0.01)');
            return gradient;
          },
          fill: true,
          tension: 0.35,
          pointRadius: 3,
          pointHoverRadius: 5,
          pointBackgroundColor: '#fff',
          pointBorderColor: '#627fe2',
          pointBorderWidth: 2,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false }, tooltip: { callbacks: { label: context => `Expenses: ${currency(context.raw)}` } } },
        scales: {
          x: { grid: { display: false }, border: { display: false }, ticks: { font: { size: 9 } } },
          y: { beginAtZero: true, grid: { color: '#f0f2f6', drawTicks: false }, border: { display: false }, ticks: { font: { size: 9 }, padding: 8, callback: currency } },
        },
      },
    });
  }

  const categoryChart = document.getElementById('categoryChart');
  if (categoryChart && data.categoryValues.length) {
    new Chart(categoryChart, {
      type: 'doughnut',
      data: { labels: data.categories, datasets: [{ data: data.categoryValues, backgroundColor: colors, borderColor: '#fff', borderWidth: 3, hoverOffset: 5 }] },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '69%',
        plugins: { legend: { display: false }, tooltip: { callbacks: { label: context => `${context.label}: ${currency(context.raw)}` } } },
      },
    });
    const legend = document.getElementById('categoryLegend');
    data.categories.forEach((label, index) => {
      const item = document.createElement('span');
      const dot = document.createElement('i');
      dot.style.backgroundColor = colors[index % colors.length];
      item.append(dot, document.createTextNode(label));
      legend.append(item);
    });
  }
});
