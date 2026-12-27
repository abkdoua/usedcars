from django.contrib import admin
from .models import CarListing, Prediction, Conversation, Message

@admin.register(CarListing)
class CarListingAdmin(admin.ModelAdmin):
    list_display = ('brand', 'car_model', 'model_year', 'price', 'seller', 'is_active', 'created_at')
    list_filter = ('is_active', 'fuel_type', 'condition')
    search_fields = ('brand', 'car_model', 'location', 'seller__username')

@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ('brand', 'car_model', 'user', 'predicted_price', 'created_at')
    search_fields = ('brand', 'car_model', 'user__username')


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'listing', 'buyer', 'seller', 'updated_at')
    search_fields = ('listing__brand', 'listing__car_model', 'buyer__username', 'seller__username')

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'sender', 'created_at', 'read_at')
    search_fields = ('body', 'sender__username')
