from decimal import Decimal

from rest_framework import serializers

from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "price", "stock", "category"]


class ProductFilterSerializer(serializers.Serializer):
    category = serializers.CharField(max_length=100, required=False)
    min_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.00"), required=False
    )
    max_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.00"), required=False
    )
    available = serializers.BooleanField(required=False)

    def validate(self, data):
        low = data.get("min_price")
        high = data.get("max_price")
        if low is not None and high is not None and low > high:
            raise serializers.ValidationError("Minimum price cannot exceed maximum price.")
        return data
