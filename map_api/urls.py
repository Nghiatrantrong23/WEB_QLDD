from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Router tự động tạo URLs cho ViewSets
router = DefaultRouter()
router.register(r'thua-dat', views.ThuaDatViewSet, basename='thuadat')
router.register(r'quy-hoach', views.QuyHoachViewSet, basename='quyhoach')
router.register(r'chu-so_huu', views.ChuSoHuuViewSet, basename='chusohuu')
router.register(r'giao-dich', views.GiaoDichViewSet, basename='giaodich')
router.register(r'tai-lieu', views.TaiLieuViewSet, basename='tailieu')
router.register(r'don-vi-hanh-chinh', views.DonViHanhChinhViewSet, basename='dvhc')

urlpatterns = [
    # API endpoints từ Router
    path('api/', include(router.urls)),
    
    # Custom API endpoints
    path('api/kiem-tra-quy-hoach/<int:thua_id>/', views.kiem_tra_quy_hoach, name='kiem-tra-quy-hoach'),
    path('api/thong-ke/', views.thong_ke_dien_tich, name='thong-ke'),
    
    # Export endpoints
    path('api/export/geojson/', views.export_geojson, name='export-geojson'),
    path('api/export/shapefile/', views.export_shapefile, name='export-shapefile'),
]
