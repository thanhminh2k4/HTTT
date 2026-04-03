import pandas as pd
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib import messages
from .models import TramQuanTrac, DuLieuChatLuong

# BỘ LỌC BẤT TỬ: Biến mọi rác rưởi (dấu phẩy, ô trống) thành số chuẩn
def safe_float(val):
    try:
        if pd.isna(val) or val == '': return 0.0
        return float(str(val).replace(',', '.').strip())
    except:
        return 0.0

def dashboard_view(request):
    current_file = request.session.get('current_file', None)
    return render(request, 'index.html', {'current_file': current_file})

def upload_csv(request):
    if request.method == 'POST' and request.FILES.get('csv_file'):
        file = request.FILES['csv_file']
        request.session['current_file'] = file.name 
        
        try:
            df = pd.read_csv(file)
            for index, row in df.iterrows():
                ma_tram_chuan = str(row['Ma_Diem']).strip()
                
                # Cập nhật và ép số chuẩn
                tram, created = TramQuanTrac.objects.update_or_create(
                    ma_tram=ma_tram_chuan,
                    defaults={'vido': safe_float(row['Vi_do']), 'kinhdo': safe_float(row['Kinh_do'])}
                )
                
                # Dọn rác
                DuLieuChatLuong.objects.filter(tram=tram).delete()
                
                # Nạp số liệu chuẩn
                DuLieuChatLuong.objects.create(
                    tram=tram,
                    ph=safe_float(row.get('pH_1', 0)), 
                    do=safe_float(row.get('DO_1', 0)), 
                    bod5=safe_float(row.get('BOD5_1', 0)),
                    cod=safe_float(row.get('COD_1', 0)), 
                    nh4=safe_float(row.get('NH4_1', 0)), 
                    coliform=safe_float(row.get('Coliform_1', 0)),
                    diem_aqi=None, 
                    muc_do=None
                )
            messages.success(request, f'📍 Đã nạp số liệu từ "{file.name}" thành công!')
        except Exception as e:
            messages.error(request, f'Lỗi đọc file: {e}')
            
    return redirect('dashboard')

def calculate_wqi(request):
    if request.method == 'POST':
        du_lieu_chua_tinh = DuLieuChatLuong.objects.filter(diem_aqi__isnull=True)
        
        if not du_lieu_chua_tinh.exists():
            messages.warning(request, 'Không có dữ liệu mới nào cần tính toán!')
            return redirect('dashboard')

        for data in du_lieu_chua_tinh:
            score = 0
            try:
                # Đảm bảo là số trước khi so sánh
                ph = float(data.ph) if data.ph else 0.0
                do = float(data.do) if data.do else 0.0
                bod5 = float(data.bod5) if data.bod5 else 0.0
                cod = float(data.cod) if data.cod else 0.0
                nh4 = float(data.nh4) if data.nh4 else 0.0
                coliform = float(data.coliform) if data.coliform else 0.0
                
                if 6.5 <= ph <= 8.5: score += 20
                if do >= 6: score += 20
                if bod5 <= 4: score += 15
                if cod <= 10: score += 15
                if nh4 <= 0.3: score += 15
                if coliform <= 2500: score += 15
                
                if score >= 90: muc_do = "Rất tốt (Sạch)"
                elif score >= 70: muc_do = "Tốt"
                elif score >= 50: muc_do = "Trung bình"
                else: muc_do = "Ô nhiễm nặng"

                data.diem_aqi = score
                data.muc_do = muc_do
                data.save()
            except Exception as e:
                print(f"Bỏ qua trạm lỗi {data.tram.ma_tram}: {e}")
            
        if 'current_file' in request.session:
            del request.session['current_file']
            
        messages.success(request, '⚙️ Đã phân tích xong WQI! Bản đồ và biểu đồ đã được cập nhật.')
    return redirect('dashboard')

def api_diem_quan_trac(request):
    try:
        trams = TramQuanTrac.objects.all()
        features = []
        for t in trams:
            latest_data = DuLieuChatLuong.objects.filter(tram=t).last()
            if latest_data:
                feature = {
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [safe_float(t.kinhdo), safe_float(t.vido)]},
                    "properties": {
                        "ma_tram": str(t.ma_tram),
                        "wqi": latest_data.diem_aqi,
                        "muc_do": latest_data.muc_do or "Chưa tính",
                        "ph": safe_float(latest_data.ph),
                        "do": safe_float(latest_data.do)
                    }
                }
                features.append(feature)
        return JsonResponse({"type": "FeatureCollection", "features": features})
    except Exception as e:
        print(f"🚨 LỖI API: {e}")
        return JsonResponse({"type": "FeatureCollection", "features": []})