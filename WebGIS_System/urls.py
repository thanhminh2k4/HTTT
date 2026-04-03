from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('water_monitor.urls')), # Chuyển hướng toàn bộ link về app water_monitor
]