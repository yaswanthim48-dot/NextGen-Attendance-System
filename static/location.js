
function getStudentLocation() {

    const status = document.getElementById("location-status");

    if (!navigator.geolocation) {
        status.textContent = "GPS is not supported.";
        return;
    }

    status.textContent = "Getting your location...";

    navigator.geolocation.getCurrentPosition(

        async function (position) {

            const data = {
                latitude: position.coords.latitude,
                longitude: position.coords.longitude,
                accuracy: position.coords.accuracy
            };

            try {

                const response = await fetch("/location/verify", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                status.textContent = result.message;

            } catch (error) {

                status.textContent = "Location verification request failed.";

            }
        },

        function (error) {

            status.textContent = "Location permission denied or unavailable.";

        },

        {
            enableHighAccuracy: true,
            timeout: 15000,
            maximumAge: 0
        }
    );
}
