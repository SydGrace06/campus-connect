# contains routes for viewing and searching events
from flask import jsonify
from models import db, Event, CampusLocation, Club, Registration, UserRole
from flask_login import current_user, login_required
from .permissions import role_required

def register_event_routes(app):

    @app.get("/api/events")
    def get_api_events():
        results = db.session.execute(
            db.select(Event, CampusLocation, Club)
            .join(CampusLocation, Event.locationId == CampusLocation.id)
            .outerjoin(Club, Event.club_id == Club.id)
        ).all()

        events = []

        for event, location, club in results:
            events.append({
                "id": event.id,
                "title": event.title,
                "category": event.category.value,
                "date": event.date.isoformat(),
                "time": event.time.strftime("%H:%M"),
                "location": {
                    "name": location.name,
                    "latitude": location.latitude,
                    "longitude": location.longitude
                },
                "club": club.club_name if club else None
            })

        return jsonify(events)

    @app.get("/api/events/<int:event_id>")
    def get_api_event(event_id: int):
        event = db.get_or_404(Event, event_id)
        location = db.get_or_404(CampusLocation, event.locationId)
        club = db.session.get(Club, event.club_id) if event.club_id else None

        return jsonify({
            "id": event.id,
            "title": event.title,
            "category": event.category.value,
            "date": event.date.isoformat(),
            "time": event.time.strftime("%H:%M"),
            "location": {
                "name": location.name,
                "latitude": location.latitude,
                "longitude": location.longitude
            },
            "club": club.club_name if club else None
        })

    @app.get("/api/admin/event-rsvps")
    @role_required(UserRole.ADMIN)
    def get_all_event_rsvps():
        events = db.session.execute(db.select(Event)).scalars().all()

        results = []

        for event in events:
            rsvps = []

            for registration in event.registrations:
                account = registration.registered_accounts

                rsvps.append({
                    "username": account.username,
                    "email": account.email
                })

            results.append({
                "id": event.id,
                "title": event.title,
                "category": event.category.value,
                "date": event.date.isoformat(),
                "time": event.time.strftime("%H:%M"),
                "rsvps": rsvps
            })

        return jsonify(results)

    @app.get("/api/my-rsvps")
    @login_required
    def get_my_rsvps():
        results = db.session.execute(
            db.select(Registration).join(Event, Registration.event_id == Event.id)
            .where(Registration.account_username == current_user.username)
            .order_by(Event.date, Event.time)
        ).scalars().all()

        events = []

        for registration in results:
            event = registration.event
            location = event.location

            events.append({
                "id": event.id,
                "title": event.title,
                "category": event.category.value,
                "date": event.date.isoformat(),
                "time": event.time.strftime("%H:%M"),
                "location": location.name
            })

        return jsonify(events)