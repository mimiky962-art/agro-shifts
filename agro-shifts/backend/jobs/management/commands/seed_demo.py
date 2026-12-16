from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from jobs.models import Company, Shift, Vacancy, WorkType


DEMO_VACANCIES = [
    ("sorting", "Сортировка овощей", "ruchyi", "Хозяйство «Ручьи»",
     "packing", "Сортировка и упаковка", "Истра", "ул. Полевая, 7",
     "Рассортировать овощи по размеру и качеству, собрать ящики и подготовить их к отгрузке.",
     "Подойдёт начинающим. Нужна закрытая рабочая обувь.", 8, 6, 2400, 3),
    ("greenhouse", "Помощник в теплице", "zelenaya-dolina", "Теплицы «Зелёная долина»",
     "greenhouse", "Работа в теплице", "Дмитров", "ул. Тепличная, 4",
     "Полить рассаду, проверить лотки и помочь перенести растения в соседнюю секцию.",
     "Внимательность при работе с рассадой.", 9, 7, 3000, 5),
    ("loading", "Погрузка и маркировка ящиков", "zarya", "Агрофирма «Заря»",
     "warehouse", "Склад и погрузка", "Коломна", "ул. Складская, 12",
     "Сверить маркировку, перенести ящики в зону отгрузки и собрать поддоны.",
     "Работа связана с переносом ящиков.", 8, 8, 3400, 2),
    ("packaging", "Упаковка продукции", "ruchyi", "Хозяйство «Ручьи»",
     "packing", "Сортировка и упаковка", "Истра", "ул. Полевая, 7",
     "Взвесить продукцию, разложить её по упаковкам и наклеить этикетки.",
     "Инструктаж на месте.", 11, 6, 2700, 4),
    ("plants", "Уход за рассадой", "zelenaya-dolina", "Теплицы «Зелёная долина»",
     "greenhouse", "Работа в теплице", "Дмитров", "ул. Тепличная, 4",
     "Расставить кассеты с рассадой, полить растения и убрать рабочее место.",
     "Опыт в теплице приветствуется.", 8, 7, 3100, 6),
    ("inventory", "Приёмка на складе", "zarya", "Агрофирма «Заря»",
     "warehouse", "Склад и погрузка", "Коломна", "ул. Складская, 12",
     "Пересчитать поступившие ящики и разместить их по местам хранения.",
     "Умение внимательно сверять количество.", 10, 7, 3200, 2),
]


class Command(BaseCommand):
    help = "Создаёт набор вымышленных вакансий и ближайших смен для каталога."

    @transaction.atomic
    def handle(self, *args, **options):
        for day_offset, entry in enumerate(DEMO_VACANCIES, 1):
            (code, title, company_slug, company_name, type_slug, type_name, locality,
             address, description, requirements, hour, hours, pay, places) = entry
            company, _ = Company.objects.update_or_create(
                slug=f"demo-{company_slug}", defaults={"name": company_name}
            )
            work_type, _ = WorkType.objects.get_or_create(
                slug=type_slug, defaults={"name": type_name}
            )
            vacancy, _ = Vacancy.objects.update_or_create(
                slug=f"demo-{code}",
                defaults=dict(
                    title=title, company=company, work_type=work_type, locality=locality,
                    address=address, description=description, requirements=requirements,
                    is_published=True,
                ),
            )
            day = timezone.localdate() + timedelta(days=day_offset)
            start = timezone.make_aware(datetime.combine(day, time(hour)))
            shift = vacancy.shifts.order_by("pk").first() or Shift(vacancy=vacancy)
            shift.starts_at = start
            shift.ends_at = start + timedelta(hours=hours)
            shift.pay = pay
            shift.places = places
            shift.is_cancelled = False
            shift.save()
        self.stdout.write(self.style.SUCCESS("Загружено 6 демонстрационных смен."))
