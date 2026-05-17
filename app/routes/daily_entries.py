from datetime import date, datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import DailyEntry, Recipe
from ..services.nutrition import MEAL_TYPES, calculate_daily_groups

bp = Blueprint("daily_entries", __name__, url_prefix="/log")


def parse_entry_date(raw_value):
    return datetime.strptime(raw_value, "%Y-%m-%d").date()


@bp.get("/")
def list_entries():
    raw_date = request.args.get("date", date.today().isoformat())
    try:
        selected_date = parse_entry_date(raw_date)
    except ValueError:
        selected_date = date.today()

    recipes = Recipe.query.order_by(Recipe.name.asc()).all()
    entries = (
        DailyEntry.query.filter_by(entry_date=selected_date)
        .order_by(DailyEntry.meal_type, DailyEntry.created_at)
        .all()
    )
    meal_groups, grand_total = calculate_daily_groups(entries)
    return render_template(
        "daily_entries/list.html",
        selected_date=selected_date.isoformat(),
        meal_types=MEAL_TYPES,
        recipes=recipes,
        meal_groups=meal_groups,
        grand_total=grand_total,
    )


@bp.post("/daily-entries")
def create_entry():
    raw_date = request.form.get("entry_date", "").strip()
    meal_type = request.form.get("meal_type", "").strip()
    recipe_id = request.form.get("recipe_id", "").strip()
    servings_raw = request.form.get("servings", "1").strip()
    notes = request.form.get("notes", "").strip() or None

    try:
        entry_date = parse_entry_date(raw_date)
        servings = float(servings_raw)
    except ValueError:
        flash("Invalid date or servings.", "error")
        return redirect(url_for("daily_entries.list_entries", date=raw_date or date.today().isoformat()))

    if meal_type not in MEAL_TYPES:
        flash("Invalid meal type.", "error")
        return redirect(url_for("daily_entries.list_entries", date=entry_date.isoformat()))

    if servings <= 0:
        flash("Servings must be greater than 0.", "error")
        return redirect(url_for("daily_entries.list_entries", date=entry_date.isoformat()))

    try:
        recipe_pk = int(recipe_id) if recipe_id else None
    except ValueError:
        recipe_pk = None

    recipe = db.session.get(Recipe, recipe_pk) if recipe_pk else None
    if recipe is None:
        flash("Recipe is required.", "error")
        return redirect(url_for("daily_entries.list_entries", date=entry_date.isoformat()))

    entry = DailyEntry(
        entry_date=entry_date,
        meal_type=meal_type,
        recipe=recipe,
        servings=servings,
        notes=notes,
    )
    db.session.add(entry)
    db.session.commit()
    flash("Daily entry created.", "success")
    return redirect(url_for("daily_entries.list_entries", date=entry_date.isoformat()))


@bp.post("/daily-entries/<int:entry_id>/delete")
def delete_entry(entry_id):
    entry = db.get_or_404(DailyEntry, entry_id)
    entry_date = entry.entry_date.isoformat()
    db.session.delete(entry)
    db.session.commit()
    flash("Daily entry deleted.", "success")
    return redirect(url_for("daily_entries.list_entries", date=entry_date))
