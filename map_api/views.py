from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import (
    ThuaDat, QuyHoach, LoaiDat, ChuSoHuu, 
    GiaoDichDatDai, TaiLieu, DonViHanhChinh
)
from .serializers import (
    ThuaDatSerializer, QuyHoachSerializer, 
    ChuSoHuuSerializer, GiaoDichSerializer, 
    TaiLieuSerializer, DonViHanhChinhSerializer
)
import json

def index(request):
    """Trang chủ bản đồ"""
    return render(request, 'map_api/index.html')

def dashboard(request):
    """Dashboard tổng quan"""
    return render(request, 'map_api/dashboard.html')

def thua_dat_list(request):
    """Danh sách thửa đất"""
    return render(request, 'map_api/thua_dat_list.html')

def export_page(request):
    """Trang xuất dữ liệu"""
    return render(request, 'map_api/export.html')

class ThuaDatViewSet(viewsets.ModelViewSet):
    """API CRUD cho Thửa đất (GeoJSON) - Trả về tọa độ 4326 cho Leaflet"""
    serializer_class = ThuaDatSerializer
    
    def get_queryset(self):
        from django.contrib.gis.db.models.functions import Transform
        return ThuaDat.objects.annotate(geom_4326=Transform('geom', 4326)).all()

class QuyHoachViewSet(viewsets.ModelViewSet):
    """API CRUD cho Quy hoạch (GeoJSON) - Trả về tọa độ 4326 cho Leaflet"""
    serializer_class = QuyHoachSerializer

    def get_queryset(self):
        from django.contrib.gis.db.models.functions import Transform
        return QuyHoach.objects.annotate(geom_4326=Transform('geom', 4326)).all()

class ChuSoHuuViewSet(viewsets.ModelViewSet):
    queryset = ChuSoHuu.objects.all()
    serializer_class = ChuSoHuuSerializer

class GiaoDichViewSet(viewsets.ModelViewSet):
    queryset = GiaoDichDatDai.objects.all()
    serializer_class = GiaoDichSerializer

class TaiLieuViewSet(viewsets.ModelViewSet):
    queryset = TaiLieu.objects.all()
    serializer_class = TaiLieuSerializer

class DonViHanhChinhViewSet(viewsets.ModelViewSet):
    queryset = DonViHanhChinh.objects.all()
    serializer_class = DonViHanhChinhSerializer

@api_view(['GET'])
def kiem_tra_quy_hoach(request, thua_id):
    """Kiểm tra một thửa đất có dính quy hoạch hay không"""
    try:
        thua = ThuaDat.objects.get(pk=thua_id)
        
        # Danh sách chủ sở hữu
        chu_so_huu_list = ", ".join([c.ho_ten for c in thua.chu_so_huu.all()]) or 'Chưa cập nhật'
        
        # Kiểm tra xem thửa đất có geometry không
        if not thua.geom:
            return Response({
                'thua_dat': str(thua),
                'chu_so_huu': chu_so_huu_list,
                'tinh_trang': 'Chưa có dữ liệu hình học',
                'cac_du_an': []
            })
        
        # Phép toán không gian: intersects (giao cắt)
        cac_quy_hoach = QuyHoach.objects.filter(geom__intersects=thua.geom)
        
        if cac_quy_hoach.exists():
            du_an = [q.ten_du_an for q in cac_quy_hoach]
            status = "Bị dính quy hoạch"
        else:
            du_an = []
            status = "Đất sạch - Không dính quy hoạch"
            
        return Response({
            'thua_dat': str(thua),
            'chu_so_huu': chu_so_huu_list,
            'tinh_trang': status,
            'cac_du_an': du_an
        })
    except ThuaDat.DoesNotExist:
        return Response({'error': 'Không tìm thấy thửa đất'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
def thong_ke_dien_tich(request):
    """Thống kê tổng diện tích theo từng loại đất"""
    data = ThuaDat.objects.values('loai_dat__ten_loai') \
                          .annotate(tong_dien_tich=Sum('dien_tich')) \
                          .order_by('-tong_dien_tich')
    return Response(data)

@api_view(['GET'])
def export_geojson(request):
    """Xuất toàn bộ dữ liệu thửa đất ra GeoJSON"""
    thua_dat_list = ThuaDat.objects.all()
    
    features = []
    for thua in thua_dat_list:
        if thua.geom:
            feature = {
                "type": "Feature",
                "geometry": json.loads(thua.geom.geojson),
                "properties": {
                    "id": thua.id,
                    "so_to": thua.so_to_ban_do,
                    "so_thua": thua.so_thua,
                    "dien_tich": float(thua.dien_tich) if thua.dien_tich else None,
                    "chu_so_huu": ", ".join([c.ho_ten for c in thua.chu_so_huu.all()]),
                    "loai_dat": thua.loai_dat.ten_loai if thua.loai_dat else None,
                    "xa_phuong": thua.don_vi_hanh_chinh.ten_don_vi if thua.don_vi_hanh_chinh else None,
                }
            }
            features.append(feature)
    
    geojson_data = {
        "type": "FeatureCollection",
        "features": features
    }
    
    response = HttpResponse(
        json.dumps(geojson_data, ensure_ascii=False, indent=2),
        content_type='application/json'
    )
    response['Content-Disposition'] = 'attachment; filename="thua_dat_export.geojson"'
    return response

@api_view(['GET'])
def export_shapefile(request):
    """Xuất toàn bộ dữ liệu thửa đất ra Shapefile"""
    from django.contrib.gis.gdal import Driver, SpatialReference
    import tempfile
    import zipfile
    import os
    
    temp_dir = tempfile.mkdtemp()
    shp_path = os.path.join(temp_dir, 'thua_dat_export.shp')
    
    try:
        driver = Driver('ESRI Shapefile')
        ds = driver.create_datasource(shp_path)
        
        srs = SpatialReference(3405)  # Updated to 3405
        layer = ds.create_layer('thua_dat', srs, geom_type='POLYGON')
        
        layer.add_fields([
            ('id', 'Integer'),
            ('so_to', 'String:50'),
            ('so_thua', 'String:50'),
            ('dien_tich', 'Real'),
            ('chu_so_huu', 'String:255'),
            ('loai_dat', 'String:100'),
            ('xa_phuong', 'String:100'),
        ])
        
        for thua in ThuaDat.objects.all():
            if thua.geom:
                owners = ", ".join([c.ho_ten for c in thua.chu_so_huu.all()])
                feature_dict = {
                    'id': thua.id,
                    'so_to': thua.so_to_ban_do or '',
                    'so_thua': thua.so_thua or '',
                    'dien_tich': float(thua.dien_tich) if thua.dien_tich else 0.0,
                    'chu_so_huu': owners[:254],
                    'loai_dat': thua.loai_dat.ten_loai if thua.loai_dat else '',
                    'xa_phuong': thua.don_vi_hanh_chinh.ten_don_vi if thua.don_vi_hanh_chinh else '',
                    'geom': thua.geom.wkt,
                }
                layer.add_feat(feature_dict)
        
        ds = None
        
        zip_path = os.path.join(temp_dir, 'thua_dat_export.zip')
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for ext in ['.shp', '.shx', '.dbf', '.prj', '.cpg']:
                file_path = shp_path.replace('.shp', ext)
                if os.path.exists(file_path):
                    zipf.write(file_path, os.path.basename(file_path))
        
        with open(zip_path, 'rb') as f:
            zip_data = f.read()
        
        response = HttpResponse(zip_data, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename="thua_dat_export.zip"'
        return response
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)
    finally:
        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)