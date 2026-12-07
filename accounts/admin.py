from django.contrib import admin

from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'headline', 'location', 'experience_years', 'updated_at')
    search_fields = ('user__username', 'user__email', 'skills', 'location')
    list_filter = ('experience_years',)
