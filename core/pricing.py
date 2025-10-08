
from decimal import Decimal, getcontext
from datetime import date
from .models import Tariff, TripReservation, ReservationExpense

def tariff_value(metric: str, on_date: date) -> Decimal:
    qs = Tariff.objects.filter(metric=metric, valid_from__lte=on_date).order_by("-valid_from")
    if qs.exists():
        t = qs.first()
        if t.valid_to and t.valid_to < on_date:
            pass
        return Decimal(t.value)
    return Decimal("0")

def calc_days(start, end):
    if not (start and end):
        return Decimal("0")
    seconds = (end - start).total_seconds()
    days = Decimal(seconds) / Decimal(86400)  # 24h
    return days.quantize(Decimal("0.01"))

def calculate_reservation_cost(reservation):
    getcontext().prec = 10
    tr_links = TripReservation.objects.filter(reservation=reservation).select_related("trip")
    if not tr_links.exists():
        cost = Decimal("0.00")
        margin = Decimal(reservation.billed_value) - cost
        margin_pct = (margin / Decimal(reservation.billed_value) * Decimal(100)).quantize(Decimal("0.01")) if reservation.billed_value else Decimal("0")
        return {"cost": cost, "margin": margin, "margin_pct": margin_pct, "breakdown": {}}

    trips = [tr.trip for tr in tr_links]
    breakdown = {"km_costs": Decimal("0"), "day_costs": Decimal("0"), "specific_expenses": Decimal("0"), "allocated_trip_costs": Decimal("0")}
    specific_expenses = sum((e.value for e in ReservationExpense.objects.filter(reservation=reservation)), Decimal("0"))
    breakdown["specific_expenses"] = Decimal(specific_expenses)

    for trip in trips:
        on_date = trip.start_at.date()
        fuel = tariff_value("fuel_per_km", on_date)
        tolls = tariff_value("tolls_per_km", on_date)
        tr_maint = tariff_value("tractor_maint_per_km", on_date)
        trl_maint = tariff_value("trailer_maint_per_km", on_date)
        tr_fin_day = tariff_value("tractor_fin_per_day", on_date)
        driver_day = tariff_value("driver_per_day", on_date)
        tr_ins_day = tariff_value("tractor_ins_per_day", on_date)
        trl_fin_km = tariff_value("trailer_fin_per_km", on_date)
        trl_ins_day = tariff_value("trailer_ins_per_day", on_date)
        structure_day = tariff_value("structure_per_day", on_date)

        km_total = Decimal(trip.km_loaded_real) + Decimal(trip.km_empty_real)
        km_cost = km_total * (fuel + tolls + tr_maint + trl_maint + trl_fin_km)
        days = calc_days(trip.start_at, trip.end_at)
        day_cost = days * (driver_day + tr_fin_day + tr_ins_day + trl_ins_day + structure_day)

        breakdown["km_costs"] += km_cost
        breakdown["day_costs"] += day_cost
        trip_cost_estimated = km_cost + day_cost

        if reservation.type == reservation.FTL:
            breakdown["allocated_trip_costs"] += trip_cost_estimated
        else:
            m3_total = sum((link.m3_reservation or 0 for link in TripReservation.objects.filter(trip=trip)))
            m3_res = sum((link.m3_reservation or 0 for link in tr_links if link.trip_id == trip.id))
            if m3_total:
                proportion = Decimal(m3_res) / Decimal(m3_total)
                breakdown["allocated_trip_costs"] += trip_cost_estimated * proportion

    cost = breakdown["allocated_trip_costs"] + breakdown["specific_expenses"]
    margin = Decimal(reservation.billed_value) - cost
    margin_pct = (margin / Decimal(reservation.billed_value) * Decimal(100)).quantize(Decimal("0.01")) if reservation.billed_value else Decimal("0.00")

    for k in breakdown:
        breakdown[k] = breakdown[k].quantize(Decimal("0.01"))
    return {"cost": cost.quantize(Decimal("0.01")), "margin": margin.quantize(Decimal("0.01")), "margin_pct": margin_pct, "breakdown": breakdown}
