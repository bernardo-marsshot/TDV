
from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from core.models import Client, Vehicle, Trip, Reservation, TripReservation, ReservationExpense, Tariff
from datetime import timedelta

class Command(BaseCommand):
    help = "Carrega dados de exemplo (clientes, reservas, viagens, tarifas)."

    def handle(self, *args, **options):
        c, _ = Client.objects.get_or_create(name="Cliente Demo")
        v, _ = Vehicle.objects.get_or_create(plate="AA-00-BB")

        # Tarifas demo (vigentes)
        Tariff.objects.get_or_create(metric="fuel_per_km", defaults=dict(unit="km", value=Decimal("0.33"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="tolls_per_km", defaults=dict(unit="km", value=Decimal("0.07"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="tractor_maint_per_km", defaults=dict(unit="km", value=Decimal("0.03"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="trailer_maint_per_km", defaults=dict(unit="km", value=Decimal("0.01"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="trailer_fin_per_km", defaults=dict(unit="km", value=Decimal("0.08"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="driver_per_day", defaults=dict(unit="day", value=Decimal("179"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="tractor_fin_per_day", defaults=dict(unit="day", value=Decimal("55"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="tractor_ins_per_day", defaults=dict(unit="day", value=Decimal("18"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="trailer_ins_per_day", defaults=dict(unit="day", value=Decimal("2"), valid_from=timezone.now().date()))
        Tariff.objects.get_or_create(metric="structure_per_day", defaults=dict(unit="day", value=Decimal("60"), valid_from=timezone.now().date()))

        # Viagem e reservas
        start = timezone.now() - timedelta(days=2)
        end = timezone.now() - timedelta(days=1, hours=6)
        trip = Trip.objects.create(number="TRIP-001", vehicle=v, start_at=start, end_at=end,
                                   km_loaded_real=Decimal("850"), km_empty_real=Decimal("120"))

        # FTL
        r1 = Reservation.objects.create(code="RES-FTL-001", client=c, type=Reservation.FTL,
                                        billed_value=Decimal("2800.00"))
        TripReservation.objects.create(trip=trip, reservation=r1, m3_reservation=Decimal("80"))
        ReservationExpense.objects.create(reservation=r1, kind="despacho", value=Decimal("50.00"), date=timezone.now().date())

        # LTL (duas reservas na mesma viagem)
        r2 = Reservation.objects.create(code="RES-LTL-001", client=c, type=Reservation.LTL,
                                        m3=Decimal("10"), billed_value=Decimal("600.00"))
        r3 = Reservation.objects.create(code="RES-LTL-002", client=c, type=Reservation.LTL,
                                        m3=Decimal("20"), billed_value=Decimal("900.00"))
        TripReservation.objects.create(trip=trip, reservation=r2, m3_reservation=Decimal("10"))
        TripReservation.objects.create(trip=trip, reservation=r3, m3_reservation=Decimal("20"))
        ReservationExpense.objects.create(reservation=r3, kind="armazenagem", value=Decimal("30.00"), date=timezone.now().date())

        self.stdout.write(self.style.SUCCESS("Dados de exemplo carregados."))
