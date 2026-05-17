from datetime import datetime, timezone

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=utcnow, onupdate=utcnow, nullable=False
    )


class Ingredient(TimestampMixin, db.Model):
    __tablename__ = "ingredients"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    brand = db.Column(db.String(120), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    energy_kcal_per_100g = db.Column(db.Float, nullable=False)
    energy_kj_per_100g = db.Column(db.Float, nullable=False)
    fat_per_100g = db.Column(db.Float, nullable=False)
    saturated_fat_per_100g = db.Column(db.Float, nullable=False)
    carbs_per_100g = db.Column(db.Float, nullable=False)
    sugars_per_100g = db.Column(db.Float, nullable=False)
    protein_per_100g = db.Column(db.Float, nullable=False)
    salt_per_100g = db.Column(db.Float, nullable=False)
    fiber_per_100g = db.Column(db.Float, nullable=True)

    recipe_items = db.relationship("RecipeItem", back_populates="ingredient")


class Recipe(TimestampMixin, db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    category = db.Column(db.String(40), nullable=False, default="meal")
    notes = db.Column(db.Text, nullable=True)

    items = db.relationship(
        "RecipeItem", back_populates="recipe", cascade="all, delete-orphan"
    )
    daily_entries = db.relationship("DailyEntry", back_populates="recipe")


class RecipeItem(db.Model):
    __tablename__ = "recipe_items"

    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    ingredient_id = db.Column(
        db.Integer, db.ForeignKey("ingredients.id"), nullable=False
    )
    grams = db.Column(db.Float, nullable=False)

    recipe = db.relationship("Recipe", back_populates="items")
    ingredient = db.relationship("Ingredient", back_populates="recipe_items")


class DailyEntry(db.Model):
    __tablename__ = "daily_entries"

    id = db.Column(db.Integer, primary_key=True)
    entry_date = db.Column(db.Date, nullable=False, index=True)
    meal_type = db.Column(db.String(20), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    servings = db.Column(db.Float, nullable=False, default=1.0)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    recipe = db.relationship("Recipe", back_populates="daily_entries")
