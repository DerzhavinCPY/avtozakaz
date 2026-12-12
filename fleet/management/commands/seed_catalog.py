import json
import os
from pathlib import Path

from django.contrib.staticfiles import finders
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from fleet.models import Car


class Command(BaseCommand):
    help = "Добавить начальные автомобили без замены существующих записей."

    @transaction.atomic
    def handle(self, *args, **options):
        source = Path(__file__).resolve().parents[2] / "data" / "initial_cars.json"
        records = json.loads(source.read_text(encoding="utf-8"))
        created, kept = 0, 0
        for record in records:
            if Car.objects.filter(slug=record["slug"]).exists():
                kept += 1
                continue
            if not finders.find(os.path.normpath(record["photo_path"])):
                raise CommandError(f"Фотография не найдена: {record['photo_path']}")
            car = Car(**record)
            car.full_clean()
            car.save()
            created += 1
        self.stdout.write(self.style.SUCCESS(
            f"Добавлено автомобилей: {created}. Существующих сохранено: {kept}."
        ))
