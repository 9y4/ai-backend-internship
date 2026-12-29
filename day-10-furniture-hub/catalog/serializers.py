from decimal import Decimal

from rest_framework import serializers

from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "price", "stock", "category"]


class ProductFilterSerializer(serializers.Serializer):
    search = serializers.CharField(max_length=100, required=False)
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


class RecommendationSerializer(serializers.Serializer):
    budget = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.01")
    )
    category = serializers.CharField(max_length=100, required=False)
