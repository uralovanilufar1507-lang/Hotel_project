from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from apps.rooms.models import Room, Image, Booking
from .form import RoomForm
from django.core.paginator import Paginator
from datetime import datetime
from django.contrib import messages
from django.contrib.auth.models import User


def room_list(request):
    rooms = Room.objects.all()
    page = request.GET.get('page')
    check_in = request.GET.get('checkin-date')
    check_out = request.GET.get('checkout-date')
    max_adults = request.GET.get('adults')
    max_children = request.GET.get('children')
    price = request.GET.get('price')
    room_number = request.GET.get('room_number')

    max_adults = int(max_adults) if max_adults else 0
    max_children = int(max_children) if max_children else 0
    room_number = int(room_number) if room_number else 0
    price = int(price) if price else 0

    if check_in and check_out:
        rooms = rooms.filter(
            ~Q(rooms_booking__check_in__lte=check_out) |
            ~Q(rooms_booking__check_out__gte=check_in)
        ).distinct()

        if room_number != 0:
            rooms = rooms.filter(room_number1=room_number)

        if max_adults != 0 or max_children != 0:
            rooms_max_person = rooms.filter(max_person=max_adults + max_children)
            rooms = rooms.intersection(rooms_max_person)

        messages.info(request, f'Numbers of rooms found: {rooms.count()}')

    paginator = Paginator(rooms, 3)
    page_obj = paginator.get_page(page)

    cnt = {
        'object_list': page_obj,
    }
    return render(request, 'rooms/room.html', cnt)


def room_detail(request, slug):
    room = get_object_or_404(Room, slug=slug)
    form = RoomForm()
    ctx = {}

    if request.method == 'POST':
        check_in = '20' + '-'.join(request.POST['check_in'].split('/')[::-1])
        check_out = '20' + '-'.join(request.POST['check_out'].split('/')[::-1])

        data = {
            'check_in': check_in,
            'check_out': check_out,
        }

        farq = abs(
            (
                datetime.strptime(check_out, '%Y-%m-%d') -
                datetime.strptime(check_in, '%Y-%m-%d')
            ).days
        )
        ctx['farq'] = farq

        form = RoomForm(data)

        if form.is_valid():
            obj = form.save(commit=False)
            obj.room = room
            obj.author_id = request.user.id
            obj.save()

            messages.success(
                request,
                f'You booked the room for {farq} days and the total price $={farq * room.price}'
            )
            return redirect('.')
        else:
            messages.error(request, 'The room is already booked or form is invalid!')
            return redirect('/')

    ctx = {
        'room': room,
        'form': form,
    }
    return render(request, 'rooms/my_bookings.html', ctx)
from django.contrib.auth.decorators import login_required

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(author=request.user).order_by('-id')
    ctx = {
        'bookings': bookings,
    }
    return render(request, 'rooms/my-bookings.html', ctx)