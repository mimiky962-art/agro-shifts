from django.contrib import admin

from .models import Company, Shift, Vacancy, WorkType

admin.site.register([Company, WorkType])


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ["title", "company", "locality", "is_published"]
    list_filter = ["is_published", "work_type"]
    search_fields = ["title", "company__name"]


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ["vacancy", "starts_at", "ends_at", "pay", "places", "is_cancelled"]
    list_filter = ["is_cancelled"]
