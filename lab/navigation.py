"""One course per language with at least one published exercise."""

from .models import Task


def courses(request):
    if not request.user.is_authenticated:
        return {}
    if not hasattr(request, "course_menu"):
        languages = list(
            Task.objects.filter(published=True)
            .order_by("language")
            .values_list("language", flat=True)
            .distinct()
        )
        selected = request.GET.get("course") or request.session.get("course")
        if selected not in languages:
            selected = languages[0] if languages else ""
        request.course_menu = {"courses": languages, "course": selected}
    return request.course_menu
