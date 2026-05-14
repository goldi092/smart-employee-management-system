function renderDashboardCharts(data) {
    if (typeof Chart === "undefined" || !data) {
        return;
    }

    const chartColors = ["#0ea37f", "#e55353", "#f4a62a", "#2f6fed", "#8a63d2"];
    const attendanceCanvas = document.getElementById("attendanceChart");
    const departmentCanvas = document.getElementById("departmentChart");
    const salaryCanvas = document.getElementById("salaryChart");

    if (attendanceCanvas) {
        new Chart(attendanceCanvas, {
            type: "doughnut",
            data: {
                labels: Object.keys(data.attendance),
                datasets: [{ data: Object.values(data.attendance), backgroundColor: chartColors }]
            },
            options: { plugins: { legend: { position: "bottom" } } }
        });
    }

    if (departmentCanvas) {
        new Chart(departmentCanvas, {
            type: "bar",
            data: {
                labels: data.departments.map((item) => item[0]),
                datasets: [{ label: "Employees", data: data.departments.map((item) => item[1]), backgroundColor: "#2f6fed" }]
            },
            options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } }
        });
    }

    if (salaryCanvas) {
        new Chart(salaryCanvas, {
            type: "line",
            data: {
                labels: data.salaries.map((item) => item[0]),
                datasets: [{ label: "Net Salary", data: data.salaries.map((item) => item[1]), borderColor: "#0ea37f", tension: 0.35, fill: false }]
            },
            options: { plugins: { legend: { position: "bottom" } }, scales: { y: { beginAtZero: true } } }
        });
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("sidebar");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const darkModeToggle = document.getElementById("darkModeToggle");

    if (localStorage.getItem("smartEmsDarkMode") === "enabled") {
        document.body.classList.add("dark-mode");
    }

    if (darkModeToggle) {
        darkModeToggle.addEventListener("click", () => {
            document.body.classList.toggle("dark-mode");
            localStorage.setItem("smartEmsDarkMode", document.body.classList.contains("dark-mode") ? "enabled" : "disabled");
        });
    }

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener("click", () => sidebar.classList.toggle("open"));
    }

    document.querySelectorAll(".confirm-form").forEach((form) => {
        form.addEventListener("submit", (event) => {
            const message = form.dataset.message || "Are you sure?";
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    document.querySelectorAll(".needs-validation").forEach((form) => {
        form.addEventListener("submit", (event) => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });
});
