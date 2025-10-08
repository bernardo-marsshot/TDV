
from django.contrib import admin
from . import models

@admin.register(models.Client)
class ClientAdmin(admin.ModelAdmin):
    search_fields = ("name",)

@admin.register(models.Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    search_fields = ("plate",)

@admin.register(models.Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ("number", "vehicle", "start_at", "end_at", "km_loaded_real", "km_empty_real")
    search_fields = ("number",)
    list_filter = ("vehicle",)

@admin.register(models.Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("code", "client", "type", "m3", "billed_value", "entered_warehouse", "delivered_at")
    search_fields = ("code",)
    list_filter = ("type", "client")

admin.site.register(models.TripReservation)
admin.site.register(models.ReservationExpense)
admin.site.register(models.Tariff)
admin.site.register(models.GpsLog)
admin.site.register(models.PricingRun)
