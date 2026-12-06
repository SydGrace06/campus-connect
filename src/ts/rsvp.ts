
import { StudentRSVPsSchema } from "./schemas/rsvp_schemas";
import type { StudentRSVPs } from "./schemas/rsvp_schemas";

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
                    event.date,
                    event.time,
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

document.addEventListener("DOMContentLoaded", () => {
    loadRSVPTable();
});