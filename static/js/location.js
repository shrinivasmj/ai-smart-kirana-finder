(function () {
  window.LocationManager = {
    request(callback, statusCallback) {
      if (!navigator.geolocation) {
        statusCallback("Geolocation is not supported by this browser.");
        callback(null, "unavailable");
        return;
      }

      statusCallback("Waiting for location permission…");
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
            message = "Location permission was denied. Enter coordinates manually or retry.";
          } else if (error.code === error.TIMEOUT) {
            code = "timeout";
            message = "Location request timed out. Retry or enter coordinates manually.";
          } else {
            code = "unavailable";
            message = "Your location could not be determined. Enter coordinates manually.";
          }
          statusCallback(message);
          callback(null, code);
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }
      );
    },
  };
}());
