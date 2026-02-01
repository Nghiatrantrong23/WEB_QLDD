from rest_framework_gis.serializers import GeoFeatureModelSerializer
from rest_framework import serializers
from .models import ThuaDat, QuyHoach, LoaiDat

class ThuaDatSerializer(GeoFeatureModelSerializer):
    loai_dat_ten = serializers.CharField(source='loai_dat.ten_loai', read_only=True)
    loai_dat_mau = serializers.CharField(source='loai_dat.mau_sac', read_only=True)
    xa_phuong_ten = serializers.CharField(source='xa_phuong.ten_don_vi', read_only=True)
    
    class Meta:
        model = ThuaDat
        geo_field = "geom"
        fields = '__all__'
        
class QuyHoachSerializer(GeoFeatureModelSerializer):
    class Meta:
        model = QuyHoach
        geo_field = "geom"
        fields = '__all__'
