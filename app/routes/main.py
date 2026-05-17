from datetime import date, datetime

from flask import Blueprint, redirect, render_template, request, url_for

from ..models import DailyEntry
from ..services.nutrition import calculate_daily_groups

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    selected_date = request.args.get("date")
    if not selected_date:
        return redirect(url_for("daily_entries.list_entries", date=date.today().isoformat()))

    try:
        parsed_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
    except ValueError:
        parsed_date = date.today()
        selected_date = parsed_date.isoformat()

    entries = (
        DailyEntry.query.filter_by(entry_date=parsed_date)
        .order_by(DailyEntry.meal_type, DailyEntry.created_at)
        .all()
    )
    meal_groups, grand_total = calculate_daily_groups(entries)
    return render_template(
        "home.html",
        selected_date=selected_date,
        meal_groups=meal_groups,
        grand_total=grand_total,
    )
