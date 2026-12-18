document.addEventListener("DOMContentLoaded", function () {

    // Automatically hide success and error messages
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {

        setTimeout(function () {

            alert.style.transition = "opacity 0.5s ease";
            alert.style.opacity = "0";

            setTimeout(function () {
                alert.remove();
            }, 500);

        }, 4000);

    });


    // Confirm logout
    const logoutLinks = document.querySelectorAll(".logout-link");

    logoutLinks.forEach(function (link) {

        link.addEventListener("click", function (event) {

            const confirmed = confirm("Are you sure you want to logout?");

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // Prevent multiple form submissions
    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function () {

            const submitButton = form.querySelector(
                'button[type="submit"]'
            );

            if (submitButton) {
                submitButton.disabled = true;
                submitButton.textContent = "Please wait...";
            }

        });

    });

});