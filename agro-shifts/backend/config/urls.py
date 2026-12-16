from django.contrib import admin
from django.db import connection
from django.urls import path
from rest_framework.decorators import api_view
from rest_framework.response import Response

from jobs.views import catalog, shift_detail


@api_view(["GET"])
def health(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return Response({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health),
    path("api/shifts/", catalog),
    path("api/shifts/<int:shift_id>/", shift_detail),
]
