
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import render, get_object_or_404
from .models import Reservation, Client, PricingRun
from .pricing import calculate_reservation_cost

# ---- API ----
@api_view(["GET"])
def reservation_cost(request, code: str):
    try:
        res = Reservation.objects.get(code=code)
    except Reservation.DoesNotExist:
        return Response({"detail": "Reserva não encontrada."}, status=404)
    result = calculate_reservation_cost(res)
    data = {
        "reservation": res.code,
        "cost": result["cost"],
        "margin": result["margin"],
        "margin_pct": result["margin_pct"],
        "breakdown": result["breakdown"],
    }
    return Response(data)

@api_view(["GET"])
def client_margin(request, client_id: int):
    runs = (PricingRun.objects
            .filter(reservation__client_id=client_id)
            .order_by("reservation_id", "-created_at"))
    latest = {}
    for r in runs:
        latest.setdefault(r.reservation_id, r)
    total_cost = sum((r.output_cost for r in latest.values()), 0)
    total_rev = sum((r.reservation.billed_value for r in latest.values()), 0)
    total_margin = total_rev - total_cost
    margin_pct = round((total_margin / total_rev * 100), 2) if total_rev else 0
    return Response({
        "client_id": client_id,
        "reservations_count": len(latest),
        "total_revenue": total_rev,
        "total_cost": total_cost,
        "total_margin": total_margin,
        "margin_pct": margin_pct,
    })

# ---- Templates ----
def reservations_list_view(request):
    reservations = Reservation.objects.select_related("client").all()
    return render(request, "reservations_list.html", {"reservations": reservations})

def reservation_detail_view(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    result = calculate_reservation_cost(reservation)
    return render(request, "reservation_detail.html", {"reservation": reservation, "result": result})

def client_margin_view(request, pk):
    client = get_object_or_404(Client, pk=pk)
    reservations = client.reservations.all()
    total_revenue = sum(r.billed_value for r in reservations)
    total_cost = sum(calculate_reservation_cost(r)["cost"] for r in reservations)
    total_margin = total_revenue - total_cost
    margin_pct = (total_margin / total_revenue * 100) if total_revenue else 0
    summary = {
        "reservations_count": reservations.count(),
        "total_revenue": total_revenue,
        "total_cost": total_cost,
        "total_margin": total_margin,
        "margin_pct": round(margin_pct, 2),
    }
    return render(request, "client_margin.html", {"client": client, "summary": summary})
