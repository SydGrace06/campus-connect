import { StudentRSVPsSchema } from "./schemas/rsvp_schemas.js";
import type { StudentRSVPs } from "./schemas/rsvp_schemas.js";

// Convert 2027-01-14 into January 14, 2027
function formatDate(date: string): string {
    const parsedDate = new Date(`${date}T00:00:00`);

    return parsedDate.toLocaleDateString("en-US", {
        year: "numeric",
        month: "long",
        day: "numeric"
    });
}

// Convert 20:00 into 8:00 PM
function formatTime(time: string): string {
    const [hours, minutes] = time.split(":").map(Number);

    const date = new Date();
    date.setHours(hours, minutes, 0, 0);

    return date.toLocaleTimeString("en-US", {
        hour: "numeric",
        minute: "2-digit",
        hour12: true
    });
}

async function loadRSVPTable(): Promise<void> {

    const rsvpList = document.getElementById("rsvp-list");

    if (!(rsvpList instanceof HTMLDivElement)) {
        console.error("Could not find the RSVP list container.");
        return;
    }

    rsvpList.replaceChildren();

    const table = document.createElement("table");
    table.classList.add(
        "table",
        "table-striped",
        "table-hover",
        "align-middle"
    );

    const thead = table.createTHead();
    const headerRow = thead.insertRow();

    const headers = ["Event", "Category", "Date", "Time", "Location"];

    for (const header of headers) {
        const th = document.createElement("th");
        th.textContent = header;
        headerRow.appendChild(th);
    }

    const tbody = table.createTBody();

    try {
        const response = await fetch("/api/my-rsvps");

        if (!response.ok) {
            throw new Error("Failed to load RSVPs.");
        }

        const data: unknown = await response.json();
        const events: StudentRSVPs = StudentRSVPsSchema.parse(data);

        if (events.length === 0) {
            const row = tbody.insertRow();
            const cell = row.insertCell();

            cell.colSpan = headers.length;
            cell.textContent = "You haven't RSVP'd to any events yet.";
        } else {
            for (const event of events) {
                const row = tbody.insertRow();

                const values = [
                    event.title,
                    event.category,
                    formatDate(event.date),
                    formatTime(event.time),
                    event.location
                ];

                for (const value of values) {
                    const cell = row.insertCell();
                    cell.textContent = value;
                }
            }
        }

        rsvpList.appendChild(table);

    } catch (error) {
        console.error("Error loading RSVPs:", error);
        rsvpList.textContent = "Unable to load your RSVPs.";
    }
}

loadRSVPTable();
