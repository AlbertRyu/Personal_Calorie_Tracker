from app.extensions import db
from app.models import DailyEntry, Ingredient, Recipe
from app.services.nutrition import calculate_recipe_nutrition


def create_ingredient(client, name="Oats", **overrides):
    payload = {
        "name": name,
        "brand": "Test",
        "energy_kcal_per_100g": 370,
        "energy_kj_per_100g": 1550,
        "fat_per_100g": 7,
        "saturated_fat_per_100g": 1.2,
        "carbs_per_100g": 59,
        "sugars_per_100g": 1,
        "protein_per_100g": 13,
        "salt_per_100g": 0.01,
        "fiber_per_100g": 10,
    }
    payload.update(overrides)
    return client.post("/ingredients/", data=payload, follow_redirects=True)


def test_create_ingredient_success(client, app):
    response = create_ingredient(client)

    assert response.status_code == 200
    with app.app_context():
        ingredient = Ingredient.query.filter_by(name="Oats").one()
        assert ingredient.protein_per_100g == 13


def test_duplicate_ingredient_rejected(client):
    create_ingredient(client)
    response = create_ingredient(client)

    assert b"Ingredient name must be unique" in response.data


def test_recipe_nutrition_and_daily_totals(client, app):
    create_ingredient(client, name="Oats", energy_kcal_per_100g=370, protein_per_100g=13)
    create_ingredient(client, name="Milk", energy_kcal_per_100g=50, protein_per_100g=3.5)

    recipe_response = client.post(
        "/recipes/",
        data={
            "name": "Breakfast Bowl",
            "category": "breakfast",
            "ingredient_id": ["1", "2"],
            "grams": ["80", "200"],
        },
        follow_redirects=True,
    )
    assert recipe_response.status_code == 200

    log_response = client.post(
        "/log/daily-entries",
        data={
            "entry_date": "2026-05-17",
            "meal_type": "breakfast",
            "recipe_id": "1",
            "servings": "2",
            "notes": "usual breakfast",
        },
        follow_redirects=True,
    )
    assert log_response.status_code == 200
    assert b"792.0" in log_response.data

    with app.app_context():
        recipe = Recipe.query.filter_by(name="Breakfast Bowl").one()
        nutrition = calculate_recipe_nutrition(recipe)
        assert nutrition["energy_kcal"] == 396.0
        assert nutrition["protein"] == 17.4

        entry = DailyEntry.query.one()
        assert entry.servings == 2.0


def test_delete_daily_entry_updates_page(client, app):
    create_ingredient(client)
    client.post(
        "/recipes/",
        data={
            "name": "Plain Oats",
            "category": "breakfast",
            "ingredient_id": ["1"],
            "grams": ["50"],
        },
        follow_redirects=True,
    )
    client.post(
        "/log/daily-entries",
        data={
            "entry_date": "2026-05-17",
            "meal_type": "breakfast",
            "recipe_id": "1",
            "servings": "1",
        },
        follow_redirects=True,
    )

    with app.app_context():
        entry = DailyEntry.query.one()
        response = client.post(
            f"/log/daily-entries/{entry.id}/delete", follow_redirects=True
        )

    assert response.status_code == 200
    assert b"185.0" not in response.data
    with app.app_context():
        assert db.session.query(DailyEntry).count() == 0


def test_invalid_recipe_grams_shows_validation_error(client):
    create_ingredient(client)

    response = client.post(
        "/recipes/",
        data={
            "name": "Broken Recipe",
            "category": "meal",
            "ingredient_id": ["1"],
            "grams": ["abc"],
        },
        follow_redirects=True,
    )

    assert b"Ingredient rows must use valid numbers" in response.data
