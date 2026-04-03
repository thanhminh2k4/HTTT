from django.db import models

# 1. Bảng lưu thông tin Trạm quan trắc (Tọa độ)
class TramQuanTrac(models.Model):
    ma_tram = models.CharField(max_length=50, unique=True, verbose_name="Mã Trạm")
    ten_tram = models.CharField(max_length=255, null=True, blank=True)
    vido = models.FloatField(verbose_name="Vĩ độ (Lat)")
    kinhdo = models.FloatField(verbose_name="Kinh độ (Lon)")

    def __str__(self):
        return self.ma_tram

# 2. Bảng lưu dữ liệu môi trường và Điểm ô nhiễm
class DuLieuChatLuong(models.Model):
    tram = models.ForeignKey(TramQuanTrac, on_delete=models.CASCADE, related_name='dulieu')
    thoi_gian = models.DateTimeField(auto_now_add=True) # Tự động lấy giờ upload
    
    # Các chỉ số quan trắc
    ph = models.FloatField(verbose_name="Chỉ số pH")
    do = models.FloatField(verbose_name="Oxy hòa tan (DO)")
    bod5 = models.FloatField(verbose_name="BOD5")
    cod = models.FloatField(verbose_name="COD")
    nh4 = models.FloatField(verbose_name="NH4")
    coliform = models.FloatField(verbose_name="Coliform")
    
    # Cột này Server sẽ TỰ ĐỘNG TÍNH TOÁN và điền vào
    diem_aqi = models.FloatField(null=True, blank=True, verbose_name="Điểm Ô nhiễm")
    muc_do = models.CharField(max_length=50, null=True, blank=True, verbose_name="Mức độ") # Tốt, Xấu, Ô nhiễm...

    def __str__(self):
        return f"{self.tram.ma_tram} - {self.thoi_gian.strftime('%d/%m/%Y')}"