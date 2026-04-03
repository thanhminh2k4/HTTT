from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'), 
    path('upload/', views.upload_csv, name='upload_csv'), 
    path('calculate/', views.calculate_wqi, name='calculate_wqi'), # <--- THÊM DÒNG NÀY
    path('api/diem-quan-trac/', views.api_diem_quan_trac, name='api_diem_quan_trac'), 
]