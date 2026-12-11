(function () {
  const elements = {
    findButton: document.getElementById("find-shops-button"),
    radius: document.getElementById("radius-select"),
    customRadiusPanel: document.getElementById("custom-radius-panel"),
    customRadiusValue: document.getElementById("custom-radius-value"),
    customRadiusUnit: document.getElementById("custom-radius-unit"),
    category: document.getElementById("category-select"),
    status: document.getElementById("location-status"),
    retryLocation: document.getElementById("retry-location-button"),
    showManual: document.getElementById("show-manual-button"),
    manualForm: document.getElementById("manual-location-form"),
    manualLatitude: document.getElementById("manual-latitude"),
    manualLongitude: document.getElementById("manual-longitude"),
    refresh: document.getElementById("refresh-button"),
    resultsList: document.getElementById("results-list"),
    resultsSummary: document.getElementById("results-summary"),
    toast: document.getElementById("toast"),
  };

  let currentLocation = null;
  let allShops = [];
  let selectedShop = null;
  let toastTimer = null;

  MapManager.init();

  function formatDistance(metres) {
    if (metres >= 1000) return (metres / 1000).toFixed(1) + " km";
    return Math.round(metres) + " m";
  }

  function showToast(message) {
    elements.toast.textContent = message;
    elements.toast.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => elements.toast.classList.add("hidden"), 4500);
  }

  function setStatus(message) {
    elements.status.textContent = message;
  }

  function setLoading(button, isLoading, loadingText, normalText) {
    button.disabled = isLoading;
    const label = button.querySelector("span");
    if (label) {
      label.textContent = isLoading ? loadingText : normalText;
    } else {
      button.textContent = isLoading ? loadingText : normalText;
    }
  }

  function getSelectedRadius() {
    if (elements.radius.value !== "custom") {
      return Number(elements.radius.value);
    }

    const value = Number(elements.customRadiusValue.value);
    if (!Number.isFinite(value) || value <= 0) {
      throw new Error("Enter a valid custom distance.");
    }

    const radiusInMetres = elements.customRadiusUnit.value === "kilometers"
      ? value * 1000
      : value;
    const radius = Math.round(radiusInMetres);

    if (radius < 100 || radius > 10000) {
      throw new Error("Custom distance must be between 100 metres and 10 kilometres.");
    }
    return radius;
  }

  function getFilteredShops() {
    const category = elements.category.value;
    if (category === "all") return allShops;
    return allShops.filter((shop) => shop.category === category);
  }

  function shopKey(shop) {
    return String(shop.shop_id || (String(shop.osm_type) + ":" + String(shop.osm_id)));
  }

  function createShopCard(shop) {
    const card = document.createElement("article");
    card.className = "shop-card" + (selectedShop && shopKey(selectedShop) === shopKey(shop) ? " selected" : "");
    card.tabIndex = 0;
    card.dataset.key = shopKey(shop);

    const titleRow = document.createElement("div");
    titleRow.className = "shop-card-title-row";
    const title = document.createElement("h3");
    title.textContent = shop.name || "Unnamed shop";
    const distance = document.createElement("span");
    distance.className = "distance";
    distance.textContent = formatDistance(shop.distance_m) + " approx.";
    titleRow.append(title, distance);

    const category = document.createElement("span");
    category.className = "category-pill";
    category.textContent = shop.category || "grocery";

    const address = document.createElement("p");
    address.className = "shop-meta";
    address.textContent = "Address: " + (shop.address || "Address not available");

    const actions = document.createElement("div");
    actions.className = "shop-actions";
    const mapButton = document.createElement("button");
    mapButton.type = "button";
    mapButton.innerHTML =
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3V6Z"/><path d="M9 3v15M15 6v15"/></svg><span>View on Map</span>';
    mapButton.addEventListener("click", (event) => {
      event.stopPropagation();
      window.App.selectShop(shop, "card");
    });
    const routeButton = document.createElement("button");
    routeButton.type = "button";
    routeButton.className = "route-action";
    routeButton.innerHTML =
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12h18M15 6l6 6-6 6"/><path d="M6 6h5v12H6z"/></svg><span>Get Route</span>';
    routeButton.addEventListener("click", (event) => {
      event.stopPropagation();
      window.App.selectShop(shop, "card");
      window.App.requestRoute(shop);
    });
    actions.append(mapButton, routeButton);

    card.append(titleRow, category, address);
    if (shop.opening_hours) {
      const hours = document.createElement("p");
      hours.className = "shop-meta";
      hours.textContent = "Opening hours: " + shop.opening_hours;
      card.append(hours);
    }
    if (shop.phone) {
      const phone = document.createElement("p");
      phone.className = "shop-meta";
      phone.textContent = "Phone: " + shop.phone;
      card.append(phone);
    }
    card.append(actions);

    card.addEventListener("click", () => window.App.selectShop(shop, "card"));
    card.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        window.App.selectShop(shop, "card");
      }
    });
    return card;
  }

  function renderShops() {
    const shops = getFilteredShops();
    elements.resultsList.replaceChildren();

    if (!allShops.length) {
      elements.resultsList.innerHTML =
        '<div class="empty-state"><div class="empty-icon" aria-hidden="true">⌖</div>' +
        "<p>No mapped shops were found in this radius.</p>" +
        "<small>Try expanding the radius or searching again later.</small></div>";
      elements.resultsSummary.textContent = "0 shops found";
      MapManager.setShops([]);
      return;
    }

    if (!shops.length) {
      elements.resultsList.innerHTML =
        '<div class="empty-state"><p>No shops match this category.</p>' +
        "<small>Choose All categories to show every result.</small></div>";
      elements.resultsSummary.textContent = "0 matching shops";
      MapManager.setShops([]);
      return;
    }

    shops.forEach((shop) => elements.resultsList.appendChild(createShopCard(shop)));
    elements.resultsSummary.textContent =
      shops.length + (shops.length === 1 ? " shop found" : " shops found");
    MapManager.setShops(shops);

    if (selectedShop) {
      const stillVisible = shops.some((shop) => shopKey(shop) === shopKey(selectedShop));
      if (!stillVisible) selectedShop = null;
    }
  }

  async function searchNearby() {
    if (!currentLocation) {
      showToast("Set your location before searching.");
      return;
    }

    let radius;
    try {
      radius = getSelectedRadius();
    } catch (error) {
      setStatus(error.message);
      showToast(error.message);
      if (elements.radius.value === "custom") {
        elements.customRadiusValue.focus();
      }
      return;
    }

    setLoading(elements.findButton, true, "Searching…", "Find Nearby Kirana Shops");
    setStatus("Searching mapped grocery shops…");
    elements.resultsList.innerHTML =
      '<div class="empty-state"><p>Searching nearby shops…</p></div>';

    try {
      const response = await fetch("/api/shops/nearby", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          latitude: currentLocation.latitude,
          longitude: currentLocation.longitude,
          radius,
        }),
      });
      const payload = await response.json();
      if (!response.ok || !payload.success) {
        throw new Error(payload.error || "The nearby shop search failed");
      }

      allShops = payload.shops || [];
      selectedShop = null;
      MapManager.clearRoute();
      elements.refresh.classList.remove("hidden");
      setStatus(
        allShops.length
          ? "Location found. " + allShops.length + " mapped shops returned."
          : "Location found, but no mapped shops were found in this radius."
      );
      renderShops();
      if (allShops.length) MapManager.fitBounds(currentLocation.latitude, currentLocation.longitude);
    } catch (error) {
      allShops = [];
      elements.resultsList.innerHTML =
        '<div class="empty-state"><p>Search unavailable</p><small>' +
        error.message +
        "</small></div>";
      elements.resultsSummary.textContent = "Search failed";
      setStatus(error.message);
      showToast(error.message);
    } finally {
      setLoading(elements.findButton, false, "Searching…", "Find Nearby Kirana Shops");
    }
  }

  async function requestRoute(shop) {
    if (!currentLocation) {
      showToast("Set your location before requesting a route.");
      return;
    }

    setStatus("Requesting route to " + (shop.name || "selected shop") + "…");
    try {
      const response = await fetch("/api/route", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          origin: currentLocation,
          destination: {
            latitude: shop.latitude,
            longitude: shop.longitude,
          },
        }),
      });
      const payload = await response.json();
      if (!response.ok || !payload.success) throw new Error(payload.error || "Route unavailable");

      const drawn = MapManager.drawRoute(payload.geometry);
      if (!drawn) throw new Error("The route geometry could not be displayed");

      const kilometres = payload.distance_m >= 1000
        ? (payload.distance_m / 1000).toFixed(1) + " km"
        : Math.round(payload.distance_m) + " m";
      const minutes = Math.max(1, Math.round(payload.duration_s / 60));
      setStatus(
        "Route found: " + kilometres + " driving distance, about " +
        minutes + " min. This is OSRM's returned route, not live traffic."
      );
      showToast("Route found: " + kilometres + ", about " + minutes + " min");
    } catch (error) {
      MapManager.clearRoute();
      setStatus(error.message);
      showToast(error.message);
    }
  }

  function selectShop(shop, source) {
    selectedShop = shop;
    renderShops();
    MapManager.selectShop(shop);

    if (source === "marker") {
      const card = Array.from(document.querySelectorAll(".shop-card"))
        .find((item) => item.dataset.key === shopKey(shop));
      if (card) card.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
  }

  function acquireLocation() {
    elements.retryLocation.classList.add("hidden");
    elements.showManual.classList.remove("hidden");
    elements.findButton.disabled = true;
    LocationManager.request(
      (location, errorCode) => {
        elements.findButton.disabled = false;
        if (!location) {
          if (errorCode === "denied" || errorCode === "timeout" || errorCode === "unavailable") {
            elements.retryLocation.classList.remove("hidden");
          }
          elements.manualForm.classList.remove("hidden");
          return;
        }

        currentLocation = location;
        MapManager.setUserLocation(location.latitude, location.longitude);
        setStatus("Location found. Searching nearby shops…");
        elements.manualForm.classList.add("hidden");
        searchNearby();
      },
      setStatus
    );
  }

  elements.findButton.addEventListener("click", acquireLocation);
  elements.retryLocation.addEventListener("click", acquireLocation);
  elements.refresh.addEventListener("click", searchNearby);
  elements.category.addEventListener("change", renderShops);
  elements.radius.addEventListener("change", () => {
    const isCustom = elements.radius.value === "custom";
    elements.customRadiusPanel.classList.toggle("hidden", !isCustom);
    if (isCustom) {
      elements.customRadiusValue.focus();
    }
  });
  elements.customRadiusUnit.addEventListener("change", () => {
    const isKilometres = elements.customRadiusUnit.value === "kilometers";
    elements.customRadiusValue.min = isKilometres ? "0.1" : "100";
    elements.customRadiusValue.max = isKilometres ? "10" : "10000";
    elements.customRadiusValue.placeholder = isKilometres ? "e.g. 2.5" : "e.g. 750";
  });
  elements.showManual.addEventListener("click", () => {
    elements.manualForm.classList.toggle("hidden");
  });

  elements.manualForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const latitude = Number(elements.manualLatitude.value);
    const longitude = Number(elements.manualLongitude.value);
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude) ||
        latitude < -90 || latitude > 90 || longitude < -180 || longitude > 180) {
      setStatus("Enter a valid latitude and longitude.");
      showToast("Invalid coordinates");
      return;
    }
    currentLocation = { latitude, longitude };
    MapManager.setUserLocation(latitude, longitude);
    setStatus("Manual location set. Searching nearby shops…");
    elements.manualForm.classList.add("hidden");
    searchNearby();
  });

  const chatForm = document.getElementById("chat-form");
  const chatInput = document.getElementById("chat-input");
  chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = chatInput.value.trim();
    if (!message) return;
    chatInput.value = "";
    ChatbotManager.addMessage("user", message);
    ChatbotManager.setLoading(true);
    ChatbotManager.showTyping();
    try {
      const answer = await ChatbotManager.send(
        message,
        allShops,
        selectedShop ? shopKey(selectedShop) : null
      );
      await new Promise((resolve) => setTimeout(resolve, 900));
      ChatbotManager.hideTyping();
      ChatbotManager.addMessage("assistant", answer);
    } catch (error) {
      await new Promise((resolve) => setTimeout(resolve, 700));
      ChatbotManager.hideTyping();
      ChatbotManager.addMessage("assistant", "AI unavailable: " + error.message);
      showToast(error.message);
    } finally {
      ChatbotManager.setLoading(false);
      chatInput.focus();
    }
  });

  document.getElementById("clear-chat-button").addEventListener("click", () => {
    ChatbotManager.clear();
  });
  document.querySelectorAll("[data-prompt]").forEach((button) => {
    button.addEventListener("click", () => {
      chatInput.value = button.dataset.prompt;
      chatForm.requestSubmit();
    });
  });

  window.App = {
    selectShop,
    requestRoute,
  };
}());
