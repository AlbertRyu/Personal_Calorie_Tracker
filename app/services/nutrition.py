from collections import OrderedDict

MEAL_TYPES = ("breakfast", "lunch", "dinner", "snack")
RECIPE_CATEGORIES = ("breakfast", "meal", "snack")


def empty_nutrition():
    return OrderedDict(
        [
            ("energy_kcal", 0.0),
            ("energy_kj", 0.0),
            ("fat", 0.0),
            ("saturated_fat", 0.0),
            ("carbs", 0.0),
            ("sugars", 0.0),
            ("protein", 0.0),
            ("salt", 0.0),
            ("fiber", 0.0),
        ]
    )


def add_nutrition(base, extra):
    for key in base:
        base[key] += extra.get(key, 0.0)
    return base


def round_nutrition(values):
    return OrderedDict((key, round(value, 2)) for key, value in values.items())


def calculate_ingredient_nutrition(ingredient, grams):
    factor = grams / 100.0
    return {
        "energy_kcal": ingredient.energy_kcal_per_100g * factor,
        "energy_kj": ingredient.energy_kj_per_100g * factor,
        "fat": ingredient.fat_per_100g * factor,
        "saturated_fat": ingredient.saturated_fat_per_100g * factor,
        "carbs": ingredient.carbs_per_100g * factor,
        "sugars": ingredient.sugars_per_100g * factor,
        "protein": ingredient.protein_per_100g * factor,
        "salt": ingredient.salt_per_100g * factor,
        "fiber": (ingredient.fiber_per_100g or 0.0) * factor,
    }


def calculate_recipe_nutrition(recipe):
    totals = empty_nutrition()
    for item in recipe.items:
        add_nutrition(
            totals, calculate_ingredient_nutrition(item.ingredient, item.grams)
        )
    return round_nutrition(totals)


def multiply_nutrition(values, multiplier):
    return OrderedDict((key, round(value * multiplier, 2)) for key, value in values.items())


def calculate_daily_groups(entries):
    groups = []
    grand_total = empty_nutrition()

    for meal_type in MEAL_TYPES:
        meal_entries = [entry for entry in entries if entry.meal_type == meal_type]
        meal_total = empty_nutrition()
        rendered_entries = []

        for entry in meal_entries:
            recipe_total = calculate_recipe_nutrition(entry.recipe)
            entry_total = multiply_nutrition(recipe_total, entry.servings)
            add_nutrition(meal_total, entry_total)
            rendered_entries.append(
                {
                    "entry": entry,
                    "recipe_total": recipe_total,
                    "entry_total": entry_total,
                }
            )

        rounded_meal_total = round_nutrition(meal_total)
        add_nutrition(grand_total, rounded_meal_total)
        groups.append(
            {
                "meal_type": meal_type,
                "entries": rendered_entries,
                "total": rounded_meal_total,
            }
        )

    return groups, round_nutrition(grand_total)
