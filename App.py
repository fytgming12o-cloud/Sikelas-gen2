import streamlit as st
import pandas as pd
import math
from datetime import datetime
import streamlit.components.v1 as components

st.set_page_config(page_title="SIKELAS Kelompok 5", page_icon="🎓")

KAMPUS_LAT = -6.576012
KAMPUS_LON = 106.650609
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

if not st.session_state.login:
    st.markdown("<h1 style='text-align:center'>🎓 SIKELAS</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center'>Kelompok 5 - Sistem Informasi</p>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center;font-size:12px'>{KAMPUS_ALAMAT}</p>", unsafe_allow_html=True)
    nama = st.text_input("Nama", placeholder="Masukan Nama")
    sandi = st.text_input("Sandi", placeholder="Masukan Sandi", type="password")
    if st.button("MASUK", use_container_width=True, type="primary"):
        if nama.strip().upper() in st.session_state.USERS and st.session_state.USERS[nama.strip().upper()] == sandi:
            st.session_state.login = True
            st.session_state.nama = nama.strip().upper()
            st.rerun()
        else:
            st.error("Nama / Sandi salah!")
    st.stop()

st.sidebar.title("SIKELAS")
st.sidebar.write(f"Halo, {st.session_state.nama}")
menu = st.sidebar.selectbox("Menu", ["🏠 Beranda", "✅ Absensi", "💰 Kas", "📅 Jadwal", "🔐 Ganti Sandi"])
if st.sidebar.button("Logout"):
    st.session_state.login = False
    st.rerun()

hari = datetime.now().strftime("%d-%m-%Y")
saldo = 150000 + sum([x["jumlah"] if x["jenis"] == "Masuk" else -x["jumlah"] for x in st.session_state.kas])
udah_absen = any(x["nama"] == st.session_state.nama and x["tanggal"] == hari for x in st.session_state.absensi)

if menu == "🏠 Beranda":
    st.title(f"Halo, {st.session_state.nama} 👋")
    c1, c2, c3 = st.columns(3)
    c1.metric("💰 Saldo Kas", f"Rp {saldo:,}")
    c2.metric("✅ Absen Hari Ini", f"{len([x for x in st.session_state.absensi if x['tanggal'] == hari])} / {len(NAMA)}")
    c3.metric("📅 Hari Ini", "2 Matkul")
    st.divider()
    st.subheader("📢 Pengumuman")
    for p in st.session_state.pengumuman:
        st.warning(p)
    st.subheader("⚡ Absen Terakhir")
    for a in st.session_state.absensi[-5:][::-1]:
        st.write(f"- {a['nama']} - {a['jam']}")

elif menu == "✅ Absensi":
    st.title("✅ Absensi + GPS + QRIS")
    kode_hari_ini = "ABSEN-" + hari
    link_qr = "https://sikelas-gen2.streamlit.app/?kode=" + kode_hari_ini
    st.subheader("📷 Scan QRIS Buat Langsung Absen")
    st.write("Kode hari ini: " + kode_hari_ini)
    st.image(f"https://api.qrserver.com/v1/create-qr-code/?size=250x250&data={link_qr}", width=250, caption="SCAN QRIS = LANGSUNG ABSEN")
    st.divider()
    st.subheader("📍 Cek Lokasi Kamu - GPS HP Otomatis")
    st.write("Harus ada di Kampus B ITB Vinus Bogor")
    st.caption(KAMPUS_ALAMAT)
    lat_q = st.query_params.get("lat", "")
    lon_q = st.query_params.get("lon", "")
    di_kampus = False
    if not lat_q or not lon_q:
        components.html("""
        <script>
        navigator.geolocation.getCurrentPosition((p)=>{
            const lat = p.coords.latitude;
            const lon = p.coords.longitude;
            const url = new URL(window.parent.location.href);
            url.searchParams.set('lat', lat);
            url.searchParams.set('lon', lon);
            window.parent.location.href = url.toString();
        });
        </script>
        <p>📍 Lagi ngambil GPS HP lu...</p>
        """, height=60)
        st.warning("Klik Allow / Izinkan Lokasi di HP lu dulu, terus tunggu bentar!")
        if st.button("🔄 Cek Lokasi Lagi"):
            st.rerun()
    else:
        try:
            lat = float(lat_q); lon = float(lon_q)
            j = jarak_km(lat, lon, KAMPUS_LAT, KAMPUS_LON)
            st.write(f"Lokasi kamu: {lat:.5f}, {lon:.5f}")
            st.write(f"Jarak ke kampus: {j*1000:.0f} meter")
            if j <= 0.5:
                st.success("✅ Kamu di kampus! Bisa absen.")
                di_kampus = True
            else:
                st.error(f"❌ Kamu di luar kampus! Jarak kamu {j*1000:.0f} meter.")
        except:
            st.error("Gagal baca GPS, refresh lagi!")
    st.divider()
    if udah_absen:
        st.success("Kamu udah absen hari ini ✅")
    elif not di_kampus:
        st.button("ABSEN SEKARANG - TERKUNCI 🔒", disabled=True, use_container_width=True)
        st.caption("Aktifin GPS + ada di kampus
