
from celery import shared_task
from .models import Reservation, PricingRun
from .pricing import calculate_reservation_cost

@shared_task
def recalc_reservation_cost(reservation_id: int):
    res = Reservation.objects.get(id=reservation_id)
    out = calculate_reservation_cost(res)
    run = PricingRun.objects.create(
        reservation=res,
        inputs={"reservation": res.code},
        output_cost=out["cost"],
        output_margin=out["margin"],
        output_margin_pct=out["margin_pct"],
        rules_version="v1",
    )
    return run.id
