import streamlit as st
import pandas as pd
import math
from datetime import datetime
from streamlit_js_eval import streamlit_js_eval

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
    link_qr = "https://sikelas.streamlit.app/?kode=" + kode_hari_ini
    st.subheader("📷 Scan QRIS Buat Langsung Absen")
    st.write("Kode hari ini: " + kode_hari_ini)
    import qrcode
    from io import BytesIO
    qr = qrcode.make(link_qr)
    buf = BytesIO()
    qr.save(buf, format="PNG")
    st.image(buf.getvalue(), width=250, caption="SCAN QRIS = LANGSUNG ABSEN")
    st.divider()
    st.subheader("📍 Cek Lokasi Kamu")
    st.write("Harus ada di Kampus B ITB Vinus Bogor")
    st.caption(KAMPUS_ALAMAT)
    loc = streamlit_js_eval(js_expressions="navigator.geolocation.getCurrentPosition((p)=>{return {latitude: p.coords.latitude, longitude: p.coords.longitude}})", key="gps")
    di_kampus = False
    if loc and isinstance(loc, dict) and loc.get("latitude"):
        lat = loc["latitude"]; lon = loc["longitude"]
        j = jarak_km(lat, lon, KAMPUS_LAT, KAMPUS_LON)
        st.write(f"Lokasi kamu: {lat:.5f}, {lon:.5f}")
        st.write(f"Jarak ke kampus: {j*1000:.0f} meter")
        if j <= 0.5:
            st.success("✅ Kamu di kampus! Bisa absen.")
            di_kampus = True
        else:
            st.error(f"❌ Kamu di luar kampus! Jarak kamu {j*1000:.0f} meter.")
    else:
        st.warning("Klik Allow / Izinkan Lokasi di HP lu dulu, terus refresh.")
        if st.button("🔄 Cek Lokasi Lagi"):
            st.rerun()
    st.divider()
    kode_dari_qr = st.query_params.get("kode", "")
    if kode_dari_qr == kode_hari_ini and di_kampus and not udah_absen:
        st.session_state.absensi.append({"tanggal": hari, "nama": st.session_state.nama, "jam": datetime.now().strftime("%H:%M")})
        st.success("Absen otomatis dari QRIS + GPS berhasil! ✅")
        st.rerun()
    if udah_absen:
        st.success("Kamu udah absen hari ini ✅")
    elif not di_kampus:
        st.button("ABSEN SEKARANG - TERKUNCI 🔒", disabled=True, use_container_width=True)
        st.caption("Aktifin GPS + ada di kampus dulu baru kebuka")
    else:
        if st.button("ABSEN SEKARANG", use_container_width=True, type="primary"):
            st.session_state.absensi.append({"tanggal": hari, "nama": st.session_state.nama, "jam": datetime.now().strftime("%H:%M")})
            st.rerun()
    st.divider()
    st.write("**Udah Absen:**")
    for a in st.session_state.absensi:
        if a["tanggal"] == hari:
            st.write(f"✅ {a['nama']} - {a['jam']}")
    st.write("**Belum Absen:**")
    absen_nama = [x["nama"] for x in st.session_state.absensi if x["tanggal"] == hari]
    for n in NAMA:
        if n not in absen_nama:
            st.write(f"❌ {n}")

elif menu == "💰 Kas":
    st.title("💰 Kas")
    st.metric("Saldo", f"Rp {saldo:,}")
    st.subheader("📱 Bayar Pake QRIS (Simulasi)")
    st.markdown("<div style='border:2px dashed black;padding:20px;text-align:center'><h2>QRIS SIKELAS</h2><b>Rp 2.000 - Kas Kelompok 5</b></div>", unsafe_allow_html=True)
    if st.button("Saya Sudah Bayar", use_container_width=True, type="primary"):
        st.session_state.kas.append({"tanggal": hari, "nama": st.session_state.nama, "jenis": "Masuk", "jumlah": 2000, "ket": "QRIS"})
        st.success("Terima Kasih Udah Bayar Kas 🙏")
        st.balloons()
    st.divider()
    st.write("**Riwayat Kas:**")
    if st.session_state.kas:
        st.dataframe(pd.DataFrame(st.session_state.kas), use_container_width=True)
    else:
        st.write("Belum ada transaksi")

elif menu == "📅 Jadwal":
    st.title("📅 Jadwal Kuliah")
    st.caption(KAMPUS_ALAMAT)
    jadwal = [{"Hari": "Senin", "Jam": "08.00-10.00", "Matkul": "Pemrograman", "Dosen": "Pak Budi", "Ruang": "D-101"},{"Hari": "Selasa", "Jam": "08.00-10.00", "Matkul": "Basis Data", "Dosen": "Bu Sinta", "Ruang": "D-102"},{"Hari": "Rabu", "Jam": "08.00-10.00", "Matkul": "Sistem Informasi", "Dosen": "Pak Andi", "Ruang": "D-101"},{"Hari": "Kamis", "Jam": "08.00-10.00", "Matkul": "Pemrograman Web", "Dosen": "Bu Rina", "Ruang": "Lab 2"},{"Hari": "Jumat", "Jam": "08.00-10.00", "Matkul": "Kewirausahaan", "Dosen": "Bu Ani", "Ruang": "D-103"}]
    st.dataframe(pd.DataFrame(jadwal), use_container_width=True)

elif menu == "🔐 Ganti Sandi":
    st.title("🔐 Ganti Sandi")
    lama = st.text_input("Sandi Lama", type="password")
    baru = st.text_input("Sandi Baru", type="password")
    baru2 = st.text_input("Ulangi Sandi Baru", type="password")
    if st.button("Simpan", use_container_width=True, type="primary"):
        if st.session_state.USERS[st.session_state.nama] != lama:
            st.error("Sandi lama salah!")
        elif baru != baru2:
            st.error("Sandi baru gak sama!")
        else:
            st.session_state.USERS[st.session_state.nama] = baru
            st.success("Sandi berhasil diganti!")
