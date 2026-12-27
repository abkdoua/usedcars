from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.core import mail
from django.urls import reverse
from .models import CarListing, Conversation, Message

User = get_user_model()

class MarketplaceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='seller', password='Testpass123!')
        self.listing = CarListing.objects.create(
            seller=self.user, brand='Toyota', car_model='Corolla', model_year=2020,
            mileage=45000, fuel_type='Gasoline', transmission='Automatic',
            price='52000.00', location='Tunis', condition='good'
        )

    def test_homepage_shows_active_listing(self):
        response = self.client.get(reverse('predictor:marketplace'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Toyota Corolla')

    def test_listing_detail(self):
        response = self.client.get(self.listing.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '52000')

    def test_create_listing_requires_login(self):
        response = self.client.get(reverse('predictor:listing_create'))
        self.assertEqual(response.status_code, 302)

    def test_seller_can_open_create_listing(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('predictor:listing_create'))
        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_edit_listing(self):
        other = User.objects.create_user(username='other', password='Testpass123!')
        self.client.force_login(other)
        response = self.client.get(reverse('predictor:listing_edit', args=[self.listing.pk]))
        self.assertEqual(response.status_code, 404)


class MessagingTests(TestCase):
    def setUp(self):
        self.seller = User.objects.create_user(username='seller_msg', password='Testpass123!')
        self.buyer = User.objects.create_user(username='buyer_msg', password='Testpass123!')
        self.listing = CarListing.objects.create(
            seller=self.seller, brand='Honda', car_model='Civic', model_year=2021,
            mileage=30000, fuel_type='Gasoline', price='60000.00', is_active=True
        )

    def test_buyer_can_contact_seller(self):
        self.client.force_login(self.buyer)
        response = self.client.post(reverse('predictor:contact_seller', args=[self.listing.pk]), {'message': 'Is it available?'})
        self.assertEqual(response.status_code, 302)
        conversation = Conversation.objects.get(listing=self.listing, buyer=self.buyer)
        self.assertEqual(conversation.messages.count(), 1)

    def test_seller_cannot_start_conversation_with_self(self):
        self.client.force_login(self.seller)
        self.client.post(reverse('predictor:contact_seller', args=[self.listing.pk]), {'message': 'Hello'})
        self.assertEqual(Conversation.objects.count(), 0)


    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_new_message_sends_email_notification(self):
        self.seller.email = 'seller@example.com'
        self.seller.save(update_fields=['email'])
        self.client.force_login(self.buyer)
        self.client.post(reverse('predictor:contact_seller', args=[self.listing.pk]), {'message': 'Is it available?'})
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['seller@example.com'])

    def test_unread_count_appears_for_recipient_and_clears_when_read(self):
        conversation = Conversation.objects.create(listing=self.listing, buyer=self.buyer, seller=self.seller)
        Message.objects.create(conversation=conversation, sender=self.buyer, body='Hello seller')
        self.client.force_login(self.seller)
        inbox = self.client.get(reverse('predictor:inbox'))
        self.assertContains(inbox, '1 unread')
        self.client.get(reverse('predictor:conversation_detail', args=[conversation.pk]))
        inbox = self.client.get(reverse('predictor:inbox'))
        self.assertNotContains(inbox, '1 unread')

    def test_unrelated_user_cannot_read_conversation(self):
        conversation = Conversation.objects.create(listing=self.listing, buyer=self.buyer, seller=self.seller)
        outsider = User.objects.create_user(username='outsider', password='Testpass123!')
        self.client.force_login(outsider)
        response = self.client.get(reverse('predictor:conversation_detail', args=[conversation.pk]))
        self.assertEqual(response.status_code, 403)
