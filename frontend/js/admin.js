async function loadSlots() {
    const container = document.getElementById("floorsContainer");
    container.innerHTML = "Loading slots...";

    try {
        const res = await fetch("http://localhost:5000/api/get-all-slots");
        const data = await res.json();

        if (!res.ok) {
            container.innerHTML = `<p style="color:red">${data.message || "Failed to load slots."}</p>`;
            return;
        }

        container.innerHTML = "";

        const grouped = {};
        data.forEach(slot => {
            if (!grouped[slot.floor]) grouped[slot.floor] = [];
            grouped[slot.floor].push(slot);
        });

        Object.keys(grouped).forEach(floor => {
            const floorDiv = document.createElement("div");
            floorDiv.classList.add("floor");

            const heading = document.createElement("h2");
            heading.textContent = `Floor ${floor}`;
            floorDiv.appendChild(heading);

            const grid = document.createElement("div");
            grid.classList.add("slot-grid");

            grouped[floor].forEach(slot => {
                const div = document.createElement("div");
                div.classList.add("slot");
                div.classList.add(slot.is_available ? "free" : "occupied");
                div.textContent = slot.is_available ? slot.slot_id : `${slot.slot_id}\n(${slot.vehicle_number})`;
                grid.appendChild(div);
            });

            floorDiv.appendChild(grid);
            container.appendChild(floorDiv);
        });
    } catch (err) {
        console.error(err);
        container.innerHTML = "<p style='color:red'>Server error. Try again later.</p>";
    }
}

async function generateTicket() {
    try {
        const res = await fetch("http://localhost:5000/api/generate-ticket", {
            method: "POST"
        });
        const data = await res.json();

        if (res.ok) {
            alert(`🎟 New Ticket Generated: ${data.ticket_id}`);
            loadTickets();
        } else {
            alert(data.message || "Failed to generate ticket.");
        }
    } catch (err) {
        console.error(err);
        alert("Server error while generating ticket.");
    }
}

async function loadTickets() {
    const ticketDiv = document.getElementById("ticketList");
    ticketDiv.innerHTML = "Loading tickets...";

    try {
        const res = await fetch("http://localhost:5000/api/get-tickets");
        const data = await res.json();

        if (!res.ok) {
            ticketDiv.innerHTML = `<p style="color:red">${data.message || "Failed to load tickets."}</p>`;
            return;
        }

        ticketDiv.innerHTML = "";
        data.forEach(t => {
            const div = document.createElement("div");
            div.classList.add("ticket");
            if (!t.is_valid) div.classList.add("used");

            div.textContent = t.ticket_id + (t.is_valid ? " ✅" : " ❌");

            if (t.is_valid) {
                const btn = document.createElement("button");
                btn.textContent = "Revoke";
                btn.style.marginLeft = "10px";
                btn.onclick = () => revokeTicket(t.ticket_id);
                div.appendChild(btn);
            }

            ticketDiv.appendChild(div);
        });
    } catch (err) {
        console.error(err);
        ticketDiv.innerHTML = "<p style='color:red'>Server error.</p>";
    }
}

async function revokeTicket(ticketId) {
    if (!confirm(`Are you sure you want to revoke ticket ${ticketId}?`)) return;

    try {
        const res = await fetch("http://localhost:5000/api/revoke-ticket", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ ticket_id: ticketId })
        });

        const data = await res.json();

        if (res.ok) {
            alert(data.message);
            loadTickets();
        } else {
            alert(data.message || "Failed to revoke ticket.");
        }
    } catch (err) {
        console.error(err);
        alert("Server error while revoking ticket.");
    }
}

document.addEventListener("DOMContentLoaded", () => {
    loadSlots();
    loadTickets();
});
