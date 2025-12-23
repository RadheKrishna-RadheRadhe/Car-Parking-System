const indianCarPlateRegex = /^[A-Z]{2}[ -]?[0-9]{2}[ -]?[A-Z]{1,2}[ -]?[0-9]{4}$/;

const entryForm = document.getElementById("entryForm");

if (entryForm) {
    entryForm.addEventListener("submit", async function (e) {
        e.preventDefault();

        const vehicleInput = document.getElementById("vehicleNumber");
        const hasTicketRadio = document.querySelector('input[name="hasTicket"]:checked');
        const msg = document.getElementById("message");
        const submitBtn = e.target.querySelector('button[type="submit"]');

        const vehicleNumber = vehicleInput?.value.trim().toUpperCase();

        const carType = document.getElementById("carType")?.value;

        if (!carType) {
            if (msg) msg.innerText = "Please select your car type.";
            return;
        }

        // Validate vehicle number format
        if (!vehicleNumber || !indianCarPlateRegex.test(vehicleNumber)) {
            if (msg) msg.innerText = "Please enter a valid vehicle number (e.g., MH12AB1234).";
            return;
        }

        if (!hasTicketRadio) {
            if (msg) msg.innerText = "Please select ticket option.";
            return;
        }

        const payload = {
            vehicle_number: vehicleNumber,
            has_ticket: hasTicketRadio.value === "yes",
            car_type: carType
        };

        if (payload.has_ticket) {
            const ticketKey = document.getElementById("ticketKey").value.trim();
            if (!ticketKey) {
                if (msg) msg.innerText = "Please enter your movie ticket key.";
                return;
            }
            payload.ticket_id = ticketKey;
        }

        if (submitBtn) submitBtn.disabled = true;
        if (msg) msg.innerText = "Assigning slot...";

        try {
            const response = await fetch("http://localhost:5000/api/assign-slot", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            let result = {};
            try {
                result = await response.json();
            } catch {
                result.message = "Unexpected server response.";
            }

            if (response.ok) {
                localStorage.setItem("parkingInfo", JSON.stringify(result));
                window.location.href = "dashboard.html";
            } else if (response.status === 409) {
                if (msg) msg.innerText = result.message || "This vehicle already has an assigned parking slot.";
            } else {
                if (msg) msg.innerText = result.message || "Failed to assign slot.";
            }
        } catch (error) {
            console.error("Error:", error);
            if (msg) msg.innerText = "Server error. Please try again.";
        } finally {
            if (submitBtn) submitBtn.disabled = false;
        }
    });
}

document.getElementById("themeSwitch").addEventListener("click", () => {
    document.body.classList.toggle("dark-mode");
    const isDark = document.body.classList.contains("dark-mode");
    document.getElementById("themeIcon").src = isDark ? "../icons/dark.png" : "../icons/light.png";
    localStorage.setItem("theme", isDark ? "dark" : "light");
});

// On load, apply saved theme
document.addEventListener("DOMContentLoaded", () => {
    const savedTheme = localStorage.getItem("theme");
    if (savedTheme === "dark") {
        document.body.classList.add("dark-mode");
        document.getElementById("themeIcon").src = "../icons/dark.png";
    }
});

async function goToDashboard() {
    const vehicleInput = document.getElementById("vehicleNumber");
    const msg = document.getElementById("message");
    const vehicleNumber = vehicleInput?.value.trim().toUpperCase();

    if (!vehicleNumber) {
        if (msg) msg.innerText = "Please enter your vehicle number first.";
        return;
    }

    try {
        const res = await fetch("http://localhost:5000/api/get-parking", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ vehicle_number: vehicleNumber })
        });

        const result = await res.json();

        if (res.ok) {
            localStorage.setItem("parkingInfo", JSON.stringify(result));
            window.location.href = "dashboard.html";
        } else {
            if (msg) msg.innerText = result.message || "No active parking found.";
        }
    } catch (err) {
        console.error("Error:", err);
        if (msg) msg.innerText = "Server error. Please try again.";
    }
}

async function checkout() {
    const vehicleInput = document.getElementById("vehicleNumber");
    const msg = document.getElementById("message");
    const vehicleNumber = vehicleInput?.value.trim().toUpperCase();

    if (!vehicleNumber) {
        if (msg) msg.innerText = "Please enter your vehicle number first.";
        return;
    }

    try {
        const res = await fetch("http://localhost:5000/api/checkout", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ vehicle_number: vehicleNumber })
        });

        const result = await res.json();

        if (res.ok) {
            if (msg) msg.style.color = "green";
            msg.innerText = result.message || "Checkout successful!";
            localStorage.removeItem("parkingInfo"); // clear dashboard cache
        } else {
            if (msg) msg.style.color = "red";
            msg.innerText = result.message || "Checkout failed.";
        }
    } catch (err) {
        console.error("Error:", err);
        msg.innerText = "Server error. Please try again.";
    }
}

// Toggle ticket key box visibility
document.querySelectorAll('input[name="hasTicket"]').forEach(radio => {
    radio.addEventListener("change", function () {
        const ticketBox = document.getElementById("ticketBox");
        if (this.value === "yes") {
            ticketBox.style.display = "block";
        } else {
            ticketBox.style.display = "none";
            document.getElementById("ticketKey").value = ""; // reset
        }
    });
});