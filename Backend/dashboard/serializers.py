from rest_framework import serializers


class LivestockDashboardSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    active = serializers.IntegerField()
    sold = serializers.IntegerField()
    deceased = serializers.IntegerField()
    missing = serializers.IntegerField()
    culled = serializers.IntegerField()
    male = serializers.IntegerField()
    female = serializers.IntegerField()
    unknown_sex = serializers.IntegerField()


class BreedingDashboardSerializer(serializers.Serializer):
    births_this_month = serializers.IntegerField()
    litters_this_month = serializers.IntegerField()
    upcoming_births = serializers.IntegerField()


class CageDashboardSerializer(serializers.Serializer):
    total_compartments = serializers.IntegerField()
    total_capacity = serializers.IntegerField()
    occupied_compartments = serializers.IntegerField()
    occupied_places = serializers.IntegerField()
    available_places = serializers.IntegerField()
    occupancy_rate = serializers.FloatField()


class FeedStockSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    current_stock = serializers.DecimalField(
        max_digits=12,
        decimal_places=3
    )
    minimum_stock = serializers.DecimalField(
        max_digits=12,
        decimal_places=3
    )
    average_cost = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    is_low_stock = serializers.BooleanField()


class FeedingDashboardSerializer(serializers.Serializer):
    total_stock_kg = serializers.DecimalField(
        max_digits=14,
        decimal_places=3
    )
    low_stock_count = serializers.IntegerField()
    feed_types = FeedStockSerializer(many=True)


class HealthDashboardSerializer(serializers.Serializer):
    upcoming_records = serializers.IntegerField()
    overdue_records = serializers.IntegerField()
    records_this_month = serializers.IntegerField()


class FinanceDashboardSerializer(serializers.Serializer):
    total_income = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )
    total_expenses = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )
    balance = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )
    monthly_income = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )
    monthly_expenses = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )
    monthly_balance = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )


class DashboardOverviewSerializer(serializers.Serializer):
    generated_at = serializers.DateTimeField()

    livestock = LivestockDashboardSerializer()
    breeding = BreedingDashboardSerializer()
    cages = CageDashboardSerializer()
    feeding = FeedingDashboardSerializer()
    health = HealthDashboardSerializer()
    finance = FinanceDashboardSerializer()
