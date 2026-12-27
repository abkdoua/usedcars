from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('predictor', '0001_initial'), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name='CarListing', fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('brand', models.CharField(max_length=100)), ('car_model', models.CharField(max_length=120)),
        ('model_year', models.PositiveSmallIntegerField()), ('mileage', models.PositiveIntegerField(help_text='Mileage in kilometres')),
        ('fuel_type', models.CharField(max_length=50)), ('transmission', models.CharField(blank=True, max_length=50)),
        ('price', models.DecimalField(decimal_places=2, max_digits=12)), ('location', models.CharField(blank=True, max_length=120)),
        ('description', models.TextField(blank=True)), ('condition', models.CharField(choices=[('excellent', 'Excellent'), ('good', 'Good'), ('fair', 'Fair'), ('poor', 'Poor')], default='good', max_length=20)),
        ('image_url', models.URLField(blank=True)), ('is_active', models.BooleanField(default=True)),
        ('created_at', models.DateTimeField(auto_now_add=True)), ('updated_at', models.DateTimeField(auto_now=True)),
        ('seller', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='car_listings', to=settings.AUTH_USER_MODEL)),
    ], options={'ordering': ['-created_at']})]
