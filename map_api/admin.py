

# Register your models here.
from django.contrib.gis import admin
from .models import ThuaDat, LoaiDat, DonViHanhChinh

@admin.register(ThuaDat)
class ThuaDatAdmin(admin.GISModelAdmin):
    # Dòng quan trọng nhất để tránh lỗi TemplateDoesNotExist:
    gis_widget_kwargs = {
        'attrs': {
            'default_zoom': 15,
        }
    }

admin.site.register(LoaiDat)
admin.site.register(DonViHanhChinh)