document.addEventListener("DOMContentLoaded", async function () {
    const data = localStorage.getItem("parkingInfo");
    const infoDiv = document.getElementById("parkingInfo");
    const messageBox = document.getElementById("messageBox");

    function showMessage(msg, type = "success") {
        messageBox.innerText = msg;
        messageBox.className = type === "success" ? "success" : "error";
        messageBox.style.display = "block";
    }

    if (!data) {
        infoDiv.innerHTML = "<p>No parking info. Go back and enter details.</p>";
        return;
    }

    const { vehicle_number, slot_id, floor, color, car_type, entry_time } = JSON.parse(data);
    console.log("Parsed localStorage data:", { vehicle_number, slot_id, floor, color, entry_time });

    document.getElementById("vehicleNumber").innerText = vehicle_number;
    document.getElementById("slotId").innerText = slot_id;
    document.getElementById("floor").innerText = floor;
    document.getElementById("slotType").innerText =
        color === "blue" ? "Movie Parking" : "General Parking";
    document.getElementById("entryTime").innerText = entry_time || "N/A";
    document.getElementById("cartype").innerText = car_type || "N/A";

    // Verify slot exists
    try {
        const res = await fetch("http://localhost:5000/api/slots");
        if (res.status === 409) {
            // Conflict: parking already exists
            const errData = await res.json();
            // Backend should send something like:
            // { message: "Vehicle KA01AB1234 already has active slot B2-3 at Aug 08, 2025 03:15 PM" }
            showMessage(errData.message, "error");
            return;
        }

        if (!res.ok) {
            throw new Error("Server returned " + res.status);
        }

        const slots = await res.json();
        const match = slots.find(slot => slot.slot_id === slot_id);
        if (!match) {
            showMessage(`⚠️ Slot ${slot_id} not found in system.`, "error");
        }
    } catch (err) {
        console.error("Error fetching slots:", err);
        showMessage("⚠️ Error fetching slot data from server.", "error");
    }
});

function goHome() {
    window.location.href = "index.html";
}

function goToMap() {
    const data = localStorage.getItem("parkingInfo");
    if (!data) {
        alert("⚠️ You must have a parking slot assigned to view the map.");
        return;
    }
    window.location.href = "parking_map.html"; // redirect to map page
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
        document.getElementById("themeIcon").src = "../icons/moon.svg";
    }
});
