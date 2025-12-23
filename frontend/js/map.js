let currentFloor = "B1";

async function loadSlots(floor) {
    const grid = document.getElementById("grid");
    grid.innerHTML = ""; // clear old slots

    const data = localStorage.getItem("parkingInfo");
    const userInfo = data ? JSON.parse(data) : null;

    try {
        const res = await fetch("http://localhost:5000/api/slots");
        const slots = await res.json();

        const floorSlots = slots.filter(s => s.floor === floor);

        // Sort into two columns: 1–8 in first, 9–16 in second
        const col1 = floorSlots.filter(s => parseInt(s.slot_id.split("-")[1]) <= 8);
        const col2 = floorSlots.filter(s => parseInt(s.slot_id.split("-")[1]) > 8);

        for (let i = 0; i < 8; i++) {
            // Left column slot
            if (col1[i]) {
                grid.appendChild(createSlotDiv(col1[i], userInfo));
            }

            // Right column slot
            if (col2[i]) {
                grid.appendChild(createSlotDiv(col2[i], userInfo));
            }
        }
    } catch (err) {
        console.error("Error loading slots:", err);
        grid.innerHTML = "<p>Failed to load slot data.</p>";
    }
}

function createSlotDiv(slot, userInfo) {
    const div = document.createElement("div");
    div.classList.add("slot");

    if (slot.is_available) {
        div.classList.add("available");
    } else {
        div.classList.add("occupied");
    }

    if (userInfo && userInfo.slot_id === slot.slot_id) {
        div.classList.add(userInfo.color === "blue" ? "user-blue" : "user-red");
    }

    div.innerText = slot.slot_id;
    return div;
}

function switchFloor(floor) {
    currentFloor = floor;
    document.querySelectorAll(".tab").forEach(btn => btn.classList.remove("active"));
    document.querySelector(`.tab:nth-child(${floor === "B1" ? 1 : floor === "B2" ? 2 : 3})`).classList.add("active");
    loadSlots(floor);
}

function goHome() {
    window.location.href = "dashboard.html";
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

document.addEventListener("DOMContentLoaded", () => {
    loadSlots(currentFloor);
});
