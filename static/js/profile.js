// Profile form validation
document.addEventListener("DOMContentLoaded", function () {

    const form = document.querySelector("form");

    form.addEventListener("submit", function (event) {

        const fullName = document.querySelector(
            'input[name="full_name"]'
        ).value.trim();

        const phone = document.querySelector(
            'input[name="phone"]'
        ).value.trim();

        if (!fullName) {
            alert("Please enter your full name.");
            event.preventDefault();
            return;
        }

        if (phone && !/^[0-9]{10,15}$/.test(phone)) {
            alert("Please enter a valid phone number.");
            event.preventDefault();
        }

    });

});