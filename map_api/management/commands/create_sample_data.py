from django.core.management.base import BaseCommand
from django.contrib.gis.geos import Polygon, MultiPolygon
from django.contrib.auth.models import User
from map_api.models import (
    LoaiDat, DonViHanhChinh, ChuSoHuu, 
    ThuaDat, ThuaDatChuSoHuu, QuyHoach
)
import random
from datetime import date

class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu cho hệ thống quản lý đất đai (Schema mới)'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu mẫu cho Schema mới...')
        
        # 0. Tạo User cho các giao dịch
        user, _ = User.objects.get_or_create(username='admin_gis', defaults={'is_staff': True, 'is_superuser': True})
        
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
            obj, _ = LoaiDat.objects.get_or_create(
                ma_loai=ma,
                defaults={'ten_loai': ten, 'mau_sac': mau}
            )
            loai_dat_objects.append(obj)
        
        # 2. Tạo đơn vị hành chính
        self.stdout.write('- Tạo đơn vị hành chính...')
        tinh, _ = DonViHanhChinh.objects.get_or_create(ten_don_vi='TP. Hồ Chí Minh', defaults={'cap': 1})
        huyen, _ = DonViHanhChinh.objects.get_or_create(ten_don_vi='Quận 1', defaults={'cap': 2, 'parent': tinh})
        
        phuong_data = ['Phường 1', 'Phường 2', 'Phường Bến Nghé', 'Phường Đa Kao']
        phuong_objects = []
        for p in phuong_data:
            obj, _ = DonViHanhChinh.objects.get_or_create(ten_don_vi=p, defaults={'cap': 3, 'parent': huyen})
            phuong_objects.append(obj)
            
        # 3. Tạo chủ sở hữu
        self.stdout.write('- Tạo chủ sở hữu...')
        chu_so_huu_objects = []
        names = ['Nguyễn Văn An', 'Trần Thị Bình', 'Lê Văn Cường', 'Phạm Minh Đức', 'Hoàng Thu Hà']
        for i, name in enumerate(names):
            obj, _ = ChuSoHuu.objects.get_or_create(
                so_cccd=f'07901234567{i}',
                defaults={
                    'ho_ten': name,
                    'dia_chi': f'Số {i+1} Đường Lê Lợi, Quận 1',
                    'ngay_birth': date(1980 + i, 1, 1)
                }
            )
            chu_so_huu_objects.append(obj)

        # 4. Tạo thửa đất (Khu vực TP.HCM)
        self.stdout.write('- Tạo thửa đất mẫu (SRID 3405)...')
        base_lon, base_lat = 106.6297, 10.8231
        
        for i in range(20):
            offset_lon = random.uniform(-0.02, 0.02)
            offset_lat = random.uniform(-0.02, 0.02)
            size = random.uniform(0.0005, 0.001)
            
            coords = [
                (base_lon + offset_lon, base_lat + offset_lat),
                (base_lon + offset_lon + size, base_lat + offset_lat),
                (base_lon + offset_lon + size, base_lat + offset_lat + size),
                (base_lon + offset_lon, base_lat + offset_lat + size),
                (base_lon + offset_lon, base_lat + offset_lat),
            ]
            
            polygon = Polygon(coords, srid=4326)
            polygon.transform(3405) # VN-2000 / UTM zone 48N
            
            thua = ThuaDat.objects.create(
                so_to_ban_do=str(random.randint(1, 20)),
                so_thua=str(100 + i),
                dien_tich=polygon.area,
                dia_chi_thua=f'Địa chỉ thửa số {i}',
                loai_dat=random.choice(loai_dat_objects),
                don_vi_hanh_chinh=random.choice(phuong_objects),
                geom=polygon
            )
            
            # Gán chủ sở hữu (1 hoặc 2 chủ)
            owners = random.sample(chu_so_huu_objects, random.randint(1, 2))
            for owner in owners:
                ThuaDatChuSoHuu.objects.create(
                    thua_dat=thua,
                    chu_so_huu=owner,
                    ty_le_so_huu=100.0 / len(owners)
                )

        # 5. Tạo quy hoạch
        self.stdout.write('- Tạo vùng quy hoạch...')
        quy_hoach_names = ['Dự án Công viên 23/9', 'Mở rộng đường Nam Kỳ Khởi Nghĩa', 'Khu đô thị mới Thủ Thiêm']
        for name in quy_hoach_names:
            offset_lon, offset_lat = random.uniform(-0.015, 0.015), random.uniform(-0.015, 0.015)
            size = random.uniform(0.002, 0.004)
            coords = [
                (base_lon + offset_lon, base_lat + offset_lat),
                (base_lon + offset_lon + size, base_lat + offset_lat),
                (base_lon + offset_lon + size, base_lat + offset_lat + size),
                (base_lon + offset_lon, base_lat + offset_lat + size),
                (base_lon + offset_lon, base_lat + offset_lat),
            ]
            polygon = Polygon(coords, srid=4326)
            polygon.transform(3405)
            multipolygon = MultiPolygon(polygon, srid=3405)
            
            QuyHoach.objects.create(
                ten_du_an=name,
                nam_quy_hoach=2025,
                loai_quy_hoach='Giao thông/Công cộng',
                geom=multipolygon
            )

        self.stdout.write(self.style.SUCCESS('\n✅ Đã tạo dữ liệu mẫu thành công cho Schema mới!'))
