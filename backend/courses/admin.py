from django.contrib import admin

from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "level", "fees", "next_batch_date", "is_active")
    list_filter = ("category", "level", "is_active")
    search_fields = ("name",)