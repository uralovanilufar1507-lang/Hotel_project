from django.urls import path
from .views import room_list, room_detail, my_bookings

app_name = 'rooms'

urlpatterns = [
    path('rooms_list/', room_list, name='rooms_list'),
    path('rooms/<slug:slug>/', room_detail, name='room_detail'),
    path('my-bookings/', my_bookings, name='my_bookings'),
]