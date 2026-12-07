
import { EventRSVPsSchema } from "./schemas/rsvp_schemas.js";
import type { EventRSVPs } from "./schemas/rsvp_schemas.js";

async function loadEventRSVPs(): Promise<void> {

    const rsvpList = document.getElementById("rsvp-list");

    if (!(rsvpList instanceof HTMLDivElement)) {
        console.error("Could not find the RSVP list container.");
        return;
    }

    rsvpList.replaceChildren();

    try {
        const response = await fetch("/api/admin/event-rsvps");

        if (!response.ok) {
            throw new Error("Failed to load event RSVPs.");
        }

        const data: unknown = await response.json();
        const events: EventRSVPs = EventRSVPsSchema.parse(data);

        if (events.length === 0) {
            rsvpList.textContent = "There are currently no events.";
            return;
        }

        for (const event of events) {

            const section = document.createElement("section");
            section.classList.add("card", "mb-4");

            const cardBody = document.createElement("div");
            cardBody.classList.add("card-body");

            const title = document.createElement("h2");
            title.classList.add("card-title");
            title.textContent = event.title;

            const details = document.createElement("p");
            details.textContent =
                `${event.category} | ${event.date} | ${event.time}`;

            cardBody.append(title, details);

            const table = document.createElement("table");
            table.classList.add(
                "table",
                "table-striped",
                "table-hover"
            );

            const thead = table.createTHead();
            const headerRow = thead.insertRow();

            for (const header of ["Username", "Email"]) {
                const th = document.createElement("th");
                th.textContent = header;
                headerRow.appendChild(th);
            }

            const tbody = table.createTBody();

            if (event.rsvps.length === 0) {
                const row = tbody.insertRow();
                const cell = row.insertCell();

                cell.colSpan = 2;
                cell.textContent = "No one has RSVP'd to this event yet.";
            } else {
                for (const account of event.rsvps) {
                    const row = tbody.insertRow();

                    const usernameCell = row.insertCell();
                    usernameCell.textContent = account.username;

                    const emailCell = row.insertCell();
                    emailCell.textContent = account.email;
                }
            }

            cardBody.appendChild(table);
            section.appendChild(cardBody);
            rsvpList.appendChild(section);
        }

    } catch (error) {
        console.error("Error loading event RSVPs:", error);
        rsvpList.textContent = "Unable to load event RSVPs.";
    }
}

document.addEventListener("DOMContentLoaded", () => {
    loadEventRSVPs();
});