from django.contrib import admin

from .models import Exercise, Repository


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "published", "deadline", "attempts")
    list_editable = ("published", "deadline", "attempts")
    readonly_fields = ("slug", "course", "title", "subject", "starter", "spec")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Repository)
class RepositoryAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "remote_id")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
