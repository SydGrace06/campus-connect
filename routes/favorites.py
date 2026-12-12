# Contains API routes for viewing and removing favorite events
from flask import jsonify
from sqlalchemy.exc import IntegrityError

from models import db, Favorite, UserRole, Event
from flask_login import current_user
from .permissions import role_required


def register_favorite_routes(app):

    @app.get("/api/my-favorites")
    @role_required(UserRole.STUDENT)
    def get_my_favorites():
        results = db.session.execute(
            db.select(Favorite)
            .join(Event, Favorite.event_id == Event.id)
            .where(Favorite.account_username == current_user.username)
        ).scalars().all()

        events = []

        for favorite in results:
            event = favorite.event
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
 
    @app.route("/favorites/<int:event_id>", methods=["DELETE"])
    @role_required(UserRole.STUDENT)
    def remove_favorite(event_id: int):
        existing_favorite = db.session.scalar(
            db.select(Favorite).where(
                Favorite.account_username == current_user.username,
                Favorite.event_id == event_id
            )
        )

        if existing_favorite is None:
            return jsonify({"error": "Favorite not found"}), 404

        try:
            db.session.delete(existing_favorite)
            db.session.commit()
            return jsonify({"message": "Favorite removed successfully"}), 200

        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "Could not remove favorite"}), 500