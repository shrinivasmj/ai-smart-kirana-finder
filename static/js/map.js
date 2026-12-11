(function () {
  let map;
  let userMarker;
  let shopMarkers = new Map();
  let routeLayer;

  const userIcon = L.divIcon({
    className: "user-location-icon",
    html: '<div class="current-location-dot"><span></span></div>',
    iconSize: [18, 18],
    iconAnchor: [9, 9],
  });

  const shopIcon = L.divIcon({
    className: "shop-marker-icon",
    html: '<div class="shop-marker-dot"><svg viewBox="0 0 24 24"><path d="M3 9h18l-2-5H5L3 9Zm2 0v11h14V9M9 20v-7h6v7"/></svg></div>',
    iconSize: [28, 28],
    iconAnchor: [14, 28],
  });

  const selectedShopIcon = L.divIcon({
    className: "shop-marker-icon selected",
    html: '<div class="shop-marker-dot selected"><svg viewBox="0 0 24 24"><path d="M3 9h18l-2-5H5L3 9Zm2 0v11h14V9M9 20v-7h6v7"/></svg></div>',
    iconSize: [32, 32],
    iconAnchor: [16, 32],
  });

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatDistance(metres) {
    if (metres >= 1000) return `${(metres / 1000).toFixed(1)} km`;
    return `${Math.round(metres)} m`;
  }

  function shopKey(shop) {
    return String(shop.shop_id || (String(shop.osm_type) + ":" + String(shop.osm_id)));
  }

  window.MapManager = {
    init() {
      map = L.map("map", { zoomControl: true }).setView([20.5937, 78.9629], 5);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: "&copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a> contributors",
      }).addTo(map);
    },

    setUserLocation(latitude, longitude) {
      if (userMarker) map.removeLayer(userMarker);
      userMarker = L.marker([latitude, longitude], {
        icon: userIcon,
        title: "Your location",
      }).addTo(map);
      userMarker.bindPopup("Your current location");
    },

    setShops(shops) {
      shopMarkers.forEach((marker) => map.removeLayer(marker));
      shopMarkers = new Map();

      shops.forEach((shop) => {
        const name = shop.name || "Unnamed shop";
        const distance = formatDistance(shop.distance_m);
        const address = shop.address || "Address not available";
        const popup = `
          <strong>${escapeHtml(name)}</strong><br>
          Approximate distance: ${escapeHtml(distance)}<br>
          ${escapeHtml(address)}
        `;
        const marker = L.marker([shop.latitude, shop.longitude], {
          icon: shopIcon,
          title: name,
        }).bindPopup(popup);
        marker.on("click", () => {
          if (window.App) window.App.selectShop(shop, "marker");
        });
        marker.addTo(map);
        shopMarkers.set(shopKey(shop), marker);
      });
    },

    selectShop(shop) {
      shopMarkers.forEach((marker) => marker.setIcon(shopIcon));
      const key = shopKey(shop);
      const marker = shopMarkers.get(key);
      if (marker) {
        marker.setIcon(selectedShopIcon);
        marker.openPopup();
        map.panTo([shop.latitude, shop.longitude]);
      }
    },

    fitBounds(latitude, longitude) {
      const points = [[latitude, longitude]];
      shopMarkers.forEach((marker) => points.push(marker.getLatLng()));
      if (points.length === 1) {
        map.setView(points[0], 14);
        return;
      }
      map.fitBounds(L.latLngBounds(points).pad(0.15), { maxZoom: 16 });
    },

    drawRoute(geometry) {
      if (routeLayer) map.removeLayer(routeLayer);
      if (!geometry || geometry.type !== "LineString") return false;
      routeLayer = L.geoJSON(geometry, {
        style: {
          color: "#2563EB",
          weight: 5,
          opacity: 0.9,
        },
      }).addTo(map);
      map.fitBounds(routeLayer.getBounds().pad(0.15));
      return true;
    },

    clearRoute() {
      if (routeLayer) {
        map.removeLayer(routeLayer);
        routeLayer = null;
      }
    },
  };
}());
