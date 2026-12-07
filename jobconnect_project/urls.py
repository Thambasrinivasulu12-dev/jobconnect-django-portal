"""
Root URL configuration for jobconnect_project.

Routes:
- /admin/          -> Django built-in admin site
- /accounts/       -> Registration, login, logout, profile, resume management
- /                -> Public job portal, applications, and custom admin dashboard
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', include('jobs.urls')),
]

# Serve uploaded resume files during local development (DEBUG=True)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
