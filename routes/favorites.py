# Contains API routes for viewing and removing favorite events
from flask import jsonify
from sqlalchemy.exc import IntegrityError

from models import db, Favorite, UserRole
from flask_login import current_user
from .permissions import role_required


def register_favorite_routes(app):

    @app.get("/api/my-favorites")
    @role_required(UserRole.STUDENT)
    def get_my_favorites():
        favorite_event_ids = db.session.scalars(
            db.select(Favorite.event_id).where(
                Favorite.account_username == current_user.username
            )
        ).all()

        return jsonify(favorite_event_ids)
 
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