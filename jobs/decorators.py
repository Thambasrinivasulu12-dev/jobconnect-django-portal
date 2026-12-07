"""
Custom access-control decorators for the JobConnect Admin Dashboard.
"""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.shortcuts import render


def admin_required(view_func):
    """
    Restrict access to authenticated staff/admin users.
    - Anonymous users are redirected to the login page with ?next=...
    - Authenticated non-admin users receive an HTTP 403 Forbidden page.
    """

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not (request.user.is_staff or request.user.is_superuser):
            return render(request, '403.html', status=403)
        return view_func(request, *args, **kwargs)

    return _wrapped_view
