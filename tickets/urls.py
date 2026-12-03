from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include
from django.urls import path


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('events.urls')),
    path('conta/', include('accounts.urls')),
    path('', include('orders.urls')),
]

# Serves the uploaded files while developing (does nothing when DEBUG is off)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
