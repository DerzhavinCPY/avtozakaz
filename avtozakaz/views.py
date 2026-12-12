import os

from django.contrib.staticfiles.views import serve as serve_static
from django.shortcuts import render
from django.views.decorators.http import require_safe


@require_safe
def static_asset(request, path):
    return serve_static(request, os.path.normpath(path), insecure=True)


def csrf_failure(request, reason=""):
    return render(request, "403_csrf.html", status=403)
