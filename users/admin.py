from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'email', 'phone', 'address', 'profile_pic')
    search_fields = ('user__username', 'email', 'phone')
