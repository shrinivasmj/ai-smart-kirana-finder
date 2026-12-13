(function () {
  window.LocationManager = {
    request(callback, statusCallback) {
      if (!navigator.geolocation) {
        statusCallback("Geolocation is not supported by this browser.");
        callback(null, "unavailable");
        return;
      }

      const permissionState = navigator.permissions && navigator.permissions.query
        ? navigator.permissions
          .query({ name: "geolocation" })
          .then((permission) => permission.state)
          .catch(() => "unknown")
        : Promise.resolve("unknown");

      statusCallback("Requesting browser location permission…");
      navigator.geolocation.getCurrentPosition(
        (position) => {
          callback(
            {
              latitude: position.coords.latitude,
              longitude: position.coords.longitude,
            },
            null
          );
        },
        (error) => {
          let message;
          let code;
          if (error.code === error.PERMISSION_DENIED) {
            code = "denied";
            permissionState.then((state) => {
              statusCallback(
                state === "denied"
                  ? "Location is blocked for this site. Change its browser Location setting to Allow, then retry."
                  : "Location permission was denied. Allow location for this site in your browser settings, then retry."
              );
            });
            message = "Location permission is needed to search nearby. Check this site's browser Location setting.";
          } else if (error.code === error.TIMEOUT) {
            code = "timeout";
            message = "Location request timed out. Retry or enter coordinates manually.";
          } else if (error.code === error.POSITION_UNAVAILABLE) {
            code = "unavailable";
            permissionState.then((state) => {
              if (state === "granted") {
                statusCallback(
                  "Location access is already allowed, but your device could not provide coordinates. Check Windows Location services or enter coordinates manually."
                );
              }
            });
            message = "Your browser could not get a location from your device. Check Windows Location services or enter coordinates manually.";
          } else {
            code = "unavailable";
            message = "Your location could not be determined. Enter coordinates manually.";
          }
          statusCallback(message);
          callback(null, code);
        },
        { enableHighAccuracy: false, timeout: 20000, maximumAge: 60000 }
      );
    },
  };
}());
