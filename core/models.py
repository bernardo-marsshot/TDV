
from django.db import models

class Client(models.Model):
    name = models.CharField(max_length=128)
    def __str__(self): return self.name

class Vehicle(models.Model):
    plate = models.CharField(max_length=32, unique=True)
    def __str__(self): return self.plate

class Trip(models.Model):
    number = models.CharField(max_length=64, unique=True)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name='trips')
    start_at = models.DateTimeField()
    end_at = models.DateTimeField(null=True, blank=True)
    km_loaded_real = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    km_empty_real = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    costs_real = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    revenue_real = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    def __str__(self): return self.number

class Reservation(models.Model):
    FTL, LTL = "FTL", "LTL"
    TYPE_CHOICES = [(FTL, "FTL"), (LTL, "LTL")]
    code = models.CharField(max_length=64, unique=True)
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name='reservations')
    type = models.CharField(max_length=3, choices=TYPE_CHOICES)
    m3 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    billed_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    entered_warehouse = models.BooleanField(default=False)
    delivered_at = models.DateTimeField(null=True, blank=True)
    def __str__(self): return self.code

class TripReservation(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='trip_reservations')
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='trip_reservations')
    m3_reservation = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    class Meta:
        unique_together = ("trip", "reservation")

class ReservationExpense(models.Model):
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='expenses')
    kind = models.CharField(max_length=64)  # ex: handling, despacho, armazenagem, paralizacao
    value = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()

class Tariff(models.Model):
    METRIC_CHOICES = [
        ("fuel_per_km", "Combustível por Km"),
        ("tolls_per_km", "Portagens por Km"),
        ("tractor_fin_per_day", "Encargos Financeiros Trator/dia"),
        ("tractor_maint_per_km", "Manutenção Trator/Km"),
        ("driver_per_day", "Motorista/dia"),
        ("trailer_fin_per_km", "Encargos Financeiros Reboque/Km"),
        ("trailer_maint_per_km", "Manutenção Reboque/Km"),
        ("tractor_ins_per_day", "Seguro Trator/dia"),
        ("trailer_ins_per_day", "Seguro Reboque/dia"),
        ("structure_per_day", "Custos Estrutura/dia"),
    ]
    metric = models.CharField(max_length=64, choices=METRIC_CHOICES)
    unit = models.CharField(max_length=16)  # km / day
    value = models.DecimalField(max_digits=10, decimal_places=4)
    valid_from = models.DateField()
    valid_to = models.DateField(null=True, blank=True)
    class Meta:
        indexes = [models.Index(fields=["metric", "valid_from", "valid_to"])]

class GpsLog(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='gps_logs')
    timestamp = models.DateTimeField()
    lat = models.FloatField()
    lon = models.FloatField()
    trip = models.ForeignKey(Trip, on_delete=models.SET_NULL, null=True, blank=True, related_name='gps_logs')

class PricingRun(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='pricing_runs')
    inputs = models.JSONField()
    output_cost = models.DecimalField(max_digits=12, decimal_places=2)
    output_margin = models.DecimalField(max_digits=12, decimal_places=2)
    output_margin_pct = models.DecimalField(max_digits=5, decimal_places=2)
    rules_version = models.CharField(max_length=32, default="v1")
