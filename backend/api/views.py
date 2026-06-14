from datetime import date

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Booking, Room, User


def rooms_list(request):
    """Главная страница: список номеров с фильтрами и сортировкой. Доступна всем."""
    rooms = Room.objects.all()

    selected_type = request.GET.get('type', '')
    selected_capacity = request.GET.get('capacity', '')
    selected_sort = request.GET.get('sort', '')

    if selected_type.isdigit():
        rooms = rooms.filter(type=int(selected_type))

    if selected_capacity.isdigit():
        rooms = rooms.filter(capacity=int(selected_capacity))

    if selected_sort == 'price_asc':
        rooms = rooms.order_by('price_per_night')
    elif selected_sort == 'price_desc':
        rooms = rooms.order_by('-price_per_night')

    context = {
        'rooms': rooms,
        'room_types': Room.TYPE_CHOICES,
        'selected_type': selected_type,
        'selected_capacity': selected_capacity,
        'selected_sort': selected_sort,
        'today': date.today().isoformat(),  # для атрибута min у <input type="date">
    }
    return render(request, 'rooms.html', context)


def register(request):
    """Регистрация нового пользователя."""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        full_name = request.POST.get('full_name', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')

        error = None
        if not username or not full_name or not password:
            error = 'Заполните все поля.'
        elif password != password2:
            error = 'Пароли не совпадают.'
        elif User.objects.filter(username=username).exists():
            error = 'Пользователь с таким именем уже существует.'

        if error:
            return render(request, 'register.html', {'error': error})

        user = User.objects.create_user(username=username, password=password, full_name=full_name)
        login(request, user)
        return redirect('rooms')

    return render(request, 'register.html')


def logout_view(request):
    """
    Выход из системы по обычной ссылке <a>.
    Начиная с Django 5 встроенный LogoutView принимает только POST,
    поэтому для ссылки в навигации используем свою view.
    """
    logout(request)
    return redirect('rooms')


@login_required
def profile(request):
    """Профиль пользователя: данные, аватар, список своих бронирований."""
    if request.method == 'POST':
        avatar = request.FILES.get('avatar')
        if avatar:
            request.user.avatar_path = avatar
            request.user.save()
            messages.success(request, 'Аватар обновлён.')
        return redirect('profile')

    bookings = request.user.bookings.all()
    return render(request, 'profile.html', {'bookings': bookings})


@login_required
def book_room(request, room_id):
    """Создание бронирования из карточки номера на rooms.html."""
    room = get_object_or_404(Room, id=room_id)

    if request.method != 'POST':
        return redirect('rooms')

    try:
        check_in_date = date.fromisoformat(request.POST.get('check_in_date', ''))
        check_out_date = date.fromisoformat(request.POST.get('check_out_date', ''))
    except ValueError:
        messages.error(request, 'Укажите корректные даты заезда и выезда.')
        return redirect('rooms')

    if check_in_date < date.today():
        messages.error(request, 'Дата заезда не может быть в прошлом.')
        return redirect('rooms')

    if check_out_date <= check_in_date:
        messages.error(request, 'Дата выезда должна быть позже даты заезда.')
        return redirect('rooms')

    nights = (check_out_date - check_in_date).days
    total_price = nights * room.price_per_night

    Booking.objects.create(
        user=request.user,
        room=room,
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        total_price=total_price,
        status=Booking.ACTIVE,
    )
    messages.success(
        request,
        f'Номер №{room.room_number} забронирован на {nights} ночей. Итого: {total_price}.',
    )
    return redirect('profile')


@login_required
def cancel_booking(request, booking_id):
    """Отмена своего бронирования (смена статуса, без удаления)."""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if request.method == 'POST' and booking.status == Booking.ACTIVE:
        booking.status = Booking.CANCELLED
        booking.save()
        messages.success(request, 'Бронирование отменено.')

    return redirect('profile')