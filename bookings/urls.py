from django.urls import path
from .views import LSASearchView, BookingCreateView, PaymentWebhookView


urlpatterns = [
    path('lsa/', LSASearchView.as_view(), name='lsa-search'),
    path('booking/', BookingCreateView.as_view(), name='booking-create'),

    path('v1/lsas/search/', LSASearchView.as_view(), name='lsa-search-v1'),
    path('v1/bookings/', BookingCreateView.as_view(), name='booking-create-v1'),
    path('payments/webhook/',PaymentWebhookView.as_view(),name='payment-webhook'),
]