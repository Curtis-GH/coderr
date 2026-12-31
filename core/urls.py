"""Central URL routing of the Coderr backend."""

# 2. Third-party
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, register_converter

# 3. Local
from core.converters import IdConverter

# Must be registered before the URL files of the apps are included.
register_converter(IdConverter, 'id')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('auth_app.api.urls')),
    path('api/', include('profile_app.api.urls')),
    path('api/', include('offers_app.api.urls')),
    path('api/', include('orders_app.api.urls')),
    path('api/', include('reviews_app.api.urls')),
    path('api/', include('info_app.api.urls')),
]

# Serves uploaded files during development (only active if DEBUG is on).
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
