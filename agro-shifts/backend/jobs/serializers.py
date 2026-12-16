from rest_framework import serializers

from .models import Shift


class ShiftSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source="vacancy.title")
    company = serializers.CharField(source="vacancy.company.name")
    work_type = serializers.CharField(source="vacancy.work_type.name")
    locality = serializers.CharField(source="vacancy.locality")
    address = serializers.CharField(source="vacancy.address")
    description = serializers.CharField(source="vacancy.description")
    requirements = serializers.CharField(source="vacancy.requirements")

    class Meta:
        model = Shift
        fields = [
            "id", "title", "company", "work_type", "locality", "address",
            "starts_at", "ends_at", "pay", "places", "description", "requirements",
        ]
