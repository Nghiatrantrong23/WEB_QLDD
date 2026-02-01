from django.contrib.gis.db import models

# 1. Danh mục Loại đất (Để thống kê cơ cấu đất đai)
class LoaiDat(models.Model):
    ma_loai = models.CharField(max_length=10, unique=True) # Ví dụ: ODT, CLN, LUK
    ten_loai = models.CharField(max_length=100, null=True, blank=True)
    mau_sac = models.CharField(max_length=7, default='#FFFFFF') # Mã màu Hex để vẽ lên bản đồ

    def __str__(self):
        return f"{self.ma_loai} - {self.ten_loai}"

# 2. Đơn vị hành chính (Hỗ trợ ra quyết định theo khu vực)
class DonViHanhChinh(models.Model):
    ten_don_vi = models.CharField(max_length=100)
    cap_do = models.CharField(max_length=20, choices=[('XA', 'Xã/Phường'), ('HUYEN', 'Quận/Huyện')], default='XA')
    geom = models.MultiPolygonField(srid=4756, null=True, blank=True) # Ranh giới hành chính

    def __str__(self):
        return self.ten_don_vi

# 3. Thửa đất (Dữ liệu cốt lõi)
class ThuaDat(models.Model):
    so_to = models.IntegerField(null=True, blank=True)
    so_thua = models.IntegerField(null=True, blank=True)
    dien_tich = models.FloatField(help_text="Diện tích pháp lý (m2)", null=True, blank=True)
    chu_so_huu = models.CharField(max_length=255, null=True, blank=True)
    loai_dat = models.ForeignKey(LoaiDat, on_delete=models.PROTECT, null=True, blank=True)
    xa_phuong = models.ForeignKey(DonViHanhChinh, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Dữ liệu không gian - Polygon thửa đất
    geom = models.PolygonField(srid=4756, null=True, blank=True) 
    
    ngay_cap_nhat = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Thửa đất"

    def __str__(self):
        return f"Tờ {self.so_to}, Thửa {self.so_thua}"

# 4. Quy hoạch (Dữ liệu hỗ trợ ra quyết định)
class QuyHoach(models.Model):
    ten_du_an = models.CharField(max_length=255, null=True, blank=True)
    nam_quy_hoach = models.IntegerField(null=True, blank=True)
    loai_quy_hoach = models.CharField(max_length=100, null=True, blank=True) # Ví dụ: Giao thông, Công viên
    
    # Vùng quy hoạch
    geom = models.MultiPolygonField(srid=4756, null=True, blank=True)

    def __str__(self):
        return self.ten_du_an