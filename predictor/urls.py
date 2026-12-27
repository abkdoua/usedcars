from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

app_name = 'predictor'
urlpatterns = [
    path('', views.marketplace_view, name='marketplace'),
    path('cars/<int:pk>/', views.listing_detail_view, name='listing_detail'),
    path('cars/new/', views.listing_create_view, name='listing_create'),
    path('cars/<int:pk>/edit/', views.listing_edit_view, name='listing_edit'),
    path('cars/<int:pk>/delete/', views.listing_delete_view, name='listing_delete'),
    path('cars/<int:pk>/contact/', views.contact_seller_view, name='contact_seller'),
    path('messages/', views.inbox_view, name='inbox'),
    path('messages/<int:pk>/', views.conversation_detail_view, name='conversation_detail'),
    path('my-listings/', views.my_listings_view, name='my_listings'),
    path('predictor/', views.dashboard_view, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]
