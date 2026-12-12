from __future__ import annotations

from datetime import date, time
from flask import Flask
from flask import redirect, url_for, render_template, flash, jsonify
from routes.events import register_event_routes

from sqlalchemy import Enum as SQLEnum, Select
from sqlalchemy.exc import IntegrityError

from collections.abc import Sequence
from pathlib import Path
from enum import Enum

from routes.permissions import role_required
from flask_login import login_required, current_user
from extensions import login_manager, db
from forms import AddEventForm
from models import UserRole

from models import Club, Event, CampusLocation, EventCategory, Favorite, Registration
from seed_locations import CAMPUS_LOCATIONS
from seed_clubs import CAMPUS_CLUBS
from seed_events import CAMPUS_EVENTS

# identify the full path to the database file
scriptdir: Path = Path(__file__).resolve().parent
dbfile: Path = scriptdir / 'orgs.db'

# configure this web application
app = Flask(__name__)
app.config['SECRET_KEY'] = "aardvarkelephantcapybaraantelope"
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{dbfile}"

db.init_app(app)

with app.app_context():
        
        #db.drop_all()
        db.create_all()
        
        club_instances: list[Club] = []
        location_instances: list[CampusLocation] = []
        event_instances: list[Event] = []

        if Club.query.count() == 0:
            
            for club in CAMPUS_CLUBS:
                new_club: Club = Club(
                    club_name=club["club_name"],
                    abrev=club.get("abrev"),
                    org_type=club["org_type"],
                    advisor_name=club["advisor_name"],
                    president_name=club["president_name"],
                    description=club.get("description")
                )
                club_instances.append(new_club)

        if CampusLocation.query.count() == 0:
            
            for location in CAMPUS_LOCATIONS:
                new_location: CampusLocation = CampusLocation(
                    name=location["name"],
                    latitude=location["latitude"],
                    longitude=location["longitude"]
                )
                location_instances.append(new_location)

        if Event.query.count() == 0:
            for event in CAMPUS_EVENTS:
                new_event: Event = Event(
                    title=event["title"],
                    category=event["category"],
                    date=event["date"],
                    time=event["time"],
                    locationId=event["locationId"],
                    club_id=event["club_id"]
                )
                event_instances.append(new_event)

        db.session.add_all(club_instances)
        db.session.add_all(location_instances)
        db.session.add_all(event_instances)
    
        db.session.commit()

login_manager.init_app(app)
login_manager.login_view = 'auth.get_login'
login_manager.session_protection = 'strong'

# Register authentication routes
from routes.auth import auth
app.register_blueprint(auth)

# Register event routes
from routes.events import register_event_routes
register_event_routes(app)

# Register favorite routes
from routes.favorites import register_favorite_routes
register_favorite_routes(app)

@app.route("/")
@login_required
def home():
    query: Select[tuple[Event]] = db.select(Event)
    events: Sequence[Event] = db.session.scalars(query).all()
    return render_template("index.html", events=events)

@app.get('/events/new')
@role_required(UserRole.ADMIN)
def get_add_event_form():
    form: AddEventForm = AddEventForm()
    form.location.choices = get_location_options()
    return render_template('add_event_form.html', form=form)

@app.post('/events/')
@role_required(UserRole.ADMIN)
def post_new_event():
    form: AddEventForm = AddEventForm()
    form.location.choices = get_location_options()
    if form.validate():
        title: str = form.title.data
        category: EventCategory = form.category.data
        date: date = form.date.data
        time: time = form.time.data
        location_id = int(form.location.data)
        location = db.session.get(CampusLocation, location_id)

        new_event: Event = Event(title=title, category=category, date=date, time=time, location=location)

        try:
            db.session.add(new_event)             
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Could not add event.", category="error")
            return render_template('add_event_form.html', form=form), 422

        flash("Event Created", category="success")
        return redirect(url_for("home"))

    for field_name, error_messages in form.errors.items():
        for error_msg in error_messages:
            flash(f"{field_name}: {error_msg}", category="error")
            return render_template('add_event_form.html', form=form), 422


@app.post('/events/<int:id>/delete')
@role_required(UserRole.ADMIN)
def delete_event(id: int):
    query: Select[tuple[Event]] = db.select(Event).where(Event.id == id)
    event: Event | None = db.session.scalar(query)
    if event is not None:    
        try:
            fav_query = db.select(Favorite).where(Favorite.event_id == id)
            favorites = db.session.scalars(fav_query).all()

            for fav in favorites:
                db.session.delete(fav)

            rsvp_query = db.select(Registration).where(Registration.event_id == id)
            rsvps = db.session.scalars(rsvp_query).all()

            for rsvp in rsvps:
                db.session.delete(rsvp)


            db.session.delete(event)
            db.session.commit()
            flash("Event Deleted", category="success")
        except IntegrityError:
            db.session.rollback()
            flash("Could not delete event.", category="error")
    else:
        flash("Event not found.", category="error")
    return redirect(url_for("home"))



@app.get('/events/<int:id>/edit')
@role_required(UserRole.ADMIN)
def get_edit_event_form(id: int):
    query: Select[tuple[Event]] = db.select(Event).where(Event.id == id)
    event: Event | None = db.session.scalar(query)

    if event is None:
        flash("Event not found.", category="error")
        return redirect(url_for("home"))

    form: AddEventForm = AddEventForm(obj=event)
    form.location.choices = get_location_options()

    return render_template("edit_event_form.html", form=form, event=event)




@app.post('/events/<int:id>/edit')
@role_required(UserRole.ADMIN)
def post_edit_event(id: int):

    query: Select[tuple[Event]] = db.select(Event).where(Event.id == id)
    event: Event | None = db.session.scalar(query)

    if event is None:
        flash("Event not found.", category="error")
        return redirect(url_for("home"))

    form: AddEventForm = AddEventForm()
    form.location.choices = get_location_options()

    if form.validate():
        event.title = form.title.data
        event.category = form.category.data
        event.date = form.date.data
        event.time = form.time.data
        location_id = int(form.location.data)
        event.location = db.session.get(CampusLocation, location_id)

        db.session.commit()

        flash("Event Updated", category="success")
        return redirect(url_for("home"))

    for field_name, error_messages in form.errors.items():
        for error_msg in error_messages:
            flash(f"{field_name}: {error_msg}", category="error")
            return render_template('edit_event_form.html', form=form), 422        


@app.get('/favorites')
@role_required(UserRole.STUDENT)
def favorites_page():
    query: Select[tuple[Event]] = db.select(Event).join(Favorite).where(Favorite.account_username == current_user.username)
    favorites = db.session.scalars(query).all()
    return render_template('favorites.html', favorites=favorites)

@app.post("/favorites/<int:event_id>")
@role_required(UserRole.STUDENT)
def add_favorite(event_id: int):
    query: Select[tuple[Event]] = db.select(Event).where(Event.id == event_id)
    event: Event | None = db.session.scalar(query)
    
    if event is None:
        flash("Event not found.", category="error")
        return redirect(url_for("home"))

    existing_favorite: Favorite | None = db.session.scalar(
        db.select(Favorite).where(Favorite.account_username == current_user.username,
                                  Favorite.event_id == event_id)
    )

    if existing_favorite is not None:
        flash("Event already favorited")
        return redirect(url_for("favorites_page"))
    
    favorite = Favorite(account_username=current_user.username, event_id=event_id)

    try:
        db.session.add(favorite)
        db.session.commit()
        flash("Event favorited!", category="success")
        return redirect(url_for("favorites_page"))
    except IntegrityError:
        db.session.rollback()
        flash("Could not favorite event.", category="error")
        return redirect(url_for("home"))


    
@app.get('/rsvp')
@role_required(UserRole.STUDENT)
def my_rsvps_page():
    query: Select[tuple[Event]] = (
        db.select(Event)
        .join(Registration)
        .where(Registration.account_username == current_user.username)
        .order_by(Event.date, Event.time)
    )

    rsvps = db.session.scalars(query).all()

    return render_template("rsvp.html", rsvps=rsvps)

@app.get('/rsvp/all')
@role_required(UserRole.ADMIN)
def all_rsvps_page():
    query = (
        db.select(Event, Registration)
        .join(Registration, Registration.event_id == Event.id)
        .order_by(Event.date, Event.time)
    )

    rsvps = db.session.execute(query).all()

    return render_template("rsvp_admin.html", rsvps=rsvps)

@app.post("/rsvp/<int:event_id>")
@role_required(UserRole.STUDENT)
def add_rsvp(event_id: int):
    query: Select[tuple[Event]] = db.select(Event).where(Event.id == event_id)
    event: Event | None = db.session.scalar(query)
    
    if event is None:
        flash("Event not found.", category="error")
        return redirect(url_for("home"))

    existing_rsvp: Registration | None = db.session.scalar(
        db.select(Registration).where(Registration.account_username == current_user.username,
                                  Registration.event_id == event_id)
    )

    if existing_rsvp is not None:
        flash("Already RSVPed for Event")
        return redirect(url_for("my_rsvps_page"))
    
    rsvp = Registration(account_username=current_user.username, event_id=event_id)

    try:
        db.session.add(rsvp)
        db.session.commit()
        flash("RSVPed to Event!", category="success")
        return redirect(url_for("my_rsvps_page"))
    except IntegrityError:
        db.session.rollback()
        flash("Could not RSVP to event.", category="error")
        return redirect(url_for("home"))

@app.route("/rsvp/<int:event_id>", methods=["DELETE"])
@role_required(UserRole.STUDENT)
def cancel_rsvp(event_id: int):
    existing_rsvp = db.session.scalar(
        db.select(Registration).where(
            Registration.account_username == current_user.username,
            Registration.event_id == event_id
        )
    )

    if existing_rsvp is None:
        return jsonify({"error": "RSVP not found"}), 404

    try:
        db.session.delete(existing_rsvp)
        db.session.commit()
        return jsonify({"message": "RSVP cancelled successfully"}), 200

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Could not cancel RSVP"}), 500
    
# ==============================================================================
# Helper Functions
# ==============================================================================

def get_location_options() -> list[tuple[int, str]]:
    query: Select[tuple[CampusLocation]] = db.select(CampusLocation).order_by(CampusLocation.name)
    locations: list[tuple[int, str]] = [(location.id, location.name) for location in db.session.scalars(query).all()]
    return locations    


#@app.route('/api/events')

#@app.get('/events/')
#def get_events():
#     query: Select[tuple[Event]] = db.select(Event)
#     events: Sequence[Event] = db.session.scalars(query).all()
#     return render_template('events.html', events=events)


if __name__ == "__main__":
    app.run(debug=True)
