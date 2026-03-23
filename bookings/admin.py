from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Court, Booking

admin.site.register(CustomUser, UserAdmin)
admin.site.register(Court)
admin.site.register(Booking)
# Register your models here.
