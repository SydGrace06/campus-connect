/// <reference types="leaflet" />
/// <reference path="./filters.ts" />

// Grove City College location directory

// Events will be loaded from the Flask API
let events: CampusEvent[] = [];
let myRsvpEventIds = new Set<number>(); // persist RSVP
let myFavoriteEventIds = new Set<number>(); // persist favorites

const userRole = document.body.dataset.userRole;
const mapElement = document.getElementById("map");

if (mapElement) {
    // Center the map around Grove City College
    const map = L.map(mapElement).setView([41.155353, -80.079024], 17);

    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution:
            '&copy; <a href="https://www.openstreetmap.org/copyright">' +
            'OpenStreetMap</a> contributors'
    }).addTo(map);

    const markerLayer = L.layerGroup().addTo(map);

    // Convert 2026-12-10 into December 10, 2026
    function formatDate(date: string): string {
        const parsedDate = new Date(`${date}T00:00:00`);

        return parsedDate.toLocaleDateString("en-US", {
            year: "numeric",
            month: "long",
            day: "numeric"
        });
    }

    // Convert 19:00 into 7:00 PM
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

    async function loadMyRsvps(): Promise<void> {
        if (userRole !== "STUDENT") {
            return;
        }

        try {
            const response = await fetch("/api/my-rsvps");

            if (!response.ok) {
                throw new Error(`Failed to load RSVPs: ${response.status}`);
            }

            const myRsvps = await response.json();

            myRsvpEventIds = new Set(
                myRsvps.map((rsvp: { id: number }) => rsvp.id)
            );

        } catch (error) {
            console.error("Error loading my RSVPs:", error);
        }
    }

    async function loadMyFavorites(): Promise<void> {
        if (userRole !== "STUDENT") {
            return;
        }

        try {
            const response = await fetch("/api/my-favorites");

            if (!response.ok) {
                throw new Error(
                    `Failed to load favorites: ${response.status}`
                );
            }

            const myFavorites = await response.json();

            myFavoriteEventIds = new Set(
                myFavorites.map((favorite: { id: number }) => favorite.id)
            );

        } catch (error) {
            console.error("Error loading favorites:", error);
        }
    }

    function updateEventTable(filteredEvents: CampusEvent[]): void {
        const tableBody = document.getElementById("event-table-body");

        if (!tableBody) {
            return;
        }

        // Remove the old table rows
        tableBody.innerHTML = "";

        // Display a message if no events match the filters
        if (filteredEvents.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 7;
            cell.className = "text-center";
            cell.textContent = "No events found.";

            row.appendChild(cell);
            tableBody.appendChild(row);
            return;
        }

        // Create a table row for each filtered event
        filteredEvents.forEach((event) => {
            const row = document.createElement("tr");

            const values = [
                event.title,
                event.category,
                formatDate(event.date),
                formatTime(event.time),
                event.location.name,
                event.club ?? "—"
            ];

            values.forEach((value) => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            // Create the Actions column
            const actionsCell = document.createElement("td");

            if(userRole === "STUDENT"){
            // Favorite button
            const favoriteButton = document.createElement("button");
            favoriteButton.type = "button";

            const eventId = event.id;

            function updateFavoriteButton(isFavorited: boolean): void {
                if (isFavorited) {
                    favoriteButton.textContent = " ★ ";
                    favoriteButton.className = "btn btn-primary btn-sm";
                } else {
                    favoriteButton.textContent = " ☆ ";
                    favoriteButton.className = "btn btn-outline-primary btn-sm";
                }
            }

            updateFavoriteButton(
                eventId !== undefined && myFavoriteEventIds.has(eventId)
            );

            favoriteButton.addEventListener("click", async () => {
                if (eventId === undefined) return;

                const isFavorited = myFavoriteEventIds.has(eventId);

                try {
                    const response = await fetch(`/favorites/${eventId}`, {
                        method: isFavorited ? "DELETE" : "POST"
                    });

                    if (!response.ok) {
                        throw new Error(`Favorite request failed: ${response.status}`);
                    }

                    if (isFavorited) {
                        myFavoriteEventIds.delete(eventId);
                        updateFavoriteButton(false);
                    } else {
                        myFavoriteEventIds.add(eventId);
                        updateFavoriteButton(true);
                    }

                } catch (error) {
                    console.error("Error updating favorite:", error);
                }
            });

            // RSVP button
            const rsvpButton = document.createElement("button");
            rsvpButton.type = "button";

            // Update the button's appearance based on RSVP status
            function updateRsvpButton(isRsvped: boolean): void {
                if (isRsvped) {
                    rsvpButton.textContent = "Cancel RSVP";
                    rsvpButton.className = "btn btn-danger btn-sm";
                } else {
                    rsvpButton.textContent = "RSVP";
                    rsvpButton.className = "btn btn-outline-success btn-sm";
                }
            }

            // Set the initial button appearance
            updateRsvpButton( eventId !== undefined && myRsvpEventIds.has(eventId) );

            rsvpButton.addEventListener("click", async () => {
                if (eventId === undefined) { return; }

                const isRsvped = myRsvpEventIds.has(eventId);

                try {
                    const response = await fetch(`/rsvp/${eventId}`, {
                        method: isRsvped ? "DELETE" : "POST"
                    });

                    if (!response.ok) {
                        throw new Error(`RSVP request failed: ${response.status}`);
                    }

                    if (isRsvped) {
                        myRsvpEventIds.delete(eventId);
                        updateRsvpButton(false);
                    } else {
                        myRsvpEventIds.add(eventId);
                        updateRsvpButton(true);
                    }

                } catch (error) {
                    console.error("Error updating RSVP:", error);
                }
            });

            actionsCell.appendChild(favoriteButton);
            actionsCell.appendChild(document.createTextNode(" "));
            actionsCell.appendChild(rsvpButton);  
    } else if (userRole === "ADMIN") {
        // edit button
        const editButton = document.createElement("button");
        editButton.type = "button";
        editButton.textContent = " ✎ ";
        editButton.className = "btn btn-outline-primary btn-sm";

        editButton.addEventListener("click", () => {
            window.location.href = `/events/${event.id}/edit`;});

        // delete button
        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.textContent = "X";
        deleteButton.className = "btn btn-outline-danger btn-sm";

        deleteButton.addEventListener("click", async () => {
            const confirmation = confirm("Are you sure you want to delete this event?");

            if(confirmation){
                const response = await fetch(`/events/${event.id}/delete`, { method: "POST" });

                if (!response.ok) { 
                    throw new Error(`Delete failed: ${response.status}`); 
                }

                window.location.reload();
            }
        });

        actionsCell.appendChild(editButton);
        actionsCell.appendChild(document.createTextNode(" "));
        actionsCell.appendChild(deleteButton);
    }

            row.appendChild(actionsCell);
            tableBody.appendChild(row);
        });
    }

    function updateMapMarkers(): void {
        const searchInput = document.getElementById("search") as HTMLInputElement;
        const categoryInput = document.getElementById("category") as HTMLSelectElement;
        const dateInput = document.getElementById("date-range") as HTMLSelectElement;

        // Filter events using the current search and dropdown values
        const filteredEvents = filterEvents(
            events,
            searchInput.value,
            categoryInput.value,
            dateInput.value as DateRange
        );

        // Sort filtered events by date (earliest first)
        filteredEvents.sort((a, b) =>
            a.date.localeCompare(b.date) ||
            a.time.localeCompare(b.time)
        );

        updateEventTable(filteredEvents);

        // Remove the old markers
        markerLayer.clearLayers();

        // Add markers for the filtered events
        filteredEvents.forEach((event) => {
            L.marker([
                event.location.latitude,
                event.location.longitude
            ])
                .addTo(markerLayer)
                .bindPopup(
                    `<strong>${event.title}</strong><br>` +
                    `Category: ${event.category}<br>` +
                    `Date: ${event.date}<br>` +
                    `Time: ${event.time}<br>` +
                    `Location: ${event.location.name}`
                );
        });
    }

    async function loadEvents(): Promise<void> {
        try {
            const response = await fetch("/api/events");

            if (!response.ok) {
                throw new Error("Failed to load events");
            }

            events = await response.json();

            await loadMyRsvps();
            await loadMyFavorites();

            updateMapMarkers();

        } catch (error) {
            console.error("Error loading events:", error);
        }
    }

    // Update markers when the user changes a filter
    document.getElementById("search")?.addEventListener("input", updateMapMarkers);
    document.getElementById("category")?.addEventListener("change", updateMapMarkers);
    document.getElementById("date-range")?.addEventListener("change", updateMapMarkers);

    document.getElementById("clear-filters")?.addEventListener("click", () => {
        const searchInput =
            document.getElementById("search") as HTMLInputElement;

        const categoryInput =
            document.getElementById("category") as HTMLSelectElement;

        const dateInput =
            document.getElementById("date-range") as HTMLSelectElement;

        searchInput.value = "";
        categoryInput.value = "";
        dateInput.value = "all";

        updateMapMarkers();
    });

    // Load events from Flask
    loadEvents();
}
