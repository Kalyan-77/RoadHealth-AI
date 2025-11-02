from django.contrib import admin
from .models import RoadImage

@admin.register(RoadImage)
class RoadImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'image', 'result', 'analyzed', 'uploaded_at')
    list_filter = ('analyzed', 'uploaded_at')
    search_fields = ('user__username', 'result')
