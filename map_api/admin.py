from django.contrib.gis import admin
from .models import (
    LoaiDat, DonViHanhChinh, ChuSoHuu, ThuaDat, 
    ThuaDatChuSoHuu, GiaoDichDatDai, TaiLieu, 
    LichSuThuaDat, QuyHoach
)

class ThuaDatChuSoHuuInline(admin.TabularInline):
    model = ThuaDatChuSoHuu
    extra = 1

@admin.register(ThuaDat)
class ThuaDatAdmin(admin.GISModelAdmin):
    list_display = ('so_to_ban_do', 'so_thua', 'dien_tich', 'loai_dat', 'don_vi_hanh_chinh')
    search_fields = ('so_to_ban_do', 'so_thua', 'dia_chi_thua')
    list_filter = ('loai_dat', 'don_vi_hanh_chinh')
    inlines = [ThuaDatChuSoHuuInline]
    default_zoom = 15

@admin.register(DonViHanhChinh)
class DonViHanhChinhAdmin(admin.GISModelAdmin):
    list_display = ('ten_don_vi', 'cap', 'parent')
    list_filter = ('cap',)

@admin.register(ChuSoHuu)
class ChuSoHuuAdmin(admin.ModelAdmin):
    list_display = ('ho_ten', 'so_cccd', 'dia_chi')
    search_fields = ('ho_ten', 'so_cccd')

@admin.register(LoaiDat)
class LoaiDatAdmin(admin.ModelAdmin):
    list_display = ('ma_loai', 'ten_loai', 'mau_sac')

@admin.register(GiaoDichDatDai)
class GiaoDichAdmin(admin.ModelAdmin):
    list_display = ('loai_giao_dich', 'thua_dat', 'gia_tri', 'ngay_giao_dich')
    list_filter = ('loai_giao_dich', 'ngay_giao_dich')

@admin.register(TaiLieu)
class TaiLieuAdmin(admin.ModelAdmin):
    list_display = ('ten_tai_lieu', 'thua_dat', 'ngay_tao')

@admin.register(LichSuThuaDat)
class LichSuAdmin(admin.ModelAdmin):
    list_display = ('thua_dat', 'thoi_gian', 'nguoi_ghi_nhan')

@admin.register(QuyHoach)
class QuyHoachAdmin(admin.GISModelAdmin):
    list_display = ('ten_du_an', 'nam_quy_hoach', 'loai_quy_hoach')