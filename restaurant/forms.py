from django import forms
from .models import Booking
import datetime


class BookingForm(forms.ModelForm):
    reservation_date = forms.DateField(
        initial=datetime.date.today,  # ✅ Dynamic default
        widget=forms.DateInput(attrs={'type': 'date'})  # ✅ Don't hardcode the value here
    )

    class Meta:
        model = Booking
        fields = ['first_name', 'reservation_date', 'reservation_slot']
