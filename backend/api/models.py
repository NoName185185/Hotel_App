from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    full_name = models.CharField(max_length=150)
    avatar_path = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return self.username


class Room(models.Model):
    STANDARD = 1
    DELUXE = 2
    SUITE = 3
    TYPE_CHOICES = [
        (STANDARD, 'Стандарт'),
        (DELUXE, 'Делюкс'),
        (SUITE, 'Люкс'),
    ]

    room_number = models.CharField(max_length=20)
    type = models.PositiveSmallIntegerField(choices=TYPE_CHOICES)
    price_per_night = models.PositiveIntegerField()
    capacity = models.PositiveSmallIntegerField()
    description = models.TextField(blank=True)
    # Относительный путь к статическому файлу в frontend/images/,
    # например 'images/standard1.jpg'. В шаблоне: {% static room.image_path %}
    image_path = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['room_number']

    def __str__(self):
        return f'№{self.room_number} — {self.get_type_display()}'


class Booking(models.Model):
    ACTIVE = 'active'
    CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (ACTIVE, 'Активна'),
        (CANCELLED, 'Отменена'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    total_price = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=ACTIVE)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f'{self.user} -> {self.room} ({self.check_in_date} – {self.check_out_date})'