import streamlit as st
import pandas as pd
import math
import time
from datetime import datetime
import streamlit.components.v1 as components

KODE_ABSEN_HARI_INI = "KELAS5"

st.set_page_config(page_title="SIKELAS Kelompok 5", page_icon="🎓", layout="centered")

st.markdown("""
<style>
.stApp { background-color: #0E1117; }
.main-card { background: linear-gradient(135deg, #1E90FF, #00C6FF); padding: 14px; border-radius: 16px; color: white; text-align: center; }
div.stButton > button { border-radius: 14px; height: 52px !important; font-size: 14px !important; font-weight: 600; }
@keyframes fadeUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
.welcome-box { text-align: center; padding-top: 120px; animation: fadeUp 0.8s ease; }
.welcome-logo { font-size: 80px; }
.welcome-nama { font-size: 28px; font-weight: bold; color: white; }
.welcome-sub { color: #00C6FF; font-size: 15px; }
</style>
""", unsafe_allow_html=True)

KAMPUS_LAT = -6.575883
KAMPUS_LON = 106.650615
KAMPUS_ALAMAT = "Jl. Raya Leuwiliang-Cibungbulang, Cemplang, Cibungbulang, Bogor 16630"

def jarak_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

NAMA = ["ANDIKA RAMDONI","FITRA RAMDAN","GIRI SETIAWAN","HILYAH MASROFAH","ICA ZAHIRA FADLIKA","JAELANI","LAILA ZAHRA","MUHAMAD FAISAL AKBAR","MUHAMAD SYAHDAN MUZAQI","PUTRI ESA","RASYID SIDIQ","SATRIA ALFARIZA","SITI ZAHROTUNNAJIAH"]

if "USERS" not in st.session_state:
    st.session_state.USERS = {n: "12345" for n in NAMA}
if "login" not in st.session_state:
    st.session_state.login = False
    st.session_state.nama = ""
    st.session_state.absensi = []
    st.session_state.kas = []
    st.session_state.pengumuman = ["Selamat datang di SIKELAS Kelompok 5!"]
    st.session_state.page = "beranda"
    st.session_state.show_welcome = False

if not st.session_state.login:
    st.markdown("<div class='main-card'><h2 style='margin:0'>🎓 SIKELAS</h2><p style='margin:0;font-size:13px'>Kelompok 5 - Sistem Informasi - ITB Vinus Bogor</p></div>", unsafe_allow_html=True)
    st.write("")
    nama = st.text_input("Nama", placeholder="Masukan Nama")
    sandi = st.text_input("Sandi", placeholder="Masukan Sandi", type="password")
    if st.button("MASUK", use_container_width=True, type="primary"):
        if nama.strip().upper() in st.session_state.USERS and st.session_state.USERS[nama.strip().upper()] == sandi:
            st.session_state.login = True
            st.session_state.nama = nama.strip().upper()
            st.session_state.show_welcome = True
            st.rerun()
        else:
            st.error("Nama / Sandi salah!")
    st.stop()

if st.session_state.show_welcome:
    st.markdown(f"""
    <div class='welcome-box'>
        <div class='welcome-logo'>🎓</div>
        <div style='font-size:16px;color:grey;margin-top:10px'>Selamat Datang,</div>
        <div class='welcome-nama'>{st.session_state.nama}!</div>
        <div class='welcome-sub'>SIKELAS Kelompok 5</div>
        <div style='margin-top:20px;color:grey;font-size:13px'>Memuat...</div>
    </div>
    """, unsafe_allow_html=True)
    time.sleep(2)
    st.session_state.show_welcome = False
    st.rerun()

hari = datetime.now().strftime("%d-%m-%Y")
saldo = 150000 + sum([x["jumlah"] if x["jenis"] == "Masuk" else -x["jumlah"] for x in st.session_state.kas])
udah_absen = any(x["nama"] == st.session_state.nama and x["tanggal"] == hari for x in st.session_state.absensi)

h1, h2 = st.columns([4, 1])
with h1:
    st.markdown(f"### 🎓 SIKELAS\n<span style='font-size:13px;color:grey'>Halo, {st.session_state.nama} 👋</span>", unsafe_allow_html=True)
with h2:
    with st.popover("⋮"):
        st.write("**Akun**")
        if st.button("🔐 Ganti Sandi", use_container_width=True):
            st.session_state.page = "sandi"; st.rerun()
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.login = False; st.session_state.page = "beranda"; st.rerun()

st.markdown(f"<div class='main-card'><p style='margin:0;font-size:12px'>{hari} | {KAMPUS_ALAMAT}</p></div>", unsafe_allow_html=True)
st.write("")

c1, c2 = st.columns(2)
if c1.button("✅ ABSEN", use_container_width=True, type="primary"):
    st.session_state.page = "absensi"; st.rerun()
if c2.button("💰 BAYAR KAS", use_container_width=True):
    st.session_state.page = "kas"; st.rerun()
c3, c4 = st.columns(2)
if c3.button("📅 JADWAL", use_container_width=True):
    st.session_state.page = "jadwal"; st.rerun()
if c4.button("🏠 BERANDA", use_container_width=True):
    st.session_state.page = "beranda"; st.rerun()

st.divider()
menu = st.session_state.page

if menu == "beranda":
    col1, col2 = st.columns(2)
    col1.metric("💰 Saldo Kas", f"Rp {saldo:,}")
    col2.metric("✅ Absen Hari Ini", f"{len([x for x in st.session_state.absensi if x['tanggal'] == hari])} / {len(NAMA)}")
    st.subheader("📢 Pengumuman")
    for p in st.session_state.pengumuman:
        st.warning(p)
    st.subheader("⚡ Absen Terakhir")
    if st.session_state.absensi:
        for a in st.session_state.absensi[-5:][::-1]:
            st.write(f"- {a['nama']} - {a['jam']}")
    else:
        st.write("Belum ada yang absen")

elif menu == "absensi":
    st.title("✅ Absen Di Sini")
    kode_input = st.text_input("Kode Absen", placeholder="Masukan Kode Absen")
    lat_q = st.query_params.get("lat", "")
    lon_q = st.query_params.get("lon", "")
    kode_q = st.query_params.get("kode", "")

    if udah_absen:
        st.success("Kamu udah absen hari ini ✅")
    else:
        # TOMBOL ABSEN = TOMBOL GPS, GAK ADA TULISAN LOKASI SAMA SEKALI
        components.html(f"""
        <button onclick="absen()" style="width:100%;padding:16px;background:#FF4B4B;color:white;border:none;border-radius:14px;font-size:16px;font-weight:700;cursor:pointer;">ABSEN DI SINI</button>
        <script>
        function absen(){{
          navigator.geolocation.getCurrentPosition(function(p){{
            let url = new URL(window.parent.location.href);
            url.searchParams.set('lat', p.coords.latitude);
            url.searchParams.set('lon', p.coords.longitude);
            url.searchParams.set('kode', document.getElementById('kode_input') ? document.getElementById('kode_input').value : '');
            window.parent.location.href = url.toString();
          }}, function(e){{
            alert('Izinkan akses dulu ya, terus pencet lagi!');
          }}, {{enableHighAccuracy:true, timeout:15000}});
        }}
        </script>
        """, height=70)

        # Kalo udah ada lat/lon + kode dari tombol di atas, langsung proses diam-diam
        if lat_q and lon_q and kode_q:
            if kode_q.strip().upper() != KODE_ABSEN_HARI_INI:
                st.error("❌ Kode Salah! Tanya ke Ketua Kelas!")
            else:
                try:
                    lat = float(lat_q); lon = float(lon_q)
                    j = jarak_km(lat, lon, KAMPUS_LAT, KAMPUS_LON)
                    if j <= 1.0:
                        jam_now = datetime.now().strftime("%H:%M")
                        st.session_state.absensi.append({"tanggal": hari, "nama": st.session_state.nama, "jam": jam_now})
                        st.markdown(f"""
                        <div style='background:#00C853;padding:20px;border-radius:16px;text-align:center;color:white'>
                            <h2 style='margin:0'>✅ Selamat Belajar!</h2>
                            <p style='margin:5px 0 0 0'>Absen Berhasil - {jam_now}<br>Kamu Di Kampus!</p>
                        </div>
                        """, unsafe_allow_html=True)
                        st.balloons()
                        time.sleep(1)
                        st.query_params.clear()
                        st.rerun()
                    else:
                        st.markdown(f"""
                        <div style='background:#FF4B4B;padding:20px;border-radius:16px;text-align:center;color:white'>
                            <h2 style='margin:0'>❌ Anda Di Luar Jangkauan!</h2>
                            <p style='margin:5px 0 0 0'>Balik ke kampus dulu!</p>
                        </div>
                        """, unsafe_allow_html=True)
                except:
                    st.error("Coba lagi!")

    st.divider()
    st.write("**Udah Absen:**")
    for a in st.session_state.absensi:
        if a["tanggal"] == hari: st.write(f"✅ {a['nama']} - {a['jam']}")
    st.write("**Belum Absen:**")
    absen_nama = [x["nama"] for x in st.session_state.absensi if x["tanggal"] == hari]
    for n in NAMA:
        if n not in absen_nama: st.write(f"❌ {n}")

elif menu == "kas":
    st.title("💰 Bayar Kas")
    st.metric("Saldo", f"Rp {saldo:,}")
    if st.button("💰 Saya Sudah Bayar Kas Rp 2.000", use_container_width=True, type="primary"):
        st.session_state.kas.append({"tanggal": hari, "nama": st.session_state.nama, "jenis": "Masuk", "jumlah": 2000, "ket": "Kas"})
        st.success("Terima Kasih Udah Bayar Kas 🙏"); st.balloons()
    st.divider()
    if st.session_state.kas: st.dataframe(pd.DataFrame(st.session_state.kas), use_container_width=True)
    else: st.write("Belum ada transaksi")

elif menu == "jadwal":
    st.title("📅 Jadwal Kuliah")
    st.subheader("KAMIS - Online / Zoom")
    st.dataframe(pd.DataFrame([
        {"Jam": "16.00 - 17.00", "Matkul": "Agama", "Dosen": "Dr. Arsyad", "Ruang": "Gabungan / Zoom"},
        {"Jam": "17.00 - 18.10", "Matkul": "Pancasila", "Dosen": "Chikal Akmal Fauzi, S.Sos.", "Ruang": "Gabungan / Zoom"},
        {"Jam": "18.30 - 19.30", "Matkul": "Kreativitas, Inovasi, dan Design Thinking", "Dosen": "Rizki Riyanto, M.Pd.", "Ruang": "Gabungan / Zoom"},
        {"Jam": "19.40 - 20.40", "Matkul": "Pengembangan Karakter, Soft Skill Wirausaha dan Etika Profesi", "Dosen": "Yusfitriadi, M.Pd.", "Ruang": "Gabungan / Zoom"},
    ]), use_container_width=True, hide_index=True)
    st.subheader("SABTU - Offline di Kampus")
    st.dataframe(pd.DataFrame([
        {"Jam": "08.00 - 09.00", "Matkul": "Dasar-Dasar Pemrograman", "Dosen": "Niko Sasvito, M.Kom.", "Ruang": "RUANG 4"},
        {"Jam": "09.10 - 10.10", "Matkul": "Dasar Sistem Informasi", "Dosen": "Agus Sulistia, S.Kom., M.Kom.", "Ruang": "RUANG 4"},
        {"Jam": "10.20 - 11.20", "Matkul": "Literasi Digital & AI Dasar", "Dosen": "Yusfitriadi, M.Pd.", "Ruang": "RUANG 4"},
        {"Jam": "11.30 - 12.30", "Matkul": "Matematika Diskret", "Dosen": "Mustopa, M.Mat.", "Ruang": "RUANG 4"},
    ]), use_container_width=True, hide_index=True)

elif menu == "sandi":
    st.title("🔐 Ganti Sandi")
    lama = st.text_input("Sandi Lama", type="password")
    baru = st.text_input("Sandi Baru", type="password")
    baru2 = st.text_input("Ulangi Sandi Baru", type="password")
    if st.button("Simpan", use_container_width=True, type="primary"):
        if st.session_state.USERS[st.session_state.nama] != lama: st.error("Sandi lama salah!")
        elif baru != baru2: st.error("Sandi baru gak sama!")
        else: st.session_state.USERS[st.session_state.nama] = baru; st.success("Sandi berhasil diganti!")
