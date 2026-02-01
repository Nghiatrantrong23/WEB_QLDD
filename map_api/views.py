from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Sum
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import ThuaDat, QuyHoach, LoaiDat
from .serializers import ThuaDatSerializer, QuyHoachSerializer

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
    """API CRUD cho Thửa đất (GeoJSON)"""
    queryset = ThuaDat.objects.all()
    serializer_class = ThuaDatSerializer
    
class QuyHoachViewSet(viewsets.ModelViewSet):
    """API CRUD cho Quy hoạch (GeoJSON)"""
    queryset = QuyHoach.objects.all()
    serializer_class = QuyHoachSerializer

@api_view(['GET'])
def kiem_tra_quy_hoach(request, thua_id):
    """Kiểm tra một thửa đất có dính quy hoạch hay không"""
    try:
        thua = ThuaDat.objects.get(pk=thua_id)
        
        # Kiểm tra xem thửa đất có geometry không
        if not thua.geom:
            return Response({
                'thua_dat': str(thua),
                'chu_so_huu': thua.chu_so_huu or 'Chưa cập nhật',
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
            'chu_so_huu': thua.chu_so_huu or 'Chưa cập nhật',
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
    from django.core.serializers import serialize
    from django.http import HttpResponse
    import json
    
    # Lấy tất cả thửa đất
    thua_dat_list = ThuaDat.objects.all()
    
    # Tạo GeoJSON FeatureCollection
    features = []
    for thua in thua_dat_list:
        if thua.geom:
            feature = {
                "type": "Feature",
                "geometry": json.loads(thua.geom.geojson),
                "properties": {
                    "id": thua.id,
                    "so_to": thua.so_to,
                    "so_thua": thua.so_thua,
                    "dien_tich": float(thua.dien_tich) if thua.dien_tich else None,
                    "chu_so_huu": thua.chu_so_huu,
                    "loai_dat": thua.loai_dat.ten_loai if thua.loai_dat else None,
                    "xa_phuong": thua.xa_phuong.ten_don_vi if thua.xa_phuong else None,
                }
            }
            features.append(feature)
    
    geojson_data = {
        "type": "FeatureCollection",
        "features": features
    }
    
    # Tạo response với file download
    response = HttpResponse(
        json.dumps(geojson_data, ensure_ascii=False, indent=2),
        content_type='application/json'
    )
    response['Content-Disposition'] = 'attachment; filename="thua_dat_export.geojson"'
    return response

@api_view(['GET'])
def export_shapefile(request):
    """Xuất toàn bộ dữ liệu thửa đất ra Shapefile"""
    from django.http import HttpResponse
    from django.contrib.gis.gdal import Driver
    import tempfile
    import zipfile
    import os
    from pathlib import Path
    
    # Tạo thư mục tạm
    temp_dir = tempfile.mkdtemp()
    shp_path = os.path.join(temp_dir, 'thua_dat_export.shp')
    
    try:
        # Tạo Shapefile driver
        driver = Driver('ESRI Shapefile')
        ds = driver.create_datasource(shp_path)
        
        # Tạo layer với spatial reference
        from django.contrib.gis.gdal import SpatialReference
        srs = SpatialReference(4756)  # VN-2000
        layer = ds.create_layer('thua_dat', srs, geom_type='POLYGON')
        
        # Thêm các trường thuộc tính
        from django.contrib.gis.gdal import OGRGeomType
        layer.add_fields([
            ('id', 'Integer'),
            ('so_to', 'Integer'),
            ('so_thua', 'Integer'),
            ('dien_tich', 'Real'),
            ('chu_so_huu', 'String:255'),
            ('loai_dat', 'String:100'),
            ('xa_phuong', 'String:100'),
        ])
        
        # Thêm dữ liệu
        for thua in ThuaDat.objects.all():
            if thua.geom:
                feature_dict = {
                    'id': thua.id,
                    'so_to': thua.so_to or 0,
                    'so_thua': thua.so_thua or 0,
                    'dien_tich': float(thua.dien_tich) if thua.dien_tich else 0.0,
                    'chu_so_huu': thua.chu_so_huu or '',
                    'loai_dat': thua.loai_dat.ten_loai if thua.loai_dat else '',
                    'xa_phuong': thua.xa_phuong.ten_don_vi if thua.xa_phuong else '',
                    'geom': thua.geom.wkt,
                }
                layer.add_feat(feature_dict)
        
        # Đóng datasource
        ds = None
        
        # Nén tất cả các file shapefile (.shp, .shx, .dbf, .prj) vào ZIP
        zip_path = os.path.join(temp_dir, 'thua_dat_export.zip')
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for ext in ['.shp', '.shx', '.dbf', '.prj', '.cpg']:
                file_path = shp_path.replace('.shp', ext)
                if os.path.exists(file_path):
                    zipf.write(file_path, os.path.basename(file_path))
        
        # Đọc file ZIP và trả về
        with open(zip_path, 'rb') as f:
            zip_data = f.read()
        
        response = HttpResponse(zip_data, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename="thua_dat_export.zip"'
        
        return response
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)
    
    finally:
        # Xóa thư mục tạm
        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)