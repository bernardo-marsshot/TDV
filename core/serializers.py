
from rest_framework import serializers
from .models import PricingRun

class ReservationCostOutput(serializers.Serializer):
    reservation = serializers.CharField()
    cost = serializers.DecimalField(max_digits=12, decimal_places=2)
    margin = serializers.DecimalField(max_digits=12, decimal_places=2)
    margin_pct = serializers.DecimalField(max_digits=5, decimal_places=2)
    breakdown = serializers.DictField(child=serializers.DecimalField(max_digits=12, decimal_places=2))

class PricingRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = PricingRun
        fields = "__all__"
