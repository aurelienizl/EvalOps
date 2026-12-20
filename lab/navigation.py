"""List courses with published exercises."""

from .models import Task


def courses(request):
    if not request.user.is_authenticated:
        return {}
    if not hasattr(request, "course_menu"):
        titles = list(
            Task.objects.filter(published=True)
            .order_by("course")
            .values_list("course", flat=True)
            .distinct()
        )
        selected = request.GET.get("course") or request.session.get("course")
        if selected not in titles:
            selected = titles[0] if titles else ""
        request.course_menu = {"courses": titles, "course": selected}
    return request.course_menu
