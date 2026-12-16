import re

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Shift
from .serializers import ShiftSerializer


def available_shifts():
    return Shift.objects.filter(
        vacancy__is_published=True,
        is_cancelled=False,
        starts_at__gt=timezone.now(),
    ).select_related("vacancy__company", "vacancy__work_type")


@api_view(["GET"])
def catalog(request):
    shifts = available_shifts()
    query = request.query_params.get("q", "").strip()
    locality = request.query_params.get("locality", "")
    work_type = request.query_params.get("type", "")
    date_value = request.query_params.get("date", "")

    filters = {
        "localities": list(shifts.order_by("vacancy__locality")
                           .values_list("vacancy__locality", flat=True).distinct()),
        "types": list(shifts.order_by("vacancy__work_type__name")
                      .values_list("vacancy__work_type__name", flat=True).distinct()),
    }
    if query:
        shifts = shifts.filter(
            Q(vacancy__title__iregex=re.escape(query)) | Q(vacancy__company__name__iregex=re.escape(query))
        )
    if locality:
        shifts = shifts.filter(vacancy__locality=locality)
    if work_type:
        shifts = shifts.filter(vacancy__work_type__name=work_type)
    if date_value:
        try:
            day = parse_date(date_value)
        except ValueError:
            day = None
        if day is None:
            raise ValidationError({"date": "Укажите дату в формате ГГГГ-ММ-ДД."})
        shifts = shifts.filter(starts_at__date=day)

    return Response({"shifts": ShiftSerializer(shifts, many=True).data, **filters})


@api_view(["GET"])
def shift_detail(request, shift_id):
    shift = get_object_or_404(available_shifts(), pk=shift_id)
    return Response(ShiftSerializer(shift).data)
