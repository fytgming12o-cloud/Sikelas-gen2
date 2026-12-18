import streamlit as st
import pandas as pd
import math, time
from datetime import datetime
from streamlit_geolocation import streamlit_geolocation

KODE_ABSEN_HARI_INI = "KELAS5"
st.set_page_config(page_title="SIKELAS", page_icon="🎓", layout="centered")

KAMPUS_LAT=-6.575883; KAMPUS_LON=106.650615; KAMPUS_ALAMAT="Jl. Raya Leuwiliang-Cibungbulang, Cemplang, Cibungbulang, Bogor 16630"
def jarak_km(lat1,lon1,lat2,lon2):
    R=6371; dlat=math.radians(lat2-lat1); dlon=math.radians(lon2-lon1)
    a=math.sin(dlat/2)**2+math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    return R*2*math.asin(math.sqrt(a))

NAMA=["ANDIKA RAMDONI","FITRA RAMDAN","GIRI SETIAWAN","HILYAH MASROFAH","ICA ZAHIRA FADLIKA","JAELANI","LAILA ZAHRA","MUHAMAD FAISAL AKBAR","MUHAMAD SYAHDAN MUZAQI","PUTRI ESA","RASYID SIDIQ","SATRIA ALFARIZA","SITI ZAHROTUNNAJIAH"]
if "USERS" not in st.session_state: st.session_state.USERS={n:"12345" for n in NAMA}
if "login" not in st.session_state: st.session_state.login=False; st.session_state.nama=""; st.session_state.absensi=[]; st.session_state.kas=[]; st.session_state.pengumuman=["Selamat datang di SIKELAS Kelompok 5!"]; st.session_state.show_welcome=False
if "page" not in st.session_state: st.session_state.page="beranda"

if not st.session_state.login:
    st.markdown("<div style='text-align:center;padding-top:60px;'><div style='font-size:70px;'>🎓</div><h1 style='margin:0;font-size:32px;'>SIKELAS</h1><p style='color:#00C6FF;font-size:14px;'>Sistem Informasi Kelas</p><p style='color:grey;font-size:12px;'>Kelompok 5 - ITB Vinus Bogor</p></div>", unsafe_allow_html=True)
    nama=st.text_input("Nama",placeholder="Masukan Nama"); sandi=st.text_input("Sandi",placeholder="Masukan Sandi",type="password")
    if st.button("MASUK",use_container_width=True,type="primary"):
        if nama.strip().upper() in st.session_state.USERS and st.session_state.USERS[nama.strip().upper()]==sandi:
            st.session_state.login=True; st.session_state.nama=nama.strip().upper(); st.session_state.show_welcome=True; st.rerun()
        else: st.error("Nama / Sandi salah!")
    st.stop()

if st.session_state.show_welcome:
    st.markdown(f"<div style='text-align:center;padding-top:100px;'><div style='font-size:70px;'>🎓</div><div style='color:grey;font-size:14px;'>Selamat Datang,</div><div style='font-size:24px;font-weight:bold;'>{st.session_state.nama}!</div><div style='color:#00C6FF;font-size:14px;'>SIKELAS Kelompok 5</div></div>", unsafe_allow_html=True)
    time.sleep(2); st.session_state.show_welcome=False; st.rerun()

st.markdown("""
<style>
[data-testid="stHeader"]{display:none !important;}
[data-testid="stHorizontalBlock"]{flex-wrap:nowrap !important;gap:10px !important;}
[data-testid="stHorizontalBlock"]>div{flex:1 !important;min-width:0 !important;}
.block-container{padding-left:16px !important;padding-right:16px !important;padding-top:12px !important;}
div[data-testid="stButton"] > button{background:#111 !important;color:white !important;border:1px solid #444 !important;border-radius:12px !important;font-size:16px !important;height:auto !important;padding:10px !important;}
div[data-testid="stButton"] > button p{font-size:16px !important;}
div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] > button{height:110px !important;}
div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] > button p{font-size:55px !important;line-height:1 !important;}
/* TITIK 3 KEPOJOKIN + KECIL AJA + BISA DI KLIK! KAYAK GOOGLE! */
div[data-testid="stHorizontalBlock"]:first-of-type{margin-bottom:-10px !important;}
div[data-testid="stHorizontalBlock"]:first-of-type > div:last-child{display:flex !important;justify-content:flex-end !important;align-items:flex-start !important;}
div[data-testid="stHorizontalBlock"]:first-of-type div[data-testid="stButton"]{width:32px !important;margin-left:auto !important;}
div[data-testid="stHorizontalBlock"]:first-of-type div[data-testid="stButton"] > button{background:transparent !important;border:none !important;box-shadow:none !important;height:32px !important;width:32px !important;padding:0px !important;min-width:32px !important;}
div[data-testid="stHorizontalBlock"]:first-of-type div[data-testid="stButton"] > button p{font-size:22px !important;font-weight:bold !important;color:#111 !important;line-height:1 !important;}
</style>
""", unsafe_allow_html=True)

hari=datetime.now().strftime("%d-%m-%Y")
saldo=150000+sum([x["jumlah"] if x["jenis"]=="Masuk" else -x["jumlah"] for x in st.session_state.kas])
udah_absen=any(x["nama"]==st.session_state.nama and x["tanggal"]==hari for x in st.session_state.absensi)
menu=st.session_state.page

# HEADER: 5:1 BIAR TITIK 3 NEMPEL POJOK KANAN!
h1,h2=st.columns([5,1])
with h1:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;">
      <div style="font-size:44px;line-height:1;">🎓</div>
      <div><div style="font-size:28px;font-weight:800;line-height:1;">SIKELAS</div><div style="color:grey;font-size:13px;">Sistem Informasi Kelas</div></div>
    </div>
    """, unsafe_allow_html=True)
with h2:
    if st.button("⋮",key="setting_top"): st.session_state.page="pengaturan"; st.rerun()
st.write("")
st.markdown(f"""<div style="background:#2A2A2A;padding:12px 14px;border-radius:14px;display:flex;justify-content:space-between;align-items:center;"><b style="color:white;font-size:15px;">Halo, {st.session_state.nama} 👋</b><span style="font-size:26px;">👤</span></div>""", unsafe_allow_html=True)
st.write("")
st.markdown(f"<div style='background:#1E90FF;padding:12px;border-radius:14px;color:white;font-size:13px;'>📅 {hari} | {KAMPUS_ALAMAT}</div>", unsafe_allow_html=True)
st.write("")

if menu=="beranda":
    c1,c2=st.columns(2)
    with c1:
        if st.button("📋",use_container_width=True,key="a1"): st.session_state.page="absensi"; st.rerun()
        st.markdown("<div style='text-align:center;'><b style='font-size:13px;'>ABSEN</b><br><span style='font-size:11px;color:grey;'>Presensi</span></div>", unsafe_allow_html=True)
    with c2:
        if st.button("💰",use_container_width=True,key="a2"): st.session_state.page="kas"; st.rerun()
        st.markdown("<div style='text-align:center;'><b style='font-size:13px;'>BAYAR KAS</b><br><span style='font-size:11px;color:grey;'>Iuran Kelas</span></div>", unsafe_allow_html=True)
    c3,c4=st.columns(2)
    with c3:
        if st.button("📅",use_container_width=True,key="a3"): st.session_state.page="jadwal"; st.rerun()
        st.markdown("<div style='text-align:center;'><b style='font-size:13px;'>JADWAL</b><br><span style='font-size:11px;color:grey;'>Pelajaran</span></div>", unsafe_allow_html=True)
    with c4:
        if st.button("🏠",use_container_width=True,key="a4"): st.session_state.page="beranda"; st.rerun()
        st.markdown("<div style='text-align:center;'><b style='font-size:13px;'>BERANDA</b><br><span style='font-size:11px;color:grey;'>Utama</span></div>", unsafe_allow_html=True)
    st.write("")
    st.markdown("<div style='font-size:20px;font-weight:bold;margin-bottom:8px;'>Aktivitas Kelas</div>", unsafe_allow_html=True)
    col1,col2=st.columns(2); col1.metric("💰 Saldo Kas",f"Rp {saldo:,}"); col2.metric("✅ Absen Hari Ini",f"{len([x for x in st.session_state.absensi if x['tanggal']==hari])} / {len(NAMA)}")
    st.markdown("<div style='font-size:18px;font-weight:bold;margin:12px 0 6px;'>📢 Pengumuman</div>", unsafe_allow_html=True)
    for p in st.session_state.pengumuman: st.warning(p)
    st.markdown("<div style='font-size:18px;font-weight:bold;margin:12px 0 6px;'>⚡ Absen Terakhir</div>", unsafe_allow_html=True)
    if st.session_state.absensi:
        for a in st.session_state.absensi[-5:][::-1]: st.write(f"- {a['nama']} - {a['jam']}")
    else: st.write("Belum ada yang absen")

elif menu=="absensi":
    if st.button("⬅️ Kembali",use_container_width=True): st.session_state.page="beranda"; st.rerun()
    st.markdown("<div style='font-size:22px;font-weight:bold;'>✅ Absen Di Sini</div>", unsafe_allow_html=True)
    kode_input=st.text_input("Kode Absen",placeholder="Masukan Kode Absen"); loc=streamlit_geolocation()
    if udah_absen: st.success("Kamu udah absen hari ini ✅")
    else:
        if st.button("ABSEN DI SINI",use_container_width=True,type="primary"):
            if kode_input.strip().upper()!=KODE_ABSEN_HARI_INI: st.error("❌ Kode Salah! Tanya ke Ketua Kelas!")
            elif not loc or not loc.get("latitude"): st.error("Coba pencet lagi, izinkan dulu ya!")
            else:
                lat=float(loc["latitude"]); lon=float(loc["longitude"]); j=jarak_km(lat,lon,KAMPUS_LAT,KAMPUS_LON)
                if j<=1.0:
                    jam_now=datetime.now().strftime("%H:%M"); st.session_state.absensi.append({"tanggal":hari,"nama":st.session_state.nama,"jam":jam_now}); st.success(f"✅ Selamat Belajar! Absen Berhasil - {jam_now}"); st.balloons(); time.sleep(1); st.rerun()
                else: st.error("❌ Anda Di Luar Jangkauan! Balik ke kampus dulu!")
    st.divider(); st.write("**Udah Absen:**")
    for a in st.session_state.absensi:
        if a["tanggal"]==hari: st.write(f"✅ {a['nama']} - {a['jam']}")
    st.write("**Belum Absen:**"); an=[x["nama"] for x in st.session_state.absensi if x["tanggal"]==hari]
    for n in NAMA:
        if n not in an: st.write(f"❌ {n}")
elif menu=="kas":
    if st.button("⬅️ Kembali",use_container_width=True): st.session_state.page="beranda"; st.rerun()
    st.markdown("<div style='font-size:22px;font-weight:bold;'>💰 Bayar Kas</div>", unsafe_allow_html=True)
    st.metric("Saldo",f"Rp {saldo:,}")
    if st.button("💰 Saya Sudah Bayar Kas Rp 2.000",use_container_width=True,type="primary"):
        st.session_state.kas.append({"tanggal":hari,"nama":st.session_state.nama,"jenis":"Masuk","jumlah":2000,"ket":"Kas"}); st.success("Terima Kasih Udah Bayar Kas 🙏"); st.balloons()
    st.divider()
    if st.session_state.kas: st.dataframe(pd.DataFrame(st.session_state.kas),use_container_width=True)
    else: st.write("Belum ada transaksi")
elif menu=="jadwal":
    if st.button("⬅️ Kembali",use_container_width=True): st.session_state.page="beranda"; st.rerun()
    st.markdown("<div style='font-size:22px;font-weight:bold;'>📅 Jadwal Kuliah</div>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:16px;font-weight:bold;margin:10px 0 6px;'>KAMIS - Online / Zoom</div>", unsafe_allow_html=True)
    st.dataframe(pd.DataFrame([{"Jam":"16.00 - 17.00","Matkul":"Agama","Dosen":"Dr. Arsyad","Ruang":"Gabungan / Zoom"},{"Jam":"17.00 - 18.10","Matkul":"Pancasila","Dosen":"Chikal Akmal Fauzi, S.Sos.","Ruang":"Gabungan / Zoom"},{"Jam":"18.30 - 19.30","Matkul":"Kreativitas, Inovasi, dan Design Thinking","Dosen":"Rizki Riyanto, M.Pd.","Ruang":"Gabungan / Zoom"},{"Jam":"19.40 - 20.40","Matkul":"Pengembangan Karakter, Soft Skill Wirausaha dan Etika Profesi","Dosen":"Yusfitriadi, M.Pd.","Ruang":"Gabungan / Zoom"}]),use_container_width=True,hide_index=True)
    st.markdown("<div style='font-size:16px;font-weight:bold;margin:10px 0 6px;'>SABTU - Offline di Kampus</div>", unsafe_allow_html=True)
    st.dataframe(pd.DataFrame([{"Jam":"08.00 - 09.00","Matkul":"Dasar-Dasar Pemrograman","Dosen":"Niko Sasvito, M.Kom.","Ruang":"RUANG 4"},{"Jam":"09.10 - 10.10","Matkul":"Dasar Sistem Informasi","Dosen":"Agus Sulistia, S.Kom., M.Kom.","Ruang":"RUANG 4"},{"Jam":"10.20 - 11.20","Matkul":"Literasi Digital & AI Dasar","Dosen":"Yusfitriadi, M.Pd.","Ruang":"RUANG 4"},{"Jam":"11.30 - 12.30","Matkul":"Matematika Diskret","Dosen":"Mustopa, M.Mat.","Ruang":"RUANG 4"}]),use_container_width=True,hide_index=True)
elif menu=="pengaturan":
    if st.button("⬅️ Kembali",use_container_width=True): st.session_state.page="beranda"; st.rerun()
    st.markdown("<div style='font-size:22px;font-weight:bold;'>⋮ Pengaturan</div>", unsafe_allow_html=True)
    st.write(f"Nama: **{st.session_state.nama}**")
    st.divider()
    st.markdown("<div style='font-size:16px;font-weight:bold;'>🔑 Ganti Sandi</div>", unsafe_allow_html=True)
    lama=st.text_input("Sandi Lama",type="password"); baru=st.text_input("Sandi Baru",type="password"); baru2=st.text_input("Ulangi Sandi Baru",type="password")
    if st.button("Simpan Sandi Baru",use_container_width=True,type="primary"):
        if st.session_state.USERS[st.session_state.nama]!=lama: st.error("Sandi lama salah!")
        elif baru!=baru2: st.error("Sandi baru gak sama!")
        else: st.session_state.USERS[st.session_state.nama]=baru; st.success("Sandi berhasil diganti!")
    st.divider()
    st.markdown("<div style='font-size:16px;font-weight:bold;'>🚪 Keluar</div>", unsafe_allow_html=True)
    if st.button("🚪 Logout",use_container_width=True): st.session_state.login=False; st.session_state.page="beranda"; st.rerun()
