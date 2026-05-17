from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Ingredient

bp = Blueprint("ingredients", __name__, url_prefix="/ingredients")


def parse_required_float(name):
    raw = request.form.get(name, "").strip()
    if raw == "":
        raise ValueError(f"{name} is required")
    return float(raw)


def parse_optional_float(name):
    raw = request.form.get(name, "").strip()
    return None if raw == "" else float(raw)


@bp.get("/")
def list_ingredients():
    ingredients = Ingredient.query.order_by(Ingredient.name.asc()).all()
    return render_template("ingredients/list.html", ingredients=ingredients)


@bp.get("/new")
def new_ingredient():
    return render_template("ingredients/new.html")


@bp.post("/")
def create_ingredient():
    try:
        ingredient = Ingredient(
            name=request.form.get("name", "").strip(),
            brand=request.form.get("brand", "").strip() or None,
            notes=request.form.get("notes", "").strip() or None,
            energy_kcal_per_100g=parse_required_float("energy_kcal_per_100g"),
            energy_kj_per_100g=parse_required_float("energy_kj_per_100g"),
            fat_per_100g=parse_required_float("fat_per_100g"),
            saturated_fat_per_100g=parse_required_float("saturated_fat_per_100g"),
            carbs_per_100g=parse_required_float("carbs_per_100g"),
            sugars_per_100g=parse_required_float("sugars_per_100g"),
            protein_per_100g=parse_required_float("protein_per_100g"),
            salt_per_100g=parse_required_float("salt_per_100g"),
            fiber_per_100g=parse_optional_float("fiber_per_100g"),
        )
    except ValueError as exc:
        flash(f"Invalid ingredient data: {exc}", "error")
        return render_template("ingredients/new.html"), 400

    if not ingredient.name:
        flash("Ingredient name is required.", "error")
        return render_template("ingredients/new.html"), 400

    if Ingredient.query.filter_by(name=ingredient.name).first():
        flash("Ingredient name must be unique.", "error")
        return render_template("ingredients/new.html"), 400

    db.session.add(ingredient)
    db.session.commit()
    flash("Ingredient created.", "success")
    return redirect(url_for("ingredients.list_ingredients"))
