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
    st.markdown("<style>.stApp{background:#0F0F0F;color:white;} [data-testid='stHeader']{display:none;}</style>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center;padding-top:70px;'><div style='font-size:80px;'>🎓</div><h1 style='margin:0;color:white;'>SIKELAS</h1><p style='color:#00C6FF;'>Sistem Informasi Kelas</p><p style='color:grey;font-size:12px;'>Kelompok 5 - ITB Vinus Bogor</p></div>", unsafe_allow_html=True)
    nama=st.text_input("Nama",placeholder="Masukan Nama"); sandi=st.text_input("Sandi",placeholder="Masukan Sandi",type="password")
    if st.button("MASUK",use_container_width=True,type="primary"):
        if nama.strip().upper() in st.session_state.USERS and st.session_state.USERS[nama.strip().upper()]==sandi:
            st.session_state.login=True; st.session_state.nama=nama.strip().upper(); st.session_state.show_welcome=True; st.rerun()
        else: st.error("Nama / Sandi salah!")
    st.stop()

if st.session_state.show_welcome:
    st.markdown(f"<div style='text-align:center;padding-top:110px;'><div style='font-size:80px;'>🎓</div><div style='color:grey;'>Selamat Datang,</div><div style='font-size:26px;font-weight:bold;color:white;'>{st.session_state.nama}!</div><div style='color:#00C6FF;'>SIKELAS Kelompok 5</div></div>", unsafe_allow_html=True)
    time.sleep(2); st.session_state.show_welcome=False; st.rerun()

st.markdown("""
<style>
.stApp{background:#0F0F0F !important;color:white !important;}
[data-testid="stHeader"]{display:none !important;}
[data-testid="stHorizontalBlock"]{flex-wrap:nowrap !important;gap:10px !important;}
[data-testid="stHorizontalBlock"]>div{flex:1 !important;min-width:0 !important;}
.block-container{padding-left:16px !important;padding-right:16px !important;padding-top:12px !important;padding-bottom:110px !important;}
h1,h2,h3,p,div,span{color:white !important;}
div[data-testid="stButton"] > button{height:120px !important;border-radius:20px !important;font-weight:bold !important;white-space:pre-line !important;font-size:16px !important;}
</style>
""", unsafe_allow_html=True)

hari=datetime.now().strftime("%d-%m-%Y")
saldo=150000+sum([x["jumlah"] if x["jenis"]=="Masuk" else -x["jumlah"] for x in st.session_state.kas])
udah_absen=any(x["nama"]==st.session_state.nama and x["tanggal"]==hari for x in st.session_state.absensi)
menu=st.session_state.page

# LOGO + HALO + TANGGAL - SELALU ADA DI ATAS
st.markdown("""
<div style="display:flex;align-items:center;gap:12px;padding-left:4px;padding-top:6px;">
  <div style="font-size:52px;line-height:1;">🎓</div>
  <div><div style="font-size:32px;font-weight:900;line-height:1;white-space:nowrap;color:white;">SIKELAS</div><div style="color:#AAA;font-size:14px;">Sistem Informasi Kelas</div></div>
</div>
""", unsafe_allow_html=True)
st.write("")
st.markdown(f"""<div style="background:#2A2A2A;padding:14px 16px;border-radius:16px;border:1px solid #444;display:flex;justify-content:space-between;align-items:center;"><b style="color:white;">Halo, {st.session_state.nama} 👋</b><span style="font-size:28px;">👤</span></div>""", unsafe_allow_html=True)
st.write("")
st.markdown(f"<div style='background:linear-gradient(135deg,#1E90FF,#00C6FF);padding:14px;border-radius:16px;color:white;font-size:13px;'>📅 {hari} | {KAMPUS_ALAMAT}</div>", unsafe_allow_html=True)
st.write("")

# KALO DI BERANDA, MUNCULIN KOTAK 2x2 + AKTIVITAS
# KALO KLIK YANG LAIN, LANGSUNG BUKA HALAMANNYA DOANG! GAK ADA KOTAK LAGI! GAK USAH GESER!
if menu=="beranda":
    with st.container():
        c1,c2=st.columns(2)
        with c1:
            if st.button("📋\nABSEN\nPresensi",use_container_width=True,key="a1"): st.session_state.page="absensi"; st.rerun()
        with c2:
            if st.button("💰\nBAYAR KAS\nIuran Kelas",use_container_width=True,key="a2"): st.session_state.page="kas"; st.rerun()
        c3,c4=st.columns(2)
        with c3:
            if st.button("📅\nJADWAL\nPelajaran",use_container_width=True,key="a3"): st.session_state.page="jadwal"; st.rerun()
        with c4:
            if st.button("🏠\nBERANDA\nUtama",use_container_width=True,key="a4"): st.session_state.page="beranda"; st.rerun()
    st.markdown("""
    <style>
    div[data-testid="stVerticalBlock"] > div:nth-child(4) [data-testid="stHorizontalBlock"] > div:nth-child(1) button{background:#E53935 !important;color:white !important;border:none !important;}
    div[data-testid="stVerticalBlock"] > div:nth-child(4) [data-testid="stHorizontalBlock"] > div:nth-child(2) button{background:#FFB300 !important;color:#222 !important;border:none !important;}
    div[data-testid="stVerticalBlock"] > div:nth-child(5) [data-testid="stHorizontalBlock"] > div:nth-child(1) button{background:#7C4DFF !important;color:white !important;border:none !important;}
    div[data-testid="stVerticalBlock"] > div:nth-child(5) [data-testid="stHorizontalBlock"] > div:nth-child(2) button{background:#34495E !important;color:white !important;border:1px solid #555 !important;}
    </style>
    """, unsafe_allow_html=True)
    st.write("")
    st.markdown("### Aktivitas Kelas")
    col1,col2=st.columns(2); col1.metric("💰 Saldo Kas",f"Rp {saldo:,}"); col2.metric("✅ Absen Hari Ini",f"{len([x for x in st.session_state.absensi if x['tanggal']==hari])} / {len(NAMA)}")
    st.subheader("📢 Pengumuman")
    for p in st.session_state.pengumuman: st.warning(p)
    st.subheader("⚡ Absen Terakhir")
    if st.session_state.absensi:
        for a in st.session_state.absensi[-5:][::-1]: st.write(f"- {a['nama']} - {a['jam']}")
    else: st.write("Belum ada yang absen")

elif menu=="absensi":
    # LANGSUNG BUKA HALAMAN ABSEN DI ATAS! GAK USAH GESER!
    if st.button("⬅️ Kembali ke Beranda",use_container_width=True): st.session_state.page="beranda"; st.rerun()
    st.title("✅ Absen Di Sini"); kode_input=st.text_input("Kode Absen",placeholder="Masukan Kode Absen"); loc=streamlit_geolocation()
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
    if st.button("⬅️ Kembali ke Beranda",use_container_width=True): st.session_state.page="beranda"; st.rerun()
    st.title("💰 Bayar Kas"); st.metric("Saldo",f"Rp {saldo:,}")
    if st.button("💰 Saya Sudah Bayar Kas Rp 2.000",use_container_width=True,type="primary"):
        st.session_state.kas.append({"tanggal":hari,"nama":st.session_state.nama,"jenis":"Masuk","jumlah":2000,"ket":"Kas"}); st.success("Terima Kasih Udah Bayar Kas 🙏"); st.balloons()
    st.divider()
    if st.session_state.kas: st.dataframe(pd.DataFrame(st.session_state.kas),use_container_width=True)
    else: st.write("Belum ada transaksi")

elif menu=="jadwal":
    if st.button("⬅️ Kembali ke Beranda",use_container_width=True): st.session_state.page="beranda"; st.rerun()
    st.title("📅 Jadwal Kuliah"); st.subheader("KAMIS - Online / Zoom")
    st.dataframe(pd.DataFrame([{"Jam":"16.00 - 17.00","Matkul":"Agama","Dosen":"Dr. Arsyad","Ruang":"Gabungan / Zoom"},{"Jam":"17.00 - 18.10","Matkul":"Pancasila","Dosen":"Chikal Akmal Fauzi, S.Sos.","Ruang":"Gabungan / Zoom"},{"Jam":"18.30 - 19.30","Matkul":"Kreativitas, Inovasi, dan Design Thinking","Dosen":"Rizki Riyanto, M.Pd.","Ruang":"Gabungan / Zoom"},{"Jam":"19.40 - 20.40","Matkul":"Pengembangan Karakter, Soft Skill Wirausaha dan Etika Profesi","Dosen":"Yusfitriadi, M.Pd.","Ruang":"Gabungan / Zoom"}]),use_container_width=True,hide_index=True)
    st.subheader("SABTU - Offline di Kampus")
    st.dataframe(pd.DataFrame([{"Jam":"08.00 - 09.00","Matkul":"Dasar-Dasar Pemrograman","Dosen":"Niko Sasvito, M.Kom.","Ruang":"RUANG 4"},{"Jam":"09.10 - 10.10","Matkul":"Dasar Sistem Informasi","Dosen":"Agus Sulistia, S.Kom., M.Kom.","Ruang":"RUANG 4"},{"Jam":"10.20 - 11.20","Matkul":"Literasi Digital & AI Dasar","Dosen":"Yusfitriadi, M.Pd.","Ruang":"RUANG 4"},{"Jam":"11.30 - 12.30","Matkul":"Matematika Diskret","Dosen":"Mustopa, M.Mat.","Ruang":"RUANG 4"}]),use_container_width=True,hide_index=True)

elif menu=="sandi":
    if st.button("⬅️ Kembali ke Beranda",use_container_width=True): st.session_state.page="beranda"; st.rerun()
    st.title("👤 Profil"); st.write(f"Nama: **{st.session_state.nama}**")
    lama=st.text_input("Sandi Lama",type="password"); baru=st.text_input("Sandi Baru",type="password"); baru2=st.text_input("Ulangi Sandi Baru",type="password")
    if st.button("Simpan",use_container_width=True,type="primary"):
        if st.session_state.USERS[st.session_state.nama]!=lama: st.error("Sandi lama salah!")
        elif baru!=baru2: st.error("Sandi baru gak sama!")
        else: st.session_state.USERS[st.session_state.nama]=baru; st.success("Sandi berhasil diganti!")
    if st.button("🚪 Logout",use_container_width=True): st.session_state.login=False; st.session_state.page="beranda"; st.rerun()

# BAWAH - TETEP ADA BUAT PINDAH-PINDAH
with st.container():
    st.divider()
    b1,b2,b3,b4,b5=st.columns(5)
    if b1.button("🏠"): st.session_state.page="beranda"; st.rerun()
    if b2.button("📋"): st.session_state.page="absensi"; st.rerun()
    if b3.button("💰"): st.session_state.page="kas"; st.rerun()
    if b4.button("📅"): st.session_state.page="jadwal"; st.rerun()
    if b5.button("👤"): st.session_state.page="sandi"; st.rerun()
    st.caption("Beranda | Absen | Kas | Jadwal | Profil")
