import django.db.models.deletion
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('fleet', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Booking',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('rental_start', models.DateTimeField(verbose_name='начало аренды')),
                ('delivery_method', models.CharField(choices=[('pickup', 'Самовывоз из пункта выдачи'), ('delivery', 'Доставка по адресу')], max_length=8, verbose_name='способ получения')),
                ('delivery_address', models.TextField(blank=True, verbose_name='адрес доставки')),
                ('delivery_fee', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=10, verbose_name='стоимость доставки')),
                ('payment_method', models.CharField(choices=[('cash', 'Наличными при получении'), ('card', 'Картой при получении')], max_length=4, verbose_name='способ оплаты')),
                ('status', models.CharField(choices=[('new', 'Новая'), ('confirmed', 'Подтверждена'), ('rejected', 'Отклонена')], default='new', max_length=9, verbose_name='статус')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='создана')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='изменена')),
                ('car', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='bookings', to='fleet.car', verbose_name='автомобиль')),
                ('customer', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='bookings', to=settings.AUTH_USER_MODEL, verbose_name='клиент')),
            ],
            options={
                'verbose_name': 'заявка',
                'verbose_name_plural': 'заявки',
                'ordering': ['-created_at', '-pk'],
                'constraints': [models.CheckConstraint(condition=models.Q(('delivery_method__in', ['pickup', 'delivery'])), name='orders_valid_delivery_method'), models.CheckConstraint(condition=models.Q(('payment_method__in', ['cash', 'card'])), name='orders_valid_payment_method'), models.CheckConstraint(condition=models.Q(('status__in', ['new', 'confirmed', 'rejected'])), name='orders_valid_status'), models.CheckConstraint(condition=models.Q(('delivery_fee__gte', 0)), name='orders_nonnegative_delivery_fee')],
            },
        ),
    ]
