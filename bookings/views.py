from django.contrib import messages
from .forms import CustomRegistrationForm
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import Court # Import your database model
def sport_detail(request, sport_name):
    # Search the database for active courts that match the exact sport clicked
    specific_courts = Court.objects.filter(sport_type=sport_name, is_active=True)
    
    context = {
        'sport_name': sport_name,
        'courts': specific_courts
    }
    
    return render(request, 'sport_detail.html', context)
def home(request):
    # 1. Ask the database for all courts that are currently active
    available_courts = Court.objects.filter(is_active=True)
    
    # 2. Package them into a dictionary
    context = {
        'courts': available_courts
    }
    
    # 3. Send the package to the index.html page
    return render(request, 'index.html', context)

def court_calendar(request, court_id):
    # Securely fetch the exact court, or show a 404 error if it doesn't exist
    court = get_object_or_404(Court, id=court_id)
    
    context = {
        'court': court
    }
    return render(request, 'court_calendar.html', context)

def time_slots(request, court_id):
    court = get_object_or_404(Court, id=court_id)
    
    # Grab the date the user picked on the previous screen
    selected_date = request.GET.get('selected_date')
    
    # If they somehow got here without picking a date, kick them back
    if not selected_date:
        return redirect('court_calendar', court_id=court.id)

    # 1. Define your facility's operational hours (9:00 AM to 8:00 PM)
    # We use 24-hour format string 'HH:00'
    all_slots = [f"{hour:02d}:00" for hour in range(9, 21)]

    # 2. Check the database for bookings on this court and date
    from .models import Booking # Ensure Booking is imported
    existing_bookings = Booking.objects.filter(court=court, date=selected_date)
    
    # Extract just the time strings from those bookings
    booked_times = [booking.time_slot.strftime("%H:%M") for booking in existing_bookings]

    # 3. Filter out the taken slots
    available_slots = []
    for slot in all_slots:
        if slot not in booked_times:
            available_slots.append(slot)

    context = {
        'court': court,
        'selected_date': selected_date,
        'available_slots': available_slots,
        'booked_times': booked_times,
        'all_slots': all_slots,
    }
    
    return render(request, 'time_slots.html', context)

def search_courts(request):
    target_sport = request.GET.get('sport')
    target_date = request.GET.get('date')
    target_time = request.GET.get('time')

    exact_matches = []
    alternative_suggestions = []

    if target_sport and target_date and target_time:
        from .models import Court, Booking
        matching_courts = Court.objects.filter(sport_type=target_sport, is_active=True)
        
        # Convert the requested time (e.g., "14:00") into an integer (14) for math
        try:
            target_hour = int(target_time.split(':')[0])
        except:
            target_hour = 12

        for court in matching_courts:
            # Find all bookings for this specific court on the requested date
            existing_bookings = Booking.objects.filter(court=court, date=target_date)
            
            # Extract just the time strings (e.g., "14:00") from those bookings
            booked_time_strings = []
            for b in existing_bookings:
                if hasattr(b.time_slot, 'strftime'):
                    booked_time_strings.append(b.time_slot.strftime("%H:%M"))
                else:
                    booked_time_strings.append(str(b.time_slot))
            
            # 1. Check if the exact requested time is completely free!
            if target_time not in booked_time_strings:
                exact_matches.append(court)
            
            # 2. If it is booked, let's find the closest available alternatives for this court
            for hour in range(9, 21): # Facility hours: 9 AM to 8 PM
                slot_str = f"{hour:02d}:00"
                
                if slot_str not in booked_time_strings and slot_str != target_time:
                    # Calculate how many hours away this free slot is from what they wanted
                    diff = abs(hour - target_hour)
                    alternative_suggestions.append({
                        'court': court,
                        'time': slot_str,
                        'diff': diff
                    })

        # Sort all the alternatives so the closest times show up first
        alternative_suggestions.sort(key=lambda x: x['diff'])
        
        # Only keep the top 4 closest suggestions to keep the UI clean
        alternative_suggestions = alternative_suggestions[:4]

    context = {
        'exact_matches': exact_matches,
        'alternatives': alternative_suggestions,
        'sport': target_sport,
        'date': target_date,
        'time': target_time,
    }
    
    return render(request, 'search_results.html', context)

@login_required(login_url='/accounts/login/')
def confirm_booking(request):
    if request.method == 'POST':
        # 1. Grab the hidden data from the HTML form
        court_id = request.POST.get('court_id')
        selected_date = request.POST.get('selected_date')
        selected_time = request.POST.get('selected_time')

        # 2. Fetch the specific court from the database
        court = get_object_or_404(Court, id=court_id)

        from .models import Booking
        # 3. Double-check that no one else booked it in the last few seconds! (Safety check)
        is_taken = Booking.objects.filter(court=court, date=selected_date, time_slot=selected_time).exists()
        
        if is_taken:
            # If someone beat them to it, send them back to the homepage
            return redirect('home') 

        # 4. Create the actual booking in the database!
        new_booking = Booking.objects.create(
            user=request.user,
            court=court,
            date=selected_date,
            time_slot=selected_time,
            status='Pending' # Matches your "Manager Approval" workflow
        )
        
        # 5. Send them to a success page/dashboard
        return redirect('user_dashboard')
        
    # If they somehow try to visit this URL directly without submitting a form, kick them home
    return redirect('home')

@login_required(login_url='/accounts/login/')
def user_dashboard(request):
    from .models import Booking
    
    # CHANGED: Now sorting by '-id' instead of '-created_at'
    my_bookings = Booking.objects.filter(user=request.user).order_by('-id')
    
    context = {
        'bookings': my_bookings
    }
    return render(request, 'dashboard.html', context)

# This completely locks the page so ONLY users with "Staff" status can enter
@staff_member_required(login_url='/accounts/login/')
def manager_dashboard(request):
    from .models import Booking
    
    # 1. Check if the manager just clicked an "Approve" or "Reject" button
    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        action = request.POST.get('action')
        
        if booking_id and action:
            # Find the exact booking
            booking = get_object_or_404(Booking, id=booking_id)
            
            # Update the status based on which button they clicked
            if action == 'approve':
                booking.status = 'Approved'
            elif action == 'reject':
                booking.status = 'Rejected'
            
            # Save the new status to the PostgreSQL database!
            booking.save()
            
        # Refresh the page so the manager sees the updated list
        return redirect('manager_dashboard')

    # 2. If it's just a normal page visit, fetch ALL bookings from newest to oldest
    all_bookings = Booking.objects.all().order_by('-id')
    
    context = {
        'bookings': all_bookings
    }
    return render(request, 'manager_dashboard.html', context)

def signup(request):
    if request.method == 'POST':
        # CHANGED HERE
        form = CustomRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        # AND CHANGED HERE
        form = CustomRegistrationForm()
        
    return render(request, 'registration/signup.html', {'form': form})

@login_required(login_url='/accounts/login/')
def confirm_booking(request):
    if request.method == 'POST':
        court_id = request.POST.get('court_id')
        selected_date = request.POST.get('selected_date')
        selected_time = request.POST.get('selected_time')

        from .models import Court, Booking
        court = get_object_or_404(Court, id=court_id)

        # 1. Check if the slot is taken
        is_taken = Booking.objects.filter(court=court, date=selected_date, time_slot=selected_time).exists()
        if is_taken:
            messages.error(request, "Sorry, someone just booked that exact time slot!")
            return redirect('home')

        # 2. BUSINESS RULE: Check the user's quota (Max 2 active bookings)
        # We count bookings that are 'Pending' or 'Approved'
        active_bookings_count = Booking.objects.filter(
            user=request.user,
            status__in=['Pending', 'Approved']
        ).count()

        if active_bookings_count >= 1:
            # Block the booking and warn the user
            messages.warning(request, "Quota Reached! You already have 2 active reservations. Upgrade to Pro for unlimited access.")
            return redirect('user_dashboard')

        # 3. If they pass the checks, create the booking!
        new_booking = Booking.objects.create(
            user=request.user,
            court=court,
            date=selected_date,
            time_slot=selected_time,
            status='Pending'
        )
        
        # 4. Send a success message
        messages.success(request, f"Success! Your request for {court.name} is now pending manager approval.")
        return redirect('user_dashboard')
        
    return redirect('home')