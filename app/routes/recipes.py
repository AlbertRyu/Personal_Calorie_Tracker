from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Ingredient, Recipe, RecipeItem
from ..services.nutrition import RECIPE_CATEGORIES, calculate_recipe_nutrition

bp = Blueprint("recipes", __name__, url_prefix="/recipes")


@bp.get("/")
def list_recipes():
    recipes = Recipe.query.order_by(Recipe.name.asc()).all()
    recipe_cards = [
        {"recipe": recipe, "nutrition": calculate_recipe_nutrition(recipe)}
        for recipe in recipes
    ]
    return render_template("recipes/list.html", recipe_cards=recipe_cards)


@bp.get("/new")
def new_recipe():
    ingredients = Ingredient.query.order_by(Ingredient.name.asc()).all()
    return render_template(
        "recipes/new.html",
        ingredients=ingredients,
        categories=RECIPE_CATEGORIES,
        slot_count=6,
    )


@bp.post("/")
def create_recipe():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "meal").strip()
    notes = request.form.get("notes", "").strip() or None

    if not name:
        flash("Recipe name is required.", "error")
        return redirect(url_for("recipes.new_recipe"))

    if Recipe.query.filter_by(name=name).first():
        flash("Recipe name must be unique.", "error")
        return redirect(url_for("recipes.new_recipe"))

    if category not in RECIPE_CATEGORIES:
        flash("Invalid recipe category.", "error")
        return redirect(url_for("recipes.new_recipe"))

    ingredient_ids = request.form.getlist("ingredient_id")
    grams_list = request.form.getlist("grams")

    recipe = Recipe(name=name, category=category, notes=notes)
    db.session.add(recipe)

    for ingredient_id, grams_raw in zip(ingredient_ids, grams_list):
        ingredient_id = ingredient_id.strip()
        grams_raw = grams_raw.strip()
        if not ingredient_id and not grams_raw:
            continue
        if not ingredient_id or not grams_raw:
            flash("Each recipe row needs both ingredient and grams.", "error")
            return redirect(url_for("recipes.new_recipe"))

        try:
            grams = float(grams_raw)
            ingredient_pk = int(ingredient_id)
        except ValueError:
            flash("Ingredient rows must use valid numbers.", "error")
            return redirect(url_for("recipes.new_recipe"))

        if grams <= 0:
            flash("Ingredient grams must be greater than 0.", "error")
            return redirect(url_for("recipes.new_recipe"))

        ingredient = db.session.get(Ingredient, ingredient_pk)
        if ingredient is None:
            flash("Selected ingredient was not found.", "error")
            return redirect(url_for("recipes.new_recipe"))

        recipe.items.append(RecipeItem(ingredient=ingredient, grams=grams))

    if not recipe.items:
        flash("Recipe must include at least one ingredient.", "error")
        return redirect(url_for("recipes.new_recipe"))

    db.session.commit()
    flash("Recipe created.", "success")
    return redirect(url_for("recipes.list_recipes"))
