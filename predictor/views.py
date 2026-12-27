import json
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CAR_OPTIONS, RegisterForm, CarPredictionForm
from .market_forms import CarListingForm, CarPhotosForm
from .ml_model import predict_car_price
from .models import CarListing, CarListingImage, Prediction, Conversation, Message


def marketplace_view(request):
    cars = CarListing.objects.filter(is_active=True).select_related('seller')
    query = request.GET.get('q', '').strip()
    brand = request.GET.get('brand', '').strip()
    fuel = request.GET.get('fuel', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    if query:
        cars = cars.filter(Q(brand__icontains=query) | Q(car_model__icontains=query) | Q(location__icontains=query))
    if brand:
        cars = cars.filter(brand__iexact=brand)
    if fuel:
        cars = cars.filter(fuel_type__iexact=fuel)
    if max_price:
        try:
            cars = cars.filter(price__lte=Decimal(max_price))
        except Exception:
            messages.warning(request, 'Please enter a valid maximum price.')
    page = Paginator(cars, 9).get_page(request.GET.get('page'))
    return render(request, 'predictor/marketplace.html', {'page_obj': page, 'query': query, 'brand_filter': brand, 'fuel_filter': fuel, 'brands': CAR_OPTIONS['brands']})


def listing_detail_view(request, pk):
    listing = get_object_or_404(CarListing.objects.select_related('seller'), pk=pk, is_active=True)
    return render(request, 'predictor/listing_detail.html', {'listing': listing, 'photos': listing.photos.all()})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('predictor:marketplace')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('predictor:marketplace')
    return render(request, 'predictor/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'predictor/login.html'
    redirect_authenticated_user = True
    next_page = 'predictor:marketplace'


@login_required
def listing_create_view(request):
    form = CarListingForm(request.POST or None, request.FILES or None)
    photos_form = CarPhotosForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid() and photos_form.is_valid():
        listing = form.save(commit=False)
        listing.seller = request.user
        listing.save()
        uploaded_photos = photos_form.cleaned_data['photos']
        for photo in uploaded_photos:
            CarListingImage.objects.create(
            listing=listing,
            image=photo,
            is_cover=False
        )
        messages.success(request, 'Your car listing is now published.')
        return redirect(listing.get_absolute_url())
    return render(request, 'predictor/listing_form.html', {
        'form': form, 'photos_form': photos_form, 'page_title': 'Sell your car',
    })


@login_required
def listing_edit_view(request, pk):
    listing = get_object_or_404(CarListing, pk=pk, seller=request.user)
    form = CarListingForm(request.POST or None, request.FILES or None, instance=listing)
    photos_form = CarPhotosForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid() and photos_form.is_valid():
        form.save()
        # Remove photos explicitly selected by the seller.
        for photo_id in request.POST.getlist('delete_photos'):
            listing.photos.filter(pk=photo_id).delete()
        # The selected existing photo becomes the cover, if provided.
        cover_id = request.POST.get('cover_photo')
        if cover_id and listing.photos.filter(pk=cover_id).exists():
            listing.photos.update(is_cover=False)
            listing.photos.filter(pk=cover_id).update(is_cover=True)
        for photo in photos_form.cleaned_data['photos']:
            CarListingImage.objects.create(listing=listing, image=photo)
      
        messages.success(request, 'Your listing has been updated.')
        return redirect(listing.get_absolute_url())
    return render(request, 'predictor/listing_form.html', {
        'form': form, 'photos_form': photos_form, 'photos': listing.photos.all(),
        'page_title': 'Edit listing',
    })


@login_required
def listing_delete_view(request, pk):
    listing = get_object_or_404(CarListing, pk=pk, seller=request.user)
    if request.method == 'POST':
        listing.delete()
        messages.success(request, 'Your listing has been deleted.')
        return redirect('predictor:marketplace')
    return render(request, 'predictor/listing_confirm_delete.html', {'listing': listing})


@login_required
def my_listings_view(request):
    listings = CarListing.objects.filter(seller=request.user)
    return render(request, 'predictor/my_listings.html', {'listings': listings})




@login_required
def contact_seller_view(request, pk):
    listing = get_object_or_404(CarListing, pk=pk, is_active=True)
    if listing.seller_id == request.user.id:
        messages.info(request, "This is your own listing.")
        return redirect(listing.get_absolute_url())
    if request.method != 'POST':
        return redirect(listing.get_absolute_url())
    body = request.POST.get('message', '').strip()
    if not body:
        messages.error(request, 'Write a message before contacting the seller.')
        return redirect(listing.get_absolute_url())
    conversation, _ = Conversation.objects.get_or_create(
        listing=listing, buyer=request.user, seller=listing.seller
    )
    new_message = Message.objects.create(conversation=conversation, sender=request.user, body=body)
    conversation.save()
    messages.success(request, 'Your message has been sent to the seller.')
    return redirect('predictor:conversation_detail', pk=conversation.pk)


@login_required
def inbox_view(request):
    conversations = Conversation.objects.filter(
        Q(buyer=request.user) | Q(seller=request.user)
    ).select_related('listing', 'buyer', 'seller').prefetch_related('messages').annotate(
        unread_count=Count(
            'messages',
            filter=Q(messages__read_at__isnull=True) & ~Q(messages__sender=request.user),
        )
    )
    return render(request, 'predictor/inbox.html', {'conversations': conversations})


@login_required
def listing_detail_view(request, pk):
    listing = get_object_or_404(
        CarListing.objects.select_related('seller'),
        pk=pk,
        is_active=True
    )
    return render(request, 'predictor/listing_detail.html', {
        'listing': listing,
        'photos': listing.photos.all(),
        'cover_photo': listing.photos.filter(is_cover=True).first(),
    })

@login_required
def dashboard_view(request):
    form = CarPredictionForm(request.POST or None)
    predicted_price = None
    prediction_error = None
    if request.method == 'POST' and form.is_valid():
        try:
            predicted_price = predict_car_price(form.cleaned_data)
            data = form.cleaned_data
            Prediction.objects.create(
                user=request.user, brand=data['brand'], car_model=data['model'],
                model_year=int(data['model_year']), mileage=data['milage'],
                fuel_type=data['fuel_type'], horsepower=data.get('horsepower'),
                engine_size=data.get('engine_size'), cylinders=data.get('cylinders'),
                transmission_type=data['transmission_type'], ext_col=data['ext_col'],
                int_col=data['int_col'], accident=bool(int(data['accident'])),
                clean_title=data['clean_title'], predicted_price=predicted_price,
            )
        except Exception as exc:
            prediction_error = f'The price model could not make a prediction: {exc}'
    return render(request, 'predictor/dashboard.html', {
        'form': form, 'predicted_price': predicted_price, 'prediction_error': prediction_error,
        'models_by_brand_json': json.dumps(CAR_OPTIONS['models_by_brand']),
        'recent_predictions': Prediction.objects.filter(user=request.user)[:5],
    })

@login_required
def conversation_detail_view(request, pk):
    conversation = get_object_or_404(
        Conversation.objects.select_related('listing', 'buyer', 'seller'),
        pk=pk
    )

    if request.user.id not in (conversation.buyer_id, conversation.seller_id):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if request.method == 'POST':
        body = request.POST.get('body', '').strip()

        if body:
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                body=body
            )
            conversation.save()
            return redirect(
                'predictor:conversation_detail',
                pk=conversation.pk
            )

        messages.error(request, 'Your message cannot be empty.')

    Message.objects.filter(
        conversation=conversation
    ).exclude(
        sender=request.user
    ).filter(
        read_at__isnull=True
    ).update(read_at=timezone.now())

    other_user = (
        conversation.seller
        if request.user == conversation.buyer
        else conversation.buyer
    )

    return render(request, 'predictor/conversation_detail.html', {
        'conversation': conversation,
        'thread_messages': conversation.messages.select_related('sender'),
        'other_user': other_user,
    })
