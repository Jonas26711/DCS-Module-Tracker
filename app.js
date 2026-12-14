
/* =========================================
   DCS MODULE PRICE TRACKER
   WEBSITE VERSION 2.0
========================================= */

"use strict";

// -----------------------------------------
// STORAGE
// -----------------------------------------

const STORAGE = {
  modules: "dcs_mpt_modules_v2",
  alerts: "dcs_mpt_alerts_v2"
};

function loadStorage(key, fallback) {
  try {
    const saved = localStorage.getItem(key);
    return saved ? JSON.parse(saved) : fallback;
  } catch {
    return fallback;
  }
}

function saveStorage(key, data) {
  localStorage.setItem(key, JSON.stringify(data));
}

// -----------------------------------------
// INITIAL MODULES
// -----------------------------------------

const defaultModules = [
  {
    id: "hornet",
    name: "F/A-18C Hornet",
    category: "Aircraft",
    description: "Carrier-capable multirole fighter",
    price: 79.99,
    lowest: 39.99,
    custom: false
  },
  {
    id: "viper",
    name: "F-16C Viper",
    category: "Aircraft",
    description: "Modern multirole fighter",
    price: 79.99,
    lowest: 39.99,
    custom: false
  },
  {
    id: "tomcat",
    name: "F-14 Tomcat",
    category: "Aircraft",
    description: "Carrier-based interceptor",
    price: 79.99,
    lowest: 39.99,
    custom: false
  },
  {
    id: "apache",
    name: "AH-64D Apache",
    category: "Helicopter",
    description: "Advanced attack helicopter",
    price: 79.99,
    lowest: 39.99,
    custom: false
  },
  {
    id: "strike-eagle",
    name: "F-15E Strike Eagle",
    category: "Aircraft",
    description: "Dual-role strike fighter",
    price: 69.99,
    lowest: 34.99,
    custom: false
  },
  {
    id: "a10",
    name: "A-10C II Tank Killer",
    category: "Aircraft",
    description: "Close air support aircraft",
    price: 79.99,
    lowest: 39.99,
    custom: false
  },
  {
    id: "supercarrier",
    name: "Supercarrier",
    category: "Asset",
    description: "Aircraft carrier expansion",
    price: 49.99,
    lowest: 24.99,
    custom: false
  },
  {
    id: "jf17",
    name: "JF-17 Thunder",
    category: "Aircraft",
    description: "Multirole combat aircraft",
    price: 69.99,
    lowest: 34.99,
    custom: false
  }
];

let modules = loadStorage(STORAGE.modules, defaultModules);
let alerts = loadStorage(STORAGE.alerts, []);
let selectedModule = null;

// -----------------------------------------
// ELEMENTS
// -----------------------------------------

const $ = id => document.getElementById(id);

const views = {
  modules: $("modulesView"),
  detail: $("detailView"),
  alerts: $("alertsView")
};

// -----------------------------------------
// HELPERS
// -----------------------------------------

function formatPrice(value) {
  return "$" + Number(value).toFixed(2);
}

function getModule(id) {
  return modules.find(module => module.id === id);
}

function saveModules() {
  saveStorage(STORAGE.modules, modules);
}

function saveAlerts() {
  saveStorage(STORAGE.alerts, alerts);
}

function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;"
  })[char]);
}

function categoryName(category) {
  const names = {
    Aircraft: "Flugzeug",
    Helicopter: "Hubschrauber",
    Asset: "Erweiterung",
    Campaign: "Kampagne"
  };

  return names[category] || category;
}

function categoryIcon(category) {
  const icons = {
    Aircraft: "✈",
    Helicopter: "◈",
    Asset: "▣",
    Campaign: "◉"
  };

  return icons[category] || "✈";
}

// -----------------------------------------
// NAVIGATION
// -----------------------------------------

function showView(viewName) {
  Object.entries(views).forEach(([name, element]) => {
    element.classList.toggle("active", name === viewName);
  });

  document.querySelectorAll(".nav-link").forEach(button => {
    button.classList.toggle(
      "active",
      button.dataset.view === viewName
    );
  });

  window.scrollTo({ top: 0, behavior: "smooth" });

  if (viewName === "modules") renderModules();
  if (viewName === "alerts") renderAlerts();
}

function initializeNavigation() {
  document.querySelectorAll("[data-view]").forEach(button => {
    button.addEventListener("click", () => {
      showView(button.dataset.view);
    });
  });

  $("homeButton").addEventListener("click", event => {
    event.preventDefault();
    showView("modules");
  });

  $("backButton").addEventListener("click", () => {
    showView("modules");
  });

  $("goModulesButton").addEventListener("click", () => {
    showView("modules");
  });
}

// -----------------------------------------
// MODULE OVERVIEW
// -----------------------------------------

function renderModules() {
  const search = $("searchInput").value.toLowerCase();
  const category = $("categoryFilter").value;
  const sort = $("sortFilter").value;

  let filtered = modules.filter(module => {
    const matchesSearch =
      module.name.toLowerCase().includes(search);

    const matchesCategory =
      category === "all" || module.category === category;

    return matchesSearch && matchesCategory;
  });

  if (sort === "name") {
    filtered.sort((a, b) => a.name.localeCompare(b.name));
  }

  if (sort === "price-low") {
    filtered.sort((a, b) => a.price - b.price);
  }

  if (sort === "price-high") {
    filtered.sort((a, b) => b.price - a.price);
  }

  $("totalModules").textContent = modules.length;
  $("totalAlerts").textContent = alerts.length;
  $("navAlertCount").textContent = alerts.length;

  $("moduleGrid").innerHTML = filtered.map(module => `
    <article class="module-card">
      <div class="module-art ${escapeHTML(module.category.toLowerCase())}">
        <span>${categoryIcon(module.category)}</span>
      </div>

      <div class="module-card-content">
        <div class="module-category">
          ${escapeHTML(categoryName(module.category))}
        </div>

        <div class="module-name">
          ${escapeHTML(module.name)}
        </div>

        <div class="module-description">
          ${escapeHTML(module.description || "DCS World Module")}
        </div>

        <div class="module-card-bottom">
          <div class="module-price">
            ${formatPrice(module.price)}
            <small>BEISPIELPREIS · USD</small>
          </div>

          <button class="open-module" data-open="${escapeHTML(module.id)}">
            Details ansehen →
          </button>
        </div>

        ${module.custom ? `
          <button class="remove-module" data-remove="${escapeHTML(module.id)}">
            Modul entfernen
          </button>
        ` : ""}
      </div>
    </article>
  `).join("");

  $("emptyState").hidden = filtered.length !== 0;

  document.querySelectorAll("[data-open]").forEach(button => {
    button.addEventListener("click", () => {
      openModule(button.dataset.open);
    });
  });

  document.querySelectorAll("[data-remove]").forEach(button => {
    button.addEventListener("click", () => {
      removeModule(button.dataset.remove);
    });
  });
}

// -----------------------------------------
// MODULE DETAIL
// -----------------------------------------

function openModule(id) {
  const module = getModule(id);

  if (!module) return;

  selectedModule = module;

  $("detailCategory").textContent =
    categoryName(module.category).toUpperCase();

  $("detailName").textContent = module.name;
  $("detailDescription").textContent = module.description;
  $("detailPrice").textContent = formatPrice(module.price);
  $("detailLowest").textContent = formatPrice(module.lowest);
  $("chartCurrentPrice").textContent = formatPrice(module.price);
  $("analysisCurrent").textContent = formatPrice(module.price);
  $("analysisLowest").textContent = formatPrice(module.lowest);

  $("analysisDifference").textContent =
    formatPrice(module.price - module.lowest);

  $("detailUpdated").textContent = module.custom
    ? "Manuell eingetragen"
    : "Demo-Daten";

  $("alarmPrice").value = module.lowest.toFixed(2);

  renderChart(module);

  showView("detail");
}

// -----------------------------------------
// PRICE CHART
// -----------------------------------------

function generateDemoHistory(module, days) {
  const count = days === 30 ? 10 : days === 90 ? 12 : 18;
  const values = [];

  const lowest = Math.max(1, module.lowest);
  const current = module.price;

  const variation = current - lowest;

  for (let i = 0; i < count; i++) {
    const progress = i / (count - 1);

    let value = current - variation *
      (0.25 + 0.65 * Math.sin(progress * Math.PI));

    value += Math.sin(i * 2.2) * variation * 0.07;

    value = Math.max(lowest, Math.min(current, value));

    values.push(value);
  }

  values[values.length - 1] = current;

  return values;
}

function renderChart(module) {
  const days = Number($("detailRange").value);
  const values = generateDemoHistory(module, days);

  const width = 800;
  const height = 250;
  const padding = 12;

  const max = Math.max(...values) * 1.15;
  const min = 0;

  const x = index =>
    padding + index / (values.length - 1) * (width - padding * 2);

  const y = value =>
    height - padding -
    (value - min) / (max - min) * (height - padding * 2);

  const points = values.map((value, index) => ({
    x: x(index),
    y: y(value)
  }));

  const line = points.map((point, index) =>
    `${index === 0 ? "M" : "L"} ${point.x} ${point.y}`
  ).join(" ");

  const area = `
    ${line}
    L ${width - padding} ${height - padding}
    L ${padding} ${height - padding}
    Z
  `;

  $("chartLine").setAttribute("d", line);
  $("chartArea").setAttribute("d", area);

  const grid = [0, 1, 2, 3].map(index => {
    const position = 12 + index * 75;

    return `
      <line x1="0" y1="${position}" x2="800" y2="${position}"/>
    `;
  }).join("");

  $("chartGrid").innerHTML = grid;

  const labels = days === 30
    ? ["Vor 30 Tagen", "Vor 20 Tagen", "Vor 10 Tagen", "Heute"]
    : days === 90
      ? ["Vor 90 Tagen", "Vor 60 Tagen", "Vor 30 Tagen", "Heute"]
      : days === 180
        ? ["Vor 6 Monaten", "Vor 4 Monaten", "Vor 2 Monaten", "Heute"]
        : ["Vor 1 Jahr", "Vor 9 Monaten", "Vor 6 Monaten", "Heute"];

  $("chartDates").innerHTML = labels.map(label =>
    `<span>${label}</span>`
  ).join("");
}

// -----------------------------------------
// CHART RANGE
// -----------------------------------------

$("detailRange").addEventListener("change", () => {
  if (selectedModule) {
    renderChart(selectedModule);
  }
});

// -----------------------------------------
// ADD MODULE
// -----------------------------------------

function initializeAddModule() {
  const modal = $("addModal");

  $("addModuleButton").addEventListener("click", () => {
    modal.classList.add("open");
  });

  $("closeModal").addEventListener("click", () => {
    modal.classList.remove("open");
  });

  modal.addEventListener("click", event => {
    if (event.target === modal) {
      modal.classList.remove("open");
    }
  });

  $("addModuleForm").addEventListener("submit", event => {
    event.preventDefault();

    const name = $("newModuleName").value.trim();
    const category = $("newModuleCategory").value;
    const price = Number($("newModulePrice").value);

    if (!name || !Number.isFinite(price) || price <= 0) return;

    const id = "custom-" + Date.now();

    modules.push({
      id,
      name,
      category,
      description: "Eigenes DCS-Modul",
      price,
      lowest: price,
      custom: true
    });

    saveModules();

    $("addModuleForm").reset();
    modal.classList.remove("open");

    renderModules();
  });
}

function removeModule(id) {
  const module = getModule(id);

  if (!module || !module.custom) return;

  if (!confirm(`Möchtest du ${module.name} wirklich entfernen?`)) {
    return;
  }

  modules = modules.filter(item => item.id !== id);

  alerts = alerts.filter(alert => alert.moduleId !== id);

  saveModules();
  saveAlerts();

  renderModules();
}

// -----------------------------------------
// PRICE ALERTS
// -----------------------------------------

function initializeAlarmForm() {
  $("alarmForm").addEventListener("submit", event => {
    event.preventDefault();

    if (!selectedModule) return;

    const target = Number($("alarmPrice").value);

    if (!Number.isFinite(target) || target <= 0) {
      alert("Bitte gib einen gültigen Wunschpreis ein.");
      return;
    }

    const existing = alerts.find(alert =>
      alert.moduleId === selectedModule.id &&
      alert.target === target
    );

    if (existing) {
      alert("Dieser Preisalarm existiert bereits.");
      return;
    }

    alerts.push({
      id: Date.now(),
      moduleId: selectedModule.id,
      target,
      created: new Date().toISOString(),
      active: true
    });

    saveAlerts();

    renderAlerts();
    renderModules();

    alert("Dein Preisalarm wurde gespeichert.");
  });
}

function renderAlerts() {
  $("alertTotal").textContent = alerts.length;

  $("activeAlerts").textContent =
    alerts.filter(alert => alert.active).length;

  $("navAlertCount").textContent = alerts.length;
  $("totalAlerts").textContent = alerts.length;

  $("emptyAlerts").hidden = alerts.length !== 0;

  $("alertList").innerHTML = alerts.map(alert => {
    const module = getModule(alert.moduleId);

    if (!module) return "";

    return `
      <article class="alert-item">
        <div>
          <strong>${escapeHTML(module.name)}</strong>
          <small>Wunschpreis · ${new Date(alert.created).toLocaleDateString("de-DE")}</small>
        </div>

        <div class="alert-actions">
          <span class="alert-enabled">AKTIV</span>
          <strong class="alert-target">${formatPrice(alert.target)}</strong>
          <button class="delete-alert" data-delete-alert="${alert.id}">
            Löschen
          </button>
        </div>
      </article>
    `;
  }).join("");

  document.querySelectorAll("[data-delete-alert]").forEach(button => {
    button.addEventListener("click", () => {
      deleteAlert(Number(button.dataset.deleteAlert));
    });
  });
}

function deleteAlert(id) {
  alerts = alerts.filter(alert => alert.id !== id);

  saveAlerts();
  renderAlerts();
  renderModules();
}

// -----------------------------------------
// SEARCH AND FILTERS
// -----------------------------------------

$("searchInput").addEventListener("input", renderModules);
$("categoryFilter").addEventListener("change", renderModules);
$("sortFilter").addEventListener("change", renderModules);

// -----------------------------------------
// START APPLICATION
// -----------------------------------------

function initializeApp() {
  initializeNavigation();
  initializeAddModule();
  initializeAlarmForm();

  renderModules();
  renderAlerts();

  console.log("DCS MODULE PRICE TRACKER INITIALIZED");
  console.log("VERSION 2.0");
}

document.addEventListener("DOMContentLoaded", initializeApp);
