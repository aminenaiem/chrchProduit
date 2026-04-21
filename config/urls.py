from django.contrib import admin
from django.urls import path, include   # assure-toi que 'include' est importé

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),      # cette ligne redirige la racine vers core/urls.py
]