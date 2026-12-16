from django.db import models
from django.db.models import F, Q


class Company(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class WorkType(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)

    def __str__(self):
        return self.name


class Vacancy(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=140)
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name="vacancies")
    work_type = models.ForeignKey(WorkType, on_delete=models.PROTECT, related_name="vacancies")
    locality = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField(blank=True)
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class Shift(models.Model):
    vacancy = models.ForeignKey(Vacancy, on_delete=models.CASCADE, related_name="shifts")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    pay = models.PositiveIntegerField()
    places = models.PositiveSmallIntegerField()
    is_cancelled = models.BooleanField(default=False)

    class Meta:
        ordering = ["starts_at", "pk"]
        constraints = [
            models.CheckConstraint(
                condition=Q(ends_at__gt=F("starts_at")),
                name="shift_ends_after_start",
            ),
            models.CheckConstraint(condition=Q(pay__gt=0), name="shift_pay_positive"),
            models.CheckConstraint(condition=Q(places__gt=0), name="shift_places_positive"),
            models.UniqueConstraint(fields=["vacancy", "starts_at"], name="shift_unique_start"),
        ]

    def __str__(self):
        return f"{self.vacancy.title} ({self.starts_at:%d.%m.%Y %H:%M})"
