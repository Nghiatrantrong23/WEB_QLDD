from django.contrib.gis.db import models
from django.contrib.auth.models import User

# 1. Danh mục Loại đất
class LoaiDat(models.Model):
    ma_loai = models.CharField(max_length=50, unique=True)
    ten_loai = models.CharField(max_length=255)
    mau_sac = models.CharField(max_length=7, default='#FFFFFF')

    def __str__(self):
        return f"{self.ma_loai} - {self.ten_loai}"

# 2. Đơn vị hành chính (Hỗ trợ đệ quy)
class DonViHanhChinh(models.Model):
    CAP_CHOICES = [
        (1, 'Tỉnh'),
        (2, 'Huyện'),
        (3, 'Xã/Phường'),
    ]
    ten_don_vi = models.CharField(max_length=255)
    cap = models.IntegerField(choices=CAP_CHOICES, null=True, blank=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children')
    geom = models.MultiPolygonField(srid=3405, null=True, blank=True)

    def __str__(self):
        return self.ten_don_vi

# 3. Chủ sở hữu
class ChuSoHuu(models.Model):
    ho_ten = models.CharField(max_length=255)
    so_cccd = models.CharField(max_length=20, unique=True)
    dia_chi = models.CharField(max_length=500, null=True, blank=True)
    ngay_birth = models.DateField(null=True, blank=True) 

    def __str__(self):
        return self.ho_ten

# 4. Thửa đất
class ThuaDat(models.Model):
    so_thua = models.CharField(max_length=50, null=True, blank=True)
    so_to_ban_do = models.CharField(max_length=50, null=True, blank=True)
    dien_tich = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    dia_chi_thua = models.CharField(max_length=500, null=True, blank=True)
    
    don_vi_hanh_chinh = models.ForeignKey(DonViHanhChinh, on_delete=models.CASCADE, null=True, blank=True)
    loai_dat = models.ForeignKey(LoaiDat, on_delete=models.PROTECT, null=True, blank=True)
    
    # Quan hệ nhiều-nhiều với Chủ sở hữu kèm tỷ lệ
    chu_so_huu = models.ManyToManyField(ChuSoHuu, through='ThuaDatChuSoHuu')
    
    geom = models.PolygonField(srid=3405, null=True, blank=True)
    ngay_cap_nhat = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Tờ {self.so_to_ban_do}, Thửa {self.so_thua}"

# 5. Bảng trung gian Thửa đất - Chủ sở hữu
class ThuaDatChuSoHuu(models.Model):
    thua_dat = models.ForeignKey(ThuaDat, on_delete=models.CASCADE)
    chu_so_huu = models.ForeignKey(ChuSoHuu, on_delete=models.CASCADE)
    ty_le_so_huu = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ('thua_dat', 'chu_so_huu')

# 6. Giao dịch đất đai
class GiaoDichDatDai(models.Model):
    ngay_giao_dich = models.DateTimeField()
    loai_giao_dich = models.CharField(max_length=100)
    gia_tri = models.DecimalField(max_digits=18, decimal_places=2, null=True, blank=True)
    nguoi_thuc_hien = models.ForeignKey(User, on_delete=models.CASCADE)
    thua_dat = models.ForeignKey(ThuaDat, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.loai_giao_dich} - {self.thua_dat}"

# 7. Tài liệu đính kèm
class TaiLieu(models.Model):
    ten_tai_lieu = models.CharField(max_length=255)
    duong_dan_file = models.FileField(upload_to='land_documents/')
    ngay_tao = models.DateTimeField(auto_now_add=True)
    thua_dat = models.ForeignKey(ThuaDat, on_delete=models.CASCADE)
    giao_dich = models.ForeignKey(GiaoDichDatDai, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.ten_tai_lieu

# 8. Lịch sử thay đổi
class LichSuThuaDat(models.Model):
    thua_dat = models.ForeignKey(ThuaDat, on_delete=models.CASCADE)
    thoi_gian = models.DateTimeField(auto_now_add=True)
    mo_ta_thay_doi = models.TextField()
    nguoi_ghi_nhan = models.ForeignKey(User, on_delete=models.CASCADE)

# 9. Quy hoạch (Duy trì tính năng kiểm tra quy hoạch)
class QuyHoach(models.Model):
    ten_du_an = models.CharField(max_length=255, null=True, blank=True)
    nam_quy_hoach = models.IntegerField(null=True, blank=True)
    loai_quy_hoach = models.CharField(max_length=100, null=True, blank=True)
    geom = models.MultiPolygonField(srid=3405, null=True, blank=True)

    def __str__(self):
        return self.ten_du_an or "Quy hoạch không tên"