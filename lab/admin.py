from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "course",
        "difficulty",
        "language",
        "published",
        "limit",
        "closes",
    )
    list_editable = ("published", "closes")
    fields = ("title", "published", "limit", "closes")
    readonly_fields = ("title", "limit")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
