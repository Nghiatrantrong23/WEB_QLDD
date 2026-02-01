from django.core.management.base import BaseCommand
from django.contrib.gis.geos import Polygon
from map_api.models import LoaiDat, DonViHanhChinh, ThuaDat, QuyHoach
import random

class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu cho hệ thống quản lý đất đai'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu mẫu...')
        
        # 1. Tạo loại đất
        self.stdout.write('- Tạo loại đất...')
        loai_dat_data = [
            ('ODT', 'Đất ở đô thị', '#FF6B6B'),
            ('CLN', 'Đất trồng cây lâu năm', '#4ECDC4'),
            ('LUA', 'Đất trồng lúa', '#95E1D3'),
            ('NKD', 'Đất nông nghiệp khác', '#F7DC6F'),
            ('XD', 'Đất xây dựng công trình', '#BB8FCE'),
        ]
        
        loai_dat_objects = []
        for ma, ten, mau in loai_dat_data:
            obj, created = LoaiDat.objects.get_or_create(
                ma_loai=ma,
                defaults={'ten_loai': ten, 'mau_sac': mau}
            )
            loai_dat_objects.append(obj)
            if created:
                self.stdout.write(f'  ✓ {ten}')
        
        # 2. Tạo đơn vị hành chính
        self.stdout.write('- Tạo đơn vị hành chính...')
        xa_phuong_data = [
            ('Phường 1', 'XA'),
            ('Phường 2', 'XA'),
            ('Phường 3', 'XA'),
            ('Xã Tân Phú', 'XA'),
            ('Xã Bình Hòa', 'XA'),
        ]
        
        xa_phuong_objects = []
        for ten, cap in xa_phuong_data:
            obj, created = DonViHanhChinh.objects.get_or_create(
                ten_don_vi=ten,
                defaults={'cap_do': cap}
            )
            xa_phuong_objects.append(obj)
            if created:
                self.stdout.write(f'  ✓ {ten}')
        
        # 3. Tạo thửa đất (khu vực TP.HCM)
        self.stdout.write('- Tạo thửa đất mẫu...')
        
        # Tọa độ trung tâm TP.HCM
        base_lon = 106.6297
        base_lat = 10.8231
        
        thua_count = 0
        for i in range(20):  # Tạo 20 thửa đất
            # Tạo polygon ngẫu nhiên xung quanh tọa độ trung tâm
            offset_lon = random.uniform(-0.05, 0.05)
            offset_lat = random.uniform(-0.05, 0.05)
            
            # Tạo polygon hình chữ nhật nhỏ
            size = random.uniform(0.001, 0.003)
            coords = [
                (base_lon + offset_lon, base_lat + offset_lat),
                (base_lon + offset_lon + size, base_lat + offset_lat),
                (base_lon + offset_lon + size, base_lat + offset_lat + size),
                (base_lon + offset_lon, base_lat + offset_lat + size),
                (base_lon + offset_lon, base_lat + offset_lat),  # Đóng polygon
            ]
            
            polygon = Polygon(coords, srid=4326)
            polygon.transform(4756)  # Chuyển sang VN-2000
            
            # Tính diện tích (m2)
            dien_tich = polygon.area
            
            ThuaDat.objects.create(
                so_to=random.randint(1, 10),
                so_thua=100 + i,
                dien_tich=dien_tich,
                chu_so_huu=f'Nguyễn Văn {chr(65 + i % 26)}',
                loai_dat=random.choice(loai_dat_objects),
                xa_phuong=random.choice(xa_phuong_objects),
                geom=polygon
            )
            thua_count += 1
        
        self.stdout.write(f'  ✓ Đã tạo {thua_count} thửa đất')
        
        # 4. Tạo quy hoạch
        self.stdout.write('- Tạo vùng quy hoạch...')
        
        quy_hoach_data = [
            ('Dự án mở rộng đường Nguyễn Huệ', 2025, 'Giao thông'),
            ('Khu công viên trung tâm', 2026, 'Công viên'),
            ('Dự án nhà ở xã hội', 2024, 'Nhà ở'),
        ]
        
        for ten, nam, loai in quy_hoach_data:
            offset_lon = random.uniform(-0.03, 0.03)
            offset_lat = random.uniform(-0.03, 0.03)
            
            size = random.uniform(0.005, 0.01)
            coords = [
                (base_lon + offset_lon, base_lat + offset_lat),
                (base_lon + offset_lon + size, base_lat + offset_lat),
                (base_lon + offset_lon + size, base_lat + offset_lat + size),
                (base_lon + offset_lon, base_lat + offset_lat + size),
                (base_lon + offset_lon, base_lat + offset_lat),
            ]
            
            from django.contrib.gis.geos import MultiPolygon
            polygon = Polygon(coords, srid=4326)
            polygon.transform(4756)
            multi_polygon = MultiPolygon(polygon, srid=4756)
            
            QuyHoach.objects.create(
                ten_du_an=ten,
                nam_quy_hoach=nam,
                loai_quy_hoach=loai,
                geom=multi_polygon
            )
            self.stdout.write(f'  ✓ {ten}')
        
        self.stdout.write(self.style.SUCCESS('\n✅ Hoàn thành! Đã tạo dữ liệu mẫu thành công.'))
        self.stdout.write(f'\nThống kê:')
        self.stdout.write(f'  - Loại đất: {LoaiDat.objects.count()}')
        self.stdout.write(f'  - Đơn vị hành chính: {DonViHanhChinh.objects.count()}')
        self.stdout.write(f'  - Thửa đất: {ThuaDat.objects.count()}')
        self.stdout.write(f'  - Quy hoạch: {QuyHoach.objects.count()}')
