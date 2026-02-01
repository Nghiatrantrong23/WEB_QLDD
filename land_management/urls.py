"""
URL configuration for land_management project.
"""
from django.contrib import admin
from django.urls import path, include
from map_api import views

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Web pages
    path('', views.dashboard, name='dashboard'),
    path('danh-sach/', views.thua_dat_list, name='thua-dat-list'),
    path('ban-do/', views.index, name='map-view'),
    path('xuat-du-lieu/', views.export_page, name='export-page'),
    
    # API endpoints
    path('', include('map_api.urls')),
]