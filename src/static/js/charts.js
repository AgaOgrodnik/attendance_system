// This file handles all the chart drawing for the dashboard
// Chart.js is loaded in the HTML file and is available here

// --- READ DATA FROM THE PAGE ---
// These values are written into the page by Flask via the dashboard.html template
// We read them here so we can use them in the charts
const studentNames = JSON.parse(document.getElementById('student-names').textContent);
const studentPcts = JSON.parse(document.getElementById('student-pcts').textContent);
const trendLabels = JSON.parse(document.getElementById('trend-labels').textContent);
const trendValues = JSON.parse(document.getElementById('trend-values').textContent);
const threshold = parseFloat(document.getElementById('threshold').textContent);

// --- BAR CHART ---
// Shows attendance percentage for each student as a bar
// Bars are green if above threshold, red if below
new Chart(document.getElementById('barChart'), {
    type: 'bar',
    data: {
        labels: studentNames,  // Student names on the X axis
        datasets: [{
            label: 'Attendance %',
            data: studentPcts,  // Attendance percentages on the Y axis
            // Colour each bar red if below threshold, green if above
            backgroundColor: studentPcts.map(p => p < threshold ? '#e74c3c' : '#2ecc71'),
            borderRadius: 4  // Slightly rounded bar corners
        }]
    },
    options: {
        responsive: true,  // Chart resizes with the window
        scales: {
            y: {
                beginAtZero: true,  // Y axis starts at 0
                max: 100,           // Y axis goes up to 100%
                grid: { color: '#eee' }
            }
        },
        plugins: { legend: { display: false } }  // Hide the legend as it is not needed
    }
});

// --- LINE CHART ---
// Shows how many students attended each session over time
// This reveals trends - e.g. declining attendance towards end of term
new Chart(document.getElementById('lineChart'), {
    type: 'line',
    data: {
        labels: trendLabels,  // Session names on the X axis
        datasets: [{
            label: 'Students Attended',
            data: trendValues,          // Number of students per session on Y axis
            borderColor: '#3498db',     // Blue line
            backgroundColor: 'rgba(52, 152, 219, 0.1)',  // Light blue fill under the line
            tension: 0.3,  // Makes the line slightly curved rather than sharp angles
            fill: true     // Fill the area under the line
        }]
    },
    options: {
        responsive: true,
        scales: {
            y: { beginAtZero: true }  // Y axis starts at 0
        }
    }
});