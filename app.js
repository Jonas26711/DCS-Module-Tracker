
/* =========================================
   DCS MODULE PRICE TRACKER
   PHASE 1 - APPLICATION CORE
========================================= */

"use strict";

// -----------------------------------------
// DEMO DATA
// -----------------------------------------

const demoModules = [
  {
    name: "F/A-18C Hornet",
    category: "Aircraft",
    price: 79.99,
    lowest: 39.99,
    status: "MONITORING"
  },
  {
    name: "F-16C Viper",
    category: "Aircraft",
    price: 79.99,
    lowest: 39.99,
    status: "MONITORING"
  },
  {
    name: "F-15E Strike Eagle",
    category: "Aircraft",
    price: 69.99,
    lowest: 34.99,
    status: "MONITORING"
  },
  {
    name: "AH-64D Apache",
    category: "Aircraft",
    price: 79.99,
    lowest: 39.99,
    status: "MONITORING"
  },
  {
    name: "Supercarrier",
    category: "Asset",
    price: 49.99,
    lowest: 24.99,
    status: "MONITORING"
  },
  {
    name: "A-10C II Tank Killer",
    category: "Aircraft",
    price: 79.99,
    lowest: 39.99,
    status: "MONITORING"
  },
  {
    name: "JF-17 Thunder",
    category: "Aircraft",
    price: 69.99,
    lowest: 34.99,
    status: "MONITORING"
  },
  {
    name: "F-14 Tomcat",
    category: "Aircraft",
    price: 79.99,
    lowest: 39.99,
    status: "MONITORING"
  }
];

const pages = {
  dashboard: {
    title: "DASHBOARD",
    heading: "COMMAND DASHBOARD",
    description: "Alle wichtigen Informationen zu deinen DCS-Modulen."
  },

  modules: {
    title: "MODULE & PREISE",
    heading: "MODULE DATABASE",
    description: "Verwalte deine überwachten DCS-Module."
  },

  history: {
    title: "PREISVERLÄUFE",
    heading: "PRICE INTELLIGENCE",
    description: "Beobachte die Preisentwicklung deiner Module."
  },

  alerts: {
    title: "PREISALARME",
    heading: "ALERT CONTROL",
    description: "Verwalte deine individuellen Preisalarme."
  },

  settings: {
    title: "EINSTELLUNGEN",
    heading: "SYSTEM CONFIGURATION",
    description: "Konfiguriere deinen DCS Module Price Tracker."
  }
};

// -----------------------------------------
// DATE AND TIME
// -----------------------------------------

function updateDate() {
  const dateElement = document.getElementById("currentDate");

  if (!dateElement) return;

  const now = new Date();

  dateElement.textContent = new Intl.DateTimeFormat("de-DE", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric"
  }).format(now);
}

// -----------------------------------------
// MODULE TABLE
// -----------------------------------------

function renderModuleTable() {
  const table = document.getElementById("moduleTable");

  if (!table) return;

  table.innerHTML = demoModules.slice(0, 3).map(module => `
    <tr>
      <td><strong>${module.name}</strong></td>
      <td>${module.category}</td>
      <td>$${module.price.toFixed(2)}</td>
      <td>$${module.lowest.toFixed(2)}</td>
      <td>
        <span class="table-status">${module.status}</span>
      </td>
    </tr>
  `).join("");

  document.getElementById("moduleCount").textContent =
    String(demoModules.length).padStart(2, "0");
}

// -----------------------------------------
// NAVIGATION
// -----------------------------------------

function createPlaceholder() {
  const placeholder = document.createElement("section");

  placeholder.id = "pagePlaceholder";
  placeholder.className = "panel";
  placeholder.hidden = true;

  placeholder.innerHTML = `
    <div class="panel-kicker">SYSTEM MODULE</div>
    <h2 id="placeholderTitle">COMING SOON</h2>

    <div class="placeholder-content">
      <div class="placeholder-icon">◈</div>
      <h3 id="placeholderHeading">FEATURE UNDER DEVELOPMENT</h3>
      <p id="placeholderDescription">
        Dieser Bereich wird in einer späteren Entwicklungsphase aktiviert.
      </p>
      <span class="placeholder-tag">DEVELOPMENT IN PROGRESS</span>
    </div>
  `;

  const notice = document.querySelector(".demo-notice");

  notice.insertAdjacentElement("afterend", placeholder);

  return placeholder;
}

function initializeNavigation() {
  const navButtons = document.querySelectorAll("[data-page]");
  const shortcutButtons = document.querySelectorAll("[data-navigate]");

  const dashboardElements = [
    document.querySelector(".stats-grid"),
    document.querySelector(".dashboard-grid"),
    document.querySelector(".modules-panel")
  ];

  const placeholder = createPlaceholder();

  function navigate(page) {
    const config = pages[page];

    if (!config) return;

    document.querySelectorAll(".nav-item").forEach(button => {
      button.classList.toggle(
        "active",
        button.dataset.page === page
      );
    });

    document.getElementById("pageName").textContent =
      config.title;

    document.getElementById("pageTitle").textContent =
      config.heading;

    document.getElementById("pageDescription").textContent =
      config.description;

    const isDashboard = page === "dashboard";

    dashboardElements.forEach(element => {
      if (element) {
        element.hidden = !isDashboard;
      }
    });

    placeholder.hidden = isDashboard;

    if (!isDashboard) {
      document.getElementById("placeholderTitle").textContent =
        config.title;

      document.getElementById("placeholderHeading").textContent =
        config.heading;

      document.getElementById("placeholderDescription").textContent =
        config.description;
    }

    document.getElementById("sidebar").classList.remove("open");
  }

  navButtons.forEach(button => {
    button.addEventListener("click", () => {
      navigate(button.dataset.page);
    });
  });

  shortcutButtons.forEach(button => {
    button.addEventListener("click", () => {
      navigate(button.dataset.navigate);
    });
  });
}

// -----------------------------------------
// MOBILE MENU
// -----------------------------------------

function initializeMobileMenu() {
  const menuButton = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");

  menuButton.addEventListener("click", () => {
    sidebar.classList.toggle("open");
  });

  document.addEventListener("click", event => {
    const clickedInsideSidebar = sidebar.contains(event.target);
    const clickedMenu = menuButton.contains(event.target);

    if (!clickedInsideSidebar && !clickedMenu) {
      sidebar.classList.remove("open");
    }
  });
}

// -----------------------------------------
// CHART RANGE
// -----------------------------------------

function initializeChart() {
  const range = document.getElementById("chartRange");

  range.addEventListener("change", () => {
    const labels = {
      30: "30 DAYS",
      90: "90 DAYS",
      180: "6 MONTHS",
      365: "1 YEAR"
    };

    console.info(
      "Selected chart range:",
      labels[range.value]
    );

    // Real historical data will be connected later.
  });
}

// -----------------------------------------
// APPLICATION START
// -----------------------------------------

function initializeApp() {
  updateDate();
  renderModuleTable();
  initializeNavigation();
  initializeMobileMenu();
  initializeChart();

  console.log("--------------------------------");
  console.log("DCS MODULE PRICE TRACKER");
  console.log("PHASE 1 INITIALIZED");
  console.log("MODE: DEMO");
  console.log("--------------------------------");
}

document.addEventListener("DOMContentLoaded", initializeApp);
