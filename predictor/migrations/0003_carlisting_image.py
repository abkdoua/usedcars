from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('predictor', '0002_carlisting')]

    operations = [
        migrations.AddField(
            model_name='carlisting',
            name='image',
            field=models.ImageField(blank=True, null=True, upload_to='car_photos/'),
        ),
    ]
