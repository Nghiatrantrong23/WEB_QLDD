from rest_framework_gis.serializers import GeoFeatureModelSerializer
from rest_framework_gis.fields import GeometryField
from rest_framework import serializers
from .models import ThuaDat, QuyHoach, LoaiDat, ChuSoHuu, GiaoDichDatDai, TaiLieu, DonViHanhChinh

class DonViHanhChinhSerializer(serializers.ModelSerializer):
    class Meta:
        model = DonViHanhChinh
        fields = ['id', 'ten_don_vi', 'cap', 'parent']

class ChuSoHuuSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChuSoHuu
        fields = ['id', 'ho_ten', 'so_cccd', 'dia_chi']

class ThuaDatSerializer(GeoFeatureModelSerializer):
    geom_4326 = GeometryField()
    loai_dat_ten = serializers.SerializerMethodField()
    loai_dat_mau = serializers.SerializerMethodField()
    xa_phuong_ten = serializers.SerializerMethodField()
    # Lấy danh sách tên các chủ sở hữu
    chu_so_huu_list = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field='ho_ten',
        source='chu_so_huu'
    )
    
    def get_loai_dat_ten(self, obj):
        return obj.loai_dat.ten_loai if obj.loai_dat else 'Chưa phân loại'

    def get_loai_dat_mau(self, obj):
        return obj.loai_dat.mau_sac if obj.loai_dat else '#cccccc'

    def get_xa_phuong_ten(self, obj):
        return obj.don_vi_hanh_chinh.ten_don_vi if obj.don_vi_hanh_chinh else 'Chưa cập nhật'
    
    class Meta:
        model = ThuaDat
        geo_field = "geom_4326"
        fields = [
            'id', 'so_thua', 'so_to_ban_do', 'dien_tich', 'dia_chi_thua', 
            'loai_dat', 'loai_dat_ten', 'loai_dat_mau', 
            'don_vi_hanh_chinh', 'xa_phuong_ten', 
            'chu_so_huu_list', 'ngay_cap_nhat', 'geom_4326'
        ]
        
class QuyHoachSerializer(GeoFeatureModelSerializer):
    geom_4326 = GeometryField()
    class Meta:
        model = QuyHoach
        geo_field = "geom_4326"
        fields = ['id', 'ten_du_an', 'nam_quy_hoach', 'loai_quy_hoach', 'geom_4326']

class GiaoDichSerializer(serializers.ModelSerializer):
    class Meta:
        model = GiaoDichDatDai
        fields = '__all__'

class TaiLieuSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaiLieu
        fields = '__all__'
