from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Car',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=160, verbose_name='автомобиль')),
                ('slug', models.SlugField(unique=True, verbose_name='адрес карточки')),
                ('vehicle_class', models.CharField(choices=[('economy', 'Эконом'), ('comfort', 'Комфорт'), ('business', 'Бизнес')], max_length=8, verbose_name='класс')),
                ('body_type', models.CharField(choices=[('sedan', 'Седан'), ('hatchback', 'Хэтчбек'), ('crossover', 'Кроссовер'), ('minivan', 'Минивэн')], max_length=9, verbose_name='кузов')),
                ('photo_path', models.CharField(blank=True, max_length=255, verbose_name='фотография')),
                ('photo_author', models.CharField(blank=True, max_length=255, verbose_name='автор фотографии')),
                ('photo_source_url', models.URLField(blank=True, verbose_name='источник фотографии')),
                ('photo_license', models.CharField(blank=True, max_length=100, verbose_name='лицензия фотографии')),
                ('photo_license_url', models.URLField(blank=True, verbose_name='ссылка на лицензию')),
                ('supports_pickup', models.BooleanField(default=True, verbose_name='самовывоз')),
                ('supports_delivery', models.BooleanField(default=True, verbose_name='доставка')),
            ],
            options={
                'verbose_name': 'автомобиль',
                'verbose_name_plural': 'автомобили',
                'ordering': ['name'],
                'constraints': [models.CheckConstraint(condition=models.Q(('vehicle_class__in', ['economy', 'comfort', 'business'])), name='fleet_valid_vehicle_class'), models.CheckConstraint(condition=models.Q(('body_type__in', ['sedan', 'hatchback', 'crossover', 'minivan'])), name='fleet_valid_body_type')],
            },
        ),
    ]
