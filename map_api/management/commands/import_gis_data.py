from django.core.management.base import BaseCommand
from django.contrib.gis.gdal import DataSource
from map_api.models import LoaiDat, DonViHanhChinh, ThuaDat
from django.contrib.gis.geos import GEOSGeometry

class Command(BaseCommand):
    help = 'Import dữ liệu từ file Shapefile hoặc GeoJSON'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Đường dẫn đến file Shapefile (.shp) hoặc GeoJSON (.geojson)')
        parser.add_argument('--loai-dat', type=str, default='ODT', help='Mã loại đất mặc định')

    def handle(self, *args, **options):
        file_path = options['file_path']
        ma_loai_dat = options['loai_dat']
        
        self.stdout.write(f'Đang import từ: {file_path}')
        
        try:
            # Mở file GIS
            ds = DataSource(file_path)
            layer = ds[0]
            
            self.stdout.write(f'Tìm thấy {len(layer)} features')
            
            # Lấy loại đất mặc định
            loai_dat, _ = LoaiDat.objects.get_or_create(
                ma_loai=ma_loai_dat,
                defaults={'ten_loai': f'Loại {ma_loai_dat}'}
            )
            
            count = 0
            for feature in layer:
                geom = GEOSGeometry(feature.geom.wkt, srid=feature.geom.srid)
                
                # Chuyển sang VN-2000 nếu cần
                if geom.srid != 4756:
                    geom.transform(4756)
                
                # Lấy thuộc tính từ feature
                so_to = feature.get('so_to') or feature.get('SO_TO') or 0
                so_thua = feature.get('so_thua') or feature.get('SO_THUA') or 0
                dien_tich = feature.get('dien_tich') or feature.get('DIEN_TICH') or geom.area
                chu_so_huu = feature.get('chu_so_huu') or feature.get('CHU_SO_HUU') or ''
                
                # Tạo thửa đất
                ThuaDat.objects.create(
                    so_to=int(so_to) if so_to else None,
                    so_thua=int(so_thua) if so_thua else None,
                    dien_tich=float(dien_tich) if dien_tich else None,
                    chu_so_huu=str(chu_so_huu),
                    loai_dat=loai_dat,
                    geom=geom
                )
                count += 1
            
            self.stdout.write(self.style.SUCCESS(f'\n✅ Import thành công {count} thửa đất!'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Lỗi: {str(e)}'))
