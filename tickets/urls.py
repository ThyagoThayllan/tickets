"""
URL configuration for tickets project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include
from django.urls import path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('conta/', include('accounts.urls')),
    path('', include('events.urls')),
    # Temporary home page, replaced by the event list in the next step
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
]

# Serves the uploaded files while developing (does nothing when DEBUG is off)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
