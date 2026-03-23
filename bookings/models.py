from django.db import models
from django.contrib.auth.models import AbstractUser

# 1. Our Custom User
class CustomUser(AbstractUser):
    # Determines if they use the public site or the admin dashboard
    is_manager = models.BooleanField(default=False) 
    # The counter that will eventually trigger n8n
    weekly_booking_count = models.IntegerField(default=0)

    def __str__(self):
        return self.username

# 2. The Court Inventory
class Court(models.Model):
    name = models.CharField(max_length=100) # e.g., "Volleyball Court 1"
    sport_type = models.CharField(max_length=50) # e.g., "Tennis", "Basketball"
    is_active = models.BooleanField(default=True) # Manager can disable for maintenance

    def __str__(self):
        return f"{self.name} ({self.sport_type})"

# 3. The Booking Transaction
class Booking(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    court = models.ForeignKey(Court, on_delete=models.CASCADE)
    date = models.DateField()
    time_slot = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    manager_notes = models.TextField(blank=True, null=True) # For the negative rejection case

    def __str__(self):
        return f"{self.user.username} - {self.court.name} on {self.date}"