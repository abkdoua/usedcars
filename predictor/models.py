from django.conf import settings
from django.db import models
from django.urls import reverse


class CarListing(models.Model):
    FUEL_CHOICES = [(x, x) for x in ['Gasoline', 'Diesel', 'Hybrid', 'Electric', 'E85 Flex Fuel', 'Plug-In Hybrid', 'Other']]
    TRANSMISSION_CHOICES = [(x, x) for x in ['Automatic', 'Manual', 'CVT', 'Dual-Clutch', 'Other']]
    CONDITION_CHOICES = [('excellent', 'Excellent'), ('good', 'Good'), ('fair', 'Fair'), ('poor', 'Poor')]

    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='car_listings')
    brand = models.CharField(max_length=100)
    car_model = models.CharField(max_length=120)
    model_year = models.PositiveSmallIntegerField()
    mileage = models.PositiveIntegerField(help_text='Mileage in kilometres')
    fuel_type = models.CharField(max_length=50)
    transmission = models.CharField(max_length=50, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    location = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    # Uploaded listing photo (stored under MEDIA_ROOT/car_photos/)
    image = models.ImageField(upload_to='car_photos/', blank=True, null=True)
    # Optional external image URL retained for backward compatibility.
    image_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.model_year} {self.brand} {self.car_model}'

    def get_absolute_url(self):
        return reverse('predictor:listing_detail', kwargs={'pk': self.pk})


class Prediction(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='car_predictions')
    brand = models.CharField(max_length=100)
    car_model = models.CharField(max_length=100)
    model_year = models.PositiveSmallIntegerField()
    mileage = models.PositiveIntegerField()
    fuel_type = models.CharField(max_length=100)
    horsepower = models.FloatField(null=True, blank=True)
    engine_size = models.FloatField(null=True, blank=True)
    cylinders = models.PositiveSmallIntegerField(null=True, blank=True)
    transmission_type = models.CharField(max_length=100)
    ext_col = models.CharField(max_length=100)
    int_col = models.CharField(max_length=100)
    accident = models.BooleanField(default=False)
    clean_title = models.CharField(max_length=100)
    predicted_price = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.brand} {self.car_model}: {self.predicted_price}'


class CarListingImage(models.Model):
    """An additional photo belonging to a marketplace listing."""
    listing = models.ForeignKey(CarListing, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='car_photos/gallery/')
    is_cover = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_cover', 'uploaded_at']

    def __str__(self):
        return f'Photo for {self.listing}'

    def save(self, *args, **kwargs):
        # Keep a single designated cover photo per listing.
        super().save(*args, **kwargs)
        if self.is_cover:
            CarListingImage.objects.filter(listing=self.listing).exclude(pk=self.pk).update(is_cover=False)


class Conversation(models.Model):
    """A private conversation between a car's buyer and seller."""
    listing = models.ForeignKey(CarListing, on_delete=models.CASCADE, related_name='conversations')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='buyer_conversations')
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='seller_conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [
            models.UniqueConstraint(fields=['listing', 'buyer', 'seller'], name='unique_listing_buyer_seller_conversation')
        ]

    def __str__(self):
        return f'{self.listing} — {self.buyer} / {self.seller}'


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_marketplace_messages')
    body = models.TextField(max_length=4000)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'Message from {self.sender} in conversation {self.conversation_id}'
