from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Users, Courts, Reservations
import datetime


def login_view(request):
    if request.session.get('user_id'):
        return redirect('dashboard')

    form_data = {}
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        form_data = {'username': username}
        try:
            user = Users.objects.get(username=username)
            if check_password(password, user.password):
                request.session['user_id'] = user.user_id
                request.session['username'] = user.username
                request.session['full_name'] = user.full_name
                messages.success(request, f'Good day, {user.full_name}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
        except Users.DoesNotExist:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'auth/Login.html', {'form_data': form_data})


def signup_view(request):
    if request.session.get('user_id'):
        return redirect('dashboard')

    form_data = {}
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        contact_number = request.POST.get('contact_number')

        form_data = {
            'full_name': full_name,
            'email': email,
            'username': username,
            'contact_number': contact_number,
        }

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'auth/Signup.html', {'form_data': form_data})

        if Users.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'auth/Signup.html', {'form_data': form_data})

        if Users.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'auth/Signup.html', {'form_data': form_data})

        try:
            user = Users(
                full_name=full_name,
                email=email,
                username=username,
                password=make_password(password),
                contact_number=contact_number,
            )
            if request.FILES.get('profile_picture'):
                user.profile_picture = request.FILES['profile_picture']
            user.save()
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
        except Exception as e:
            messages.error(request, f'Error occurred: {str(e)}')

    return render(request, 'auth/Signup.html', {'form_data': form_data})


def logout_view(request):
    request.session.flush()
    messages.success(request, 'You have been logged out.')
    return redirect('login')


def dashboard(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user_id = request.session.get('user_id')
    user = Users.objects.get(user_id=user_id)
    courts = Courts.objects.all()
    today = datetime.date.today()
    now = datetime.datetime.now().time()

    total_courts = courts.count()

    occupied_court_ids = set(Reservations.objects.filter(
        status__in=['confirmed', 'pending'],
        reservation_date=today,
        start_time__lte=now,
        end_time__gt=now,
    ).values_list('court_id', flat=True))

    reserved_courts = len(occupied_court_ids)
    available_courts = total_courts - reserved_courts
    my_reservations = Reservations.objects.filter(user=user).count()

    courts_data = []
    for court in courts:
        courts_data.append({
            'court': court,
            'currently_occupied': court.court_id in occupied_court_ids,
        })

    context = {
        'user': user,
        'courts': courts,
        'courts_data': courts_data,
        'total_courts': total_courts,
        'available_courts': available_courts,
        'reserved_courts': reserved_courts,
        'my_reservations': my_reservations,
        'today': today,
    }
    return render(request, 'dashboard/Dashboard.html', context)


def courts_list(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user_id = request.session.get('user_id')
    user = Users.objects.get(user_id=user_id)
    courts = Courts.objects.all().order_by('court_number')
    today = datetime.date.today()
    now = datetime.datetime.now().time()

    courts_data = []
    for court in courts:
        upcoming_reservations = Reservations.objects.filter(
            court=court,
            status__in=['confirmed', 'pending'],
            reservation_date__gte=today,
        ).order_by('reservation_date', 'start_time')

        currently_occupied = Reservations.objects.filter(
            court=court,
            status__in=['confirmed', 'pending'],
            reservation_date=today,
            start_time__lte=now,
            end_time__gt=now,
        ).exists()

        courts_data.append({
            'court': court,
            'upcoming_reservations': upcoming_reservations,
            'currently_occupied': currently_occupied,
        })

    context = {
        'user': user,
        'courts_data': courts_data,
        'today': today,
    }
    return render(request, 'courts/CourtsList.html', context)


def my_reservations(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user_id = request.session.get('user_id')
    user = Users.objects.get(user_id=user_id)
    reservations = Reservations.objects.filter(user=user).order_by('-created_at')

    paginator = Paginator(reservations, 10)
    page_number = request.GET.get('page')
    reservations_page = paginator.get_page(page_number)

    context = {
        'user': user,
        'reservations': reservations_page,
    }
    return render(request, 'reservations/MyReservations.html', context)


def add_reservation(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user_id = request.session.get('user_id')
    user = Users.objects.get(user_id=user_id)
    
    courts = Courts.objects.exclude(status='maintenance').order_by('court_number')
    today_date = datetime.date.today()
    now = datetime.datetime.now().time()

    occupied_court_ids = set(Reservations.objects.filter(
        status__in=['confirmed', 'pending'],
        reservation_date=today_date,
        start_time__lte=now,
        end_time__gt=now,
    ).values_list('court_id', flat=True))

    courts_with_status = [
        {'court': c, 'currently_occupied': c.court_id in occupied_court_ids}
        for c in courts
    ]

    if request.method == 'POST':
        court_id = request.POST.get('court_id')
        reservation_date = request.POST.get('reservation_date')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        notes = request.POST.get('notes')

        if start_time >= end_time:
            messages.error(request, 'End time must be after start time.')
            return render(request, 'reservations/AddReservation.html', {
                'user': user,
                'courts': courts,
                'courts_with_status': courts_with_status,
                'today': today_date,
            })

        try:
            court = Courts.objects.get(court_id=court_id)

            
            overlapping = Reservations.objects.filter(
                court=court,
                reservation_date=reservation_date,
                status__in=['pending', 'confirmed'],
            ).exclude(end_time__lte=start_time).exclude(start_time__gte=end_time)

            if overlapping.exists():
                messages.error(request, f'Court #{court.court_number} is already reserved during that time slot. Please choose a different time.')
                return render(request, 'reservations/AddReservation.html', {
                    'user': user,
                    'courts': courts,
                    'courts_with_status': courts_with_status,
                    'today': today_date,
                })

            reservation = Reservations(
                user=user,
                court=court,
                reservation_date=reservation_date,
                start_time=start_time,
                end_time=end_time,
                notes=notes,
                status='confirmed',
            )
            reservation.save()

            messages.success(request, f'Court #{court.court_number} reserved successfully on {reservation_date} from {start_time} to {end_time}!')
            return redirect('my_reservations')
        except Exception as e:
            messages.error(request, f'Error occurred: {str(e)}')

    context = {
        'user': user,
        'courts': courts,
        'courts_with_status': courts_with_status,
        'today': today_date,
    }
    return render(request, 'reservations/AddReservation.html', context)


def cancel_reservation(request, reservation_id):
    if not request.session.get('user_id'):
        return redirect('login')

    user_id = request.session.get('user_id')
    user = Users.objects.get(user_id=user_id)

    try:
        reservation = Reservations.objects.get(reservation_id=reservation_id, user=user)
        reservation.status = 'cancelled'
        reservation.save()
        messages.success(request, 'Reservation cancelled successfully.')
    except Reservations.DoesNotExist:
        messages.error(request, 'Reservation not found.')
    except Exception as e:
        messages.error(request, f'Error occurred: {str(e)}')

    return redirect('my_reservations')



def profile(request):
    if not request.session.get('user_id'):
        return redirect('login')

    user_id = request.session.get('user_id')
    user = Users.objects.get(user_id=user_id)

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        contact_number = request.POST.get('contact_number')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if Users.objects.filter(email=email).exclude(user_id=user_id).exists():
            messages.error(request, 'Email already used by another account.')
            return render(request, 'profile/Profile.html', {'user': user})

        has_changes = (
            full_name != user.full_name or
            email != user.email or
            (contact_number or '') != (user.contact_number or '') or
            bool(new_password) or
            bool(request.FILES.get('profile_picture'))
        )

        if not has_changes:
            messages.info(request, 'No changes were made.')
            return render(request, 'profile/Profile.html', {'user': user})

        user.full_name = full_name
        user.email = email
        user.contact_number = contact_number

        if new_password:
            if new_password != confirm_password:
                messages.error(request, 'Passwords do not match.')
                return render(request, 'profile/Profile.html', {'user': user})
            user.password = make_password(new_password)

        if request.FILES.get('profile_picture'):
            user.profile_picture = request.FILES['profile_picture']

        try:
            user.save()
            request.session['full_name'] = user.full_name
            messages.success(request, 'Profile updated successfully.')
        except Exception as e:
            messages.error(request, f'Error occurred: {str(e)}')

    return render(request, 'profile/Profile.html', {'user': user})
