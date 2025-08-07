from django.shortcuts import render
from .forms import BookingForm
from .models import Menu, Booking
from django.core import serializers
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from datetime import datetime, date as dt_date
import json

# Create your views here.

def home(request):
    return render(request, 'index.html')

def about(request):
    return render(request, 'about.html')

def reservations(request):
    date = request.GET.get('date', datetime.today().date())
    bookings = Booking.objects.all()
    booking_json = serializers.serialize('json', bookings)
    return render(request, 'bookings.html', {"bookings": booking_json})

def book(request):
    form = BookingForm()
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            form.save()
    context = {
        'form': form,
        'today': dt_date.today()
    }
    return render(request, 'book.html', context)

# Menu views
def menu(request):
    menu_data = Menu.objects.all()
    main_data = {"menu": menu_data}
    return render(request, 'menu.html', {"menu": main_data})

def display_menu_item(request, pk=None):
    if pk:
        menu_item = Menu.objects.get(pk=pk)
    else:
        menu_item = ""
    return render(request, 'menu_item.html', {"menu_item": menu_item})

# API view for creating and listing bookings
@csrf_exempt
def bookings(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            # Check if booking already exists
            exist = Booking.objects.filter(
                reservation_date=data['reservation_date'],
                reservation_slot=data['reservation_slot']
            ).exists()

            if not exist:
                booking = Booking(
                    first_name=data['first_name'],
                    reservation_date=data['reservation_date'],
                    reservation_slot=data['reservation_slot'],
                )
                booking.save()
                return HttpResponse('{"status":"success"}', content_type='application/json')
            else:
                return HttpResponse(
                    '{"error": "This slot is already booked."}',
                    content_type="application/json",
                    status=400
                )

        except Exception as e:
            return HttpResponse(
                json.dumps({'error': str(e)}),
                content_type="application/json",
                status=500
            )

    else:
        # Handle GET request to return bookings for a specific date
        date_str = request.GET.get('date')

        if not date_str:
            date_obj = dt_date.today()
        else:
            try:
                date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                return HttpResponse(
                    '{"error": "Invalid date format"}',
                    content_type="application/json",
                    status=400
                )

        bookings = Booking.objects.filter(reservation_date=date_obj)
        booking_json = serializers.serialize('json', bookings)
        return HttpResponse(booking_json, content_type='application/json')
