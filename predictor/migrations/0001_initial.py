from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth', '0012_alter_user_first_name_max_length'), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name='Prediction', fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('brand', models.CharField(max_length=100)), ('car_model', models.CharField(max_length=100)),
        ('model_year', models.PositiveSmallIntegerField()), ('mileage', models.PositiveIntegerField()),
        ('fuel_type', models.CharField(max_length=100)), ('horsepower', models.FloatField(blank=True, null=True)),
        ('engine_size', models.FloatField(blank=True, null=True)), ('cylinders', models.PositiveSmallIntegerField(blank=True, null=True)),
        ('transmission_type', models.CharField(max_length=100)), ('ext_col', models.CharField(max_length=100)),
        ('int_col', models.CharField(max_length=100)), ('accident', models.BooleanField(default=False)),
        ('clean_title', models.CharField(max_length=100)), ('predicted_price', models.DecimalField(decimal_places=2, max_digits=12)),
        ('created_at', models.DateTimeField(auto_now_add=True)),
        ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='car_predictions', to=settings.AUTH_USER_MODEL)),
    ], options={'ordering': ['-created_at']})]
