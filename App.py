import streamlit as st
import pandas as pd
from datetime import datetime
import math, os
st.set_page_config(page_title="SIKELAS Gen2", page_icon="📚", layout="centered")
st.title("📚 SIKELAS Gen2")
st.caption("Absensi GPS | Kelompok 5 | Bisa dibuka di semua browser")
SEKOLAH_LAT = -6.200000
SEKOLAH_LON = 106.800000
RADIUS_M = 1000
KODE_ABSEN = "KELAS5"
FILE_ABSEN = "absensi.csv"
def jarak(lat1, lon1, lat2, lon2):
    R = 6371000
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dlat = math.radians(lat2-lat1)
    dlon = math.radians(lon2-lon1)
    a = math.sin(dlat/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dlon/2)**2
    return 2*R*math.asin(math.sqrt(a))
menu = st.sidebar.selectbox("Menu", ["Absen Siswa", "Rekap Guru", "Info"])
if menu == "Absen Siswa":
    st.subheader("1. Cek Lokasi Kamu")
    st.info("Bisa dibuka di Chrome / Safari / Edge / Firefox / Opera - Aktifkan GPS & Izinkan Lokasi!")
    params = st.query_params
    lat = params.get("lat", None)
    lon = params.get("lon", None)
    st.components.v1.html("""
    <button onclick="getLoc()" style="width:100%;padding:15px;background:#4CAF50;color:white;border:none;border-radius:10px;font-size:18px;cursor:pointer;">CEK LOKASI SAYA</button>
    <p id="status" style="text-align:center;"></p>
    <script>
    function getLoc(){
      document.getElementById('status').innerHTML = 'Mencari lokasi... Klik ALLOW / IZINKAN!';
      if(!navigator.geolocation){
        document.getElementById('status').innerHTML = 'Browser kamu tidak support GPS! Coba buka di Chrome / Safari!';
        return;
      }
      navigator.geolocation.getCurrentPosition(function(pos){
        let url = new URL(window.location.href);
        url.searchParams.set('lat', pos.coords.latitude);
        url.searchParams.set('lon', pos.coords.longitude);
        window.location.href = url.toString();
      }, function(err){
        document.getElementById('status').innerHTML = 'GAGAL: ' + err.message + ' - Aktifkan GPS & Izinkan Lokasi di setting browser!';
      }, {enableHighAccuracy:true, timeout:15000, maximumAge:0});
    }
    </script>
    """, height=130)
    dalam_area = False
    j = 0
    if lat and lon:
        try:
            lat = float(lat)
            lon = float(lon)
            j = jarak(lat, lon, SEKOLAH_LAT, SEKOLAH_LON)
            st.success(f"Lokasi ketemu! Lat: {lat:.6f}, Lon: {lon:.6f}")
            st.info(f"Jarak ke sekolah: {int(j)} meter (Maks: {RADIUS_M}m = 1 KM)")
            if j <= RADIUS_M:
                st.success("KAMU DI DALAM AREA SEKOLAH (1 KM)")
                dalam_area = True
            else:
                st.warning("DI LUAR AREA - Kamu lebih dari 1 KM dari sekolah")
        except:
            st.error("Lokasi error")
    else:
        st.warning("Belum cek lokasi. Klik tombol hijau & klik ALLOW / IZINKAN!")
    st.divider()
    st.subheader("2. Isi Absen")
    nama = st.text_input("Nama Lengkap")
    kelas = st.selectbox("Kelas", ["X-1","X-2","X-3","XI-1","XI-2","XII-1","XII-2"])
    kode = st.text_input("Kode Absen", type="password")
    if st.button("ABSEN DI SINI", use_container_width=True):
        if not nama:
            st.error("Isi nama dulu!")
        elif kode != KODE_ABSEN:
            st.error("Kode salah! Kodenya KELAS5")
        elif not lat or not lon:
            st.error("Klik CEK LOKASI SAYA dulu!")
        elif not dalam_area:
            st.error(f"Kamu di luar area! Jarak {int(j)}m, maks 1000m (1 KM)")
        else:
            data_baru = pd.DataFrame([{"Tanggal": datetime.now().strftime("%d-%m-%Y"),"Jam": datetime.now().strftime("%H:%M:%S"),"Nama": nama,"Kelas": kelas,"Lat": lat,"Lon": lon,"Jarak_m": int(j),"Status": "Hadir"}])
            if os.path.exists(FILE_ABSEN):
                data_lama = pd.read_csv(FILE_ABSEN)
                data_gabung = pd.concat([data_lama, data_baru], ignore_index=True)
            else:
                data_gabung = data_baru
            data_gabung.to_csv(FILE_ABSEN, index=False)
            st.balloons()
            st.success(f"BERHASIL! {nama} ({kelas}) absen jam {datetime.now().strftime('%H:%M:%S')}")
elif menu == "Rekap Guru":
    st.subheader("Rekap Absensi")
    if os.path.exists(FILE_ABSEN):
        df = pd.read_csv(FILE_ABSEN)
        st.dataframe(df, use_container_width=True)
        st.download_button("Download CSV", df.to_csv(index=False), "rekap_absen.csv")
        st.metric("Total Hadir", len(df))
    else:
        st.info("Belum ada yang absen")
else:
    st.subheader("Info App")
    st.write("Kode Absen: KELAS5")
    st.write("Radius: 1000 meter (1 KM)")
    st.write("Support: Chrome, Safari, Edge, Firefox, Opera, dll")
    st.write("Cara Pakai: Buka link di browser manapun > CEK LOKASI SAYA > ALLOW > Isi Nama > ABSEN")
