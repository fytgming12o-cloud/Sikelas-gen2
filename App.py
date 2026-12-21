import base64
import math
import time
from datetime import datetime
import pandas as pd
import streamlit as st
import requests

try:
    from streamlit_geolocation import streamlit_geolocation
except ImportError:
    def streamlit_geolocation():
        return None

SHEET_ID = "15syahA4bBaqaX4OGStZKhtattuHfFDNSPstieHyMX24"
FOLDER_ID = "1VtGMcLOxDeGBKDlRVFR1YmrmM7zDrrzo"
APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbxVfd0_QCyljG5jaUqRAueDw8EnM65RuW-LuMOQLc-o49Hq_Bl6ifbQZjD1U3rBnRCP_w/exec"

# LOGO FIX - GAK PAKE .COM LAGI!
LOGO_URL = "https://i.ibb.co/bjzH74Xh/logo.jpg"
st.set_page_config(page_title="SIKELAS", page_icon=LOGO_URL, layout="centered")
st.markdown(f'<link rel="shortcut icon" href="{LOGO_URL}"><link rel="icon" href="{LOGO_URL}"><link rel="apple-touch-icon" href="{LOGO_URL}">', unsafe_allow_html=True)

def kirim_ke_sheet(data_dict, sheet_tujuan):
    try:
        data_dict['sheet'] = sheet_tujuan
        data_dict['folder_id'] = FOLDER_ID
        requests.post(APPS_SCRIPT_URL, json=data_dict, timeout=15)
    except: pass

def load_sheet_fresh(sheet_name):
    try:
        url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
        df = pd.read_csv(url)
        df.columns = [str(c).strip().lower() for c in df.columns]
        return df
    except: return pd.DataFrame()

def normal_nama(s): return " ".join(str(s).strip().upper().split())
def bersihin_sandi(raw):
    try:
        if isinstance(raw, float): return str(int(raw))
        s = str(raw).strip()
        if s.endswith(".0"): s = s[:-2]
        return s
    except: return str(raw).strip()

def load_users_fresh():
    df = load_sheet_fresh("USERS"); users={}; roles={}
    if not df.empty and 'nama' in df.columns:
        for _, r in df.iterrows():
            n = normal_nama(r.get("nama",""))
            if n and n != "NAN" and n != "ADMIN":
                users[n]=bersihin_sandi(r.get("sandi","")); roles[n]=str(r.get("role","siswa")).strip().lower()
    return users, roles

def load_pengumuman():
    df = load_sheet_fresh("PENGUMUMAN")
    if df.empty: return ["Selamat datang di SIKELAS Kelompok 5!"]
    col = "isi" if "isi" in df.columns else df.columns[-1]
    vals = df[col].dropna().astype(str).tolist()
    return vals if vals else ["Selamat datang di SIKELAS Kelompok 5!"]

def load_absensi_dari_sheet():
    df = load_sheet_fresh("ABSENSI")
    if df.empty: return []
    hasil=[]
    for _, r in df.iterrows():
        tgl=str(r.get("tanggal","")).strip()
        hasil.append({"tanggal":tgl,"minggu":minggu_key(tgl) if tgl else "","nama":normal_nama(r.get("nama","")),"status":str(r.get("status","Hadir")),"jam":str(r.get("jam","")),"jarak_km":str(r.get("jarak_km","")),"keterangan":str(r.get("keterangan","")),"foto":None})
    return hasil

def load_kas_dari_sheet():
    df = load_sheet_fresh("KAS")
    if df.empty: return []
    hasil=[]
    for _, r in df.iterrows():
        try: jml=int(float(str(r.get("jumlah",0)).replace(",","").replace("Rp","").strip()))
        except: jml=0
        tgl=str(r.get("tanggal","")).strip()
        ket_val=r.get("keterangan","")
        if str(ket_val).strip()=="" or str(ket_val)=="nan": ket_val=r.get("ket","")
        hasil.append({"tanggal":tgl,"minggu":minggu_key(tgl) if tgl else "","nama":normal_nama(r.get("nama","")),"jenis":str(r.get("jenis","Masuk")),"jumlah":jml,"ket":str(ket_val),"status":str(r.get("status","Terverifikasi"))})
    return hasil

USERS_FRESH, ROLES_FRESH = load_users_fresh()
SALDO_AWAL=150_000; RADIUS_KAMPUS_KM=100.0; KAMPUS_LAT=-6.575883; KAMPUS_LON=106.650615
KAMPUS_ALAMAT="Jl. Raya Leuwiliang-Cibungbulang, Cemplang, Cibungbulang, Bogor 16630"
KODE_ABSEN_PATEN="KELAS5"
NAMA=["ANDIKA RAMDONI","FITRA RAMDAN","GIRI SETIAWAN","HILYAH MASROFAH","ICA ZAHIRA FADLIKA","JAELANI","LAILA ZAHRA","MUHAMAD FAISAL AKBAR","MUHAMAD SYAHDAN MUZAQI","PUTRI ESA","RASYID SIDIQ","SATRIA ALFARIZA","SITI ZAHROTUNNAJIAH"]
for n in USERS_FRESH.keys():
    if n not in NAMA: NAMA.append(n)
ROLE_DEFAULT={n:"siswa" for n in NAMA}; ROLE_DEFAULT["FITRA RAMDAN"]="ketua"; ROLE_DEFAULT["SITI ZAHROTUNNAJIAH"]="bendahara"
for k,v in ROLES_FRESH.items():
    if v=="admin":
        if k=="FITRA RAMDAN": ROLE_DEFAULT[k]="ketua"
        elif k=="SITI ZAHROTUNNAJIAH": ROLE_DEFAULT[k]="bendahara"
        else: ROLE_DEFAULT[k]="siswa"
    else: ROLE_DEFAULT[k]=v
ROLE_META={"ketua":{"label":"Ketua Kelas","badge":"👑 Ketua","color":"#f59e0b"},"bendahara":{"label":"Bendahara","badge":"💼 Bendahara","color":"#10b981"},"siswa":{"label":"Siswa","badge":"🎓 Siswa","color":"#60a5fa"}}
JADWAL_KAMIS=[{"Hari":"KAMIS","Jam":"16.00 - 17.00","Matkul":"Agama","Dosen":"Dr. Arsyad","Ruang":"Gabungan / Zoom"},{"Hari":"KAMIS","Jam":"17.00 - 18.10","Matkul":"Pancasila","Dosen":"Chikal Akmal Fauzi, S.Sos.","Ruang":"Gabungan / Zoom"},{"Hari":"KAMIS","Jam":"18.30 - 19.30","Matkul":"Kreativitas, Inovasi, dan Design Thinking","Dosen":"Rizki Riyanto, M.Pd.","Ruang":"Gabungan / Zoom"},{"Hari":"KAMIS","Jam":"19.40 - 20.40","Matkul":"Pengembangan Karakter, Soft Skill Wirausaha dan Etika Profesi","Dosen":"Yusfitriadi, M.Pd.","Ruang":"Gabungan / Zoom"}]
JADWAL_SABTU=[{"Hari":"SABTU","Jam":"08.00 - 09.00","Matkul":"Dasar-Dasar Pemrograman","Dosen":"Niko Sasvito, M.Kom.","Ruang":"RUANG 4"},{"Hari":"SABTU","Jam":"09.10 - 10.10","Matkul":"Dasar Sistem Informasi","Dosen":"Agus Sulistia, S.Kom., M.Kom.","Ruang":"RUANG 4"},{"Hari":"SABTU","Jam":"10.20 - 11.20","Matkul":"Literasi Digital & AI Dasar","Dosen":"Yusfitriadi, M.Pd.","Ruang":"RUANG 4"},{"Hari":"SABTU","Jam":"11.30 - 12.30","Matkul":"Matematika Diskret","Dosen":"Mustopa, M.Mat.","Ruang":"RUANG 4"}]

def format_rp(nominal:int)->str: return f"Rp {nominal:,}".replace(",",".")
def minggu_key(tanggal_str:str)->str:
    try:
        dt=datetime.strptime(tanggal_str,"%d-%m-%Y"); iso_year,iso_week,_=dt.isocalendar(); return f"{iso_year}-W{iso_week:02d}"
    except: return ""
def deteksi_role(nama:str)->dict:
    role=st.session_state.ROLES.get(normal_nama(nama),"siswa"); meta=ROLE_META.get(role,ROLE_META["siswa"]); return {"role":role,**meta}
def jarak_km(lat1:float,lon1:float,lat2:float,lon2:float)->float:
    r=6371.0; dlat=math.radians(lat2-lat1); dlon=math.radians(lon2-lon1); a=math.sin(dlat/2)**2+math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2; return r*2*math.asin(math.sqrt(a))
def encode_foto(uploaded_file)->dict|None:
    if uploaded_file is None: return None
    raw=uploaded_file.getvalue(); mime=uploaded_file.type or "image/jpeg"; b64=base64.b64encode(raw).decode("utf-8"); return {"name":uploaded_file.name if hasattr(uploaded_file,"name") else "foto_kamera.jpg","mime":mime,"data_url":f"data:{mime};base64,{b64}"}

def tampil_logo(width=150):
    st.markdown(f"""
    <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; margin:20px auto 0 auto; padding:0; width:100%;">
        <img src="{LOGO_URL}" width="{width}" style="border-radius:28px; display:block; margin:0; filter:drop-shadow(0 10px 20px rgba(37,99,235,0.25));">
        <div style="font-size:44px; font-weight:900; letter-spacing:4px; margin:18px 0 0 0; line-height:1; color:#111;">SIKELAS</div>
        <div style="color:#2563EB; font-size:19px; font-weight:700; margin:10px 0 0 0;">Sistem Informasi Kelas</div>
        <div style="color:#8b949e; font-size:14px; margin:6px 0 0 0;">Kelompok 5 - ITB Vinus Bogor</div>
        <div style="width:70px; height:3px; background:linear-gradient(90deg,#2563EB,#A855F7); border-radius:999px; margin:14px 0 0 0;"></div>
    </div>
    """, unsafe_allow_html=True)

def init_state()->None:
    defaults={"ROLES":dict(ROLE_DEFAULT),"kode_absen":KODE_ABSEN_PATEN,"login":False,"nama":"","absensi":load_absensi_dari_sheet(),"kas":load_kas_dari_sheet(),"matkul_tersimpan":[{"pemilik":"FITRA RAMDAN","hari":"SABTU","jam":"08.00 - 09.00","matkul":"Dasar-Dasar Pemrograman","dosen":"Niko Sasvito, M.Kom.","ruang":"RUANG 4","catatan":"Latihan IDLE & enumerate","files":[]}],"pengumuman":load_pengumuman(),"show_welcome":False,"page":"beranda"}
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k]=v
    st.session_state.ROLES["FITRA RAMDAN"]="ketua"; st.session_state.ROLES["SITI ZAHROTUNNAJIAH"]="bendahara"

def inject_css()->None:
    st.markdown("""<style>
    [data-testid="stHeader"]{display:none !important;}
    .block-container{max-width:480px !important;padding:10px 14px 100px 14px !important;}
    [data-testid="stHorizontalBlock"]{flex-wrap:nowrap !important;gap:6px !important;}
    [data-testid="stHorizontalBlock"] > div{flex:1 !important;min-width:0 !important;}
    .sikelas-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;}
    .sikelas-top-title{font-size:26px;font-weight:800;line-height:1;}
    .sikelas-top-sub{color:#9aa4b2;font-size:11px;}
    .sikelas-halo{font-size:12px;color:#fff;background:#242933;padding:6px 10px;border-radius:999px;white-space:nowrap;}
    .sikelas-info{background:linear-gradient(90deg,#175c7a,#1b8098);color:#fff;font-size:12px;border-radius:12px;padding:10px 12px;margin-top:10px;}
    div[data-testid="stVerticalBlockBorderWrapper"]:has(div[data-key="nav_bawah"]){position:fixed !important;bottom:0 !important;left:50% !important;transform:translateX(-50%) !important;width:100% !important;max-width:480px !important;background:#151a22 !important;border-top:1px solid rgba(255,255,255,0.12) !important;padding:10px 14px 14px 14px !important;z-index:999999 !important;box-sizing:border-box !important;}
    div[data-key="nav_bawah"] button{width:100% !important;height:48px !important;font-size:14px !important;font-weight:800 !important;border-radius:12px !important;}
    .top6 button{background:transparent !important;border:none !important;color:transparent !important;height:18px !important;min-height:18px !important;padding:0 !important;margin-top:-4px !important;}
    .stApp{background:linear-gradient(180deg,#FFFFFF 0%,#EFF6FF 100%) !important;}
    [data-testid="stTextInput"] label{font-size:15px !important; font-weight:700 !important; color:#1E1B4B !important;}
    [data-testid="stTextInput"] input{border-radius:12px !important; height:52px !important; font-size:15px !important; border:1px solid #E0E7FF !important; background:#F1F5FF !important; padding-left:14px !important;}
    [data-testid="stTextInput"] input:focus{border-color:#2563EB !important; background:#fff !important; box-shadow:0 0 0 3px rgba(37,99,235,0.12) !important;}
    [data-testid="stForm"]{background:#fff !important; border:none !important; border-radius:22px !important; padding:24px 20px 22px 20px !important; box-shadow:0 12px 35px rgba(37,99,235,0.12) !important; margin-top:22px !important;}
    [data-testid="stFormSubmitButton"] button{background:linear-gradient(90deg,#2563EB,#7C3AED) !important; color:#fff !important; border:none !important; height:54px !important; border-radius:12px !important; font-size:17px !important; font-weight:800 !important; letter-spacing:1px !important; box-shadow:0 8px 20px rgba(37,99,235,0.35) !important; margin-top:6px !important;}
    </style>""", unsafe_allow_html=True)

def render_header(hari:str, role_info:dict)->None:
    st.markdown(f"""<div class="sikelas-top"><div><div class="sikelas-top-title">SIKELAS</div><div class="sikelas-top-sub">Sistem Informasi Kelas</div></div><div class="sikelas-halo">Halo, {st.session_state.nama.split()[0]} {role_info['badge']}</div></div>""", unsafe_allow_html=True)

def render_back_button():
    if st.session_state.page != "beranda":
        with st.container(key="nav_bawah"):
            if st.button("⬅️  KEMBALI KE BERANDA", key="nav_back", use_container_width=True, type="primary"):
                st.session_state.page="beranda"; st.rerun()

init_state(); inject_css()
if not st.session_state.login:
    tampil_logo(150)
    with st.form("login_form"):
        st.markdown("""<div style="text-align:left; margin-bottom:6px;"><div style="font-size:23px; font-weight:800; color:#1E1B4B;">Selamat Datang!</div><div style="font-size:13px; color:#94A3B8; margin-top:4px;">Silakan masuk untuk melanjutkan ke akun Anda.</div></div>""", unsafe_allow_html=True)
        nama=st.text_input("Nama", placeholder="Masukkan nama Anda"); sandi=st.text_input("Sandi", placeholder="Masukkan sandi Anda", type="password")
        st.markdown("""<div style="text-align:right; margin-top:-8px; margin-bottom:6px;"><span style="color:#2563EB; font-size:13px; font-weight:600;">Lupa Sandi?</span></div>""", unsafe_allow_html=True)
        submit=st.form_submit_button("MASUK  →", use_container_width=True, type="primary")
    if submit:
        users_now, roles_now=load_users_fresh(); nama_n=normal_nama(nama); sandi_n=sandi.strip()
        if nama_n in users_now and users_now[nama_n]==sandi_n:
            st.session_state.login=True; st.session_state.nama=nama_n; st.session_state.ROLES.update(roles_now); st.session_state.show_welcome=True; st.session_state.page="beranda"; st.rerun()
        else: st.error("Nama atau sandi salah. Cek Sheet USERS!")
    st.markdown("""<div style="text-align:center; margin-top:18px; font-size:13px; color:#64748B;">Belum punya akun? <span style="color:#7C3AED; font-weight:700;">Daftar</span></div>""", unsafe_allow_html=True)
    st.stop()

role_info=deteksi_role(st.session_state.nama); role=role_info["role"]
if st.session_state.show_welcome:
    tampil_logo(120)
    st.markdown(f"""<div style="text-align:center;"><div style="color:#8b949e;font-size:14px;">Selamat Datang,</div><div style="font-size:24px;font-weight:800;">{st.session_state.nama}!</div><div style="color:{role_info['color']};font-size:15px;font-weight:700;margin-top:6px;">Terdeteksi: {role_info['badge']} ({role_info['label']})</div></div>""", unsafe_allow_html=True)
    time.sleep(1.0); st.session_state.show_welcome=False; st.rerun()

hari=datetime.now().strftime("%d-%m-%Y")
kas_verif=[x for x in st.session_state.kas if x.get("status","Terverifikasi")=="Terverifikasi"]; kas_pending=[x for x in st.session_state.kas if x.get("status")=="Menunggu Verifikasi"]
saldo=SALDO_AWAL+sum(x["jumlah"] if x["jenis"]=="Masuk" else -x["jumlah"] for x in kas_verif)
absen_hari_ini=[x for x in st.session_state.absensi if x["tanggal"]==hari]; hadir_count=sum(1 for x in absen_hari_ini if x.get("status","Hadir")=="Hadir")
udah_catat_absen=any(x["nama"]==st.session_state.nama for x in absen_hari_ini)
udah_bayar_hari_ini=any(x["nama"]==st.session_state.nama and x["tanggal"]==hari and x["jenis"]=="Masuk" and x.get("status") in ("Menunggu Verifikasi","Terverifikasi") for x in st.session_state.kas)
render_header(hari, role_info); page=st.session_state.page

if page=="beranda":
    st.markdown('<div class="top6">', unsafe_allow_html=True)
    c1,c2,c3,c4,c5,c6=st.columns(6)
    with c1:
        st.markdown("""<div style="background:#d9534f;border-radius:12px;padding:10px 0 6px 0;text-align:center;color:#fff;"><div style="font-size:20px;">📋</div><div style="font-size:9px;font-weight:700;">ABSEN</div></div>""", unsafe_allow_html=True)
        if st.button("📋", key="k_absen", use_container_width=True): st.session_state.page="absensi"; st.rerun()
    with c2:
        st.markdown("""<div style="background:#c7922e;border-radius:12px;padding:10px 0 6px 0;text-align:center;color:#fff;"><div style="font-size:20px;">💰</div><div style="font-size:9px;font-weight:700;">KAS</div></div>""", unsafe_allow_html=True)
        if st.button("💰", key="k_kas", use_container_width=True): st.session_state.page="kas"; st.rerun()
    with c3:
        st.markdown("""<div style="background:#6e66d6;border-radius:12px;padding:10px 0 6px 0;text-align:center;color:#fff;"><div style="font-size:20px;">📅</div><div style="font-size:9px;font-weight:700;">JADWAL</div></div>""", unsafe_allow_html=True)
        if st.button("📅", key="k_jadwal", use_container_width=True): st.session_state.page="jadwal"; st.rerun()
    with c4:
        st.markdown("""<div style="background:#1d7874;border-radius:12px;padding:10px 0 6px 0;text-align:center;color:#fff;"><div style="font-size:20px;">📚</div><div style="font-size:9px;font-weight:700;">MATKUL</div></div>""", unsafe_allow_html=True)
        if st.button("📚", key="k_matkul", use_container_width=True): st.session_state.page="matkul"; st.rerun()
    with c5:
        st.markdown("""<div style="background:#1e6bff;border-radius:12px;padding:10px 0 6px 0;text-align:center;color:#fff;"><div style="font-size:20px;">📢</div><div style="font-size:9px;font-weight:700;">PENGUM.</div></div>""", unsafe_allow_html=True)
        if st.button("📢", key="k_peng", use_container_width=True): st.session_state.page="pengumuman"; st.rerun()
    with c6:
        st.markdown("""<div style="background:#6b7280;border-radius:12px;padding:10px 0 6px 0;text-align:center;color:#fff;"><div style="font-size:20px;">👤</div><div style="font-size:9px;font-weight:700;">SANDI</div></div>""", unsafe_allow_html=True)
        if st.button("👤", key="k_sandi", use_container_width=True): st.session_state.page="sandi"; st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown(f"""<div class="sikelas-info">📅 {hari} | {KAMPUS_ALAMAT}</div>""", unsafe_allow_html=True)
    st.markdown("### Aktivitas Kelas")
    persen_hadir=round(hadir_count/len(NAMA)*100) if len(NAMA) else 0
    st.markdown(f"""<div style="display:flex;gap:10px;margin-bottom:12px;"><div style="flex:1;background:#1e2a38;border-radius:16px;padding:14px;"><div style="font-size:12px;color:#9aa4b2;">💰 Saldo Kas</div><div style="font-size:20px;font-weight:800;color:#fff;margin-top:4px;">{format_rp(saldo)}</div><div style="font-size:11px;color:#10b981;margin-top:2px;">● Terverifikasi</div></div><div style="flex:1;background:#1e2a38;border-radius:16px;padding:14px;"><div style="font-size:12px;color:#9aa4b2;">✅ Hadir Hari Ini</div><div style="font-size:20px;font-weight:800;color:#fff;margin-top:4px;">{hadir_count} / {len(NAMA)}</div><div style="font-size:11px;color:#f59e0b;margin-top:2px;">{persen_hadir}% hadir</div></div></div>""", unsafe_allow_html=True)
    if role=="bendahara" and kas_pending: st.warning(f"Ada {len(kas_pending)} pembayaran kas menunggu verifikasi.")
    if st.session_state.pengumuman:
        st.markdown(f"""<div style="background:#1e3a5f;border-radius:12px;padding:10px 12px;color:#fff;font-size:13px;">📢 {st.session_state.pengumuman[-1]}<br><span style="color:#9aa4b2;font-size:11px;">Klik 📢 PENGUM. di atas buat liat semua!</span></div>""", unsafe_allow_html=True)

elif page=="pengumuman":
    st.markdown("### 📢 Pengumuman")
    if st.button("🔄 Refresh Pengumuman", use_container_width=True):
        st.session_state.pengumuman=load_pengumuman(); st.rerun()
    for idx,p in enumerate(st.session_state.pengumuman):
        st.markdown(f"""<div style="background:#1e3a5f;border-left:4px solid #3b82f6;border-radius:12px;padding:12px 14px;margin-bottom:8px;color:#fff;font-size:14px;">📢 {p}</div>""", unsafe_allow_html=True)
        if role=="ketua":
            if st.button("🗑️ Hapus", key=f"del_p2_{idx}"): st.session_state.pengumuman.pop(idx); st.rerun()
    if role=="ketua":
        with st.expander("👑 Buat Pengumuman Baru"):
            p_baru=st.text_input("Isi Pengumuman Baru")
            if st.button("Posting", use_container_width=True, type="primary"):
                if p_baru.strip():
                    st.session_state.pengumuman.append(p_baru.strip()); kirim_ke_sheet({"tanggal":hari,"judul":"Pengumuman","isi":p_baru.strip()},"PENGUMUMAN"); st.success("Terkirim!"); st.rerun()

elif page=="absensi":
    st.markdown("### ✅ Absen & Bukti Foto Kuliah"); st.caption(f"Kode Absen: **{KODE_ABSEN_PATEN}**")
    kode_input=st.text_input("Kode Absen", placeholder="Masukkan Kode Absen").strip().upper()
    st.markdown("📸 **Foto Selfie di Kampus (Wajib - Langsung Foto!)**")
    foto_file=st.camera_input("Ambil Foto Sekarang")
    if foto_file is not None: st.success("✅ Foto berhasil diambil!")
    else: st.warning("⚠️ Kamu belum foto!")
    try: loc=streamlit_geolocation()
    except: loc=None
    if udah_catat_absen:
        status_saya=next((x.get("status","Hadir") for x in absen_hari_ini if x["nama"]==st.session_state.nama),"Hadir"); st.success(f"Status kehadiranmu hari ini: **{status_saya}** ✅")
    else:
        if st.button("ABSEN DI SINI", use_container_width=True, type="primary"):
            foto_payload=encode_foto(foto_file)
            if kode_input!=KODE_ABSEN_PATEN: st.error(f"❌ Kode salah! Kode aktif: {KODE_ABSEN_PATEN}.")
            elif foto_payload is None: st.warning("📸 Foto dulu pake kamera!")
            elif not loc or loc.get("latitude") is None: st.warning("Lokasi belum terbaca. Izinkan GPS lalu klik lagi.")
            else:
                lat=float(loc["latitude"]); lon=float(loc["longitude"]); jarak=jarak_km(lat,lon,KAMPUS_LAT,KAMPUS_LON)
                if jarak<=RADIUS_KAMPUS_KM:
                    jam_now=datetime.now().strftime("%H:%M"); st.session_state.absensi.append({"tanggal":hari,"minggu":minggu_key(hari),"nama":st.session_state.nama,"status":"Hadir","jam":jam_now,"jarak_km":round(jarak,2),"keterangan":"GPS + Foto Kamera Langsung","foto":foto_payload}); kirim_ke_sheet({"tanggal":hari,"nama":st.session_state.nama,"status":"Hadir","jam":jam_now,"jarak_km":round(jarak,2),"keterangan":"GPS + Foto Kamera Langsung","foto_base64":foto_payload["data_url"]},"ABSENSI"); st.success(f"✅ Absen berhasil ({jam_now}, {jarak:.2f} km)"); st.balloons(); st.rerun()
                else: st.error(f"❌ Di luar jangkauan kampus ({jarak:.2f} km).")
    if role=="ketua":
        st.divider(); st.markdown("#### 👑 Klaim Izin / Alfa (Ketua)")
        with st.form("klaim_form"):
            target_mhs=st.selectbox("Pilih Mahasiswa", NAMA); status_klaim=st.selectbox("Status", ["Izin","Alfa","Hadir"]); ket_klaim=st.text_input("Catatan", placeholder="Sakit / Surat izin"); simpan_klaim=st.form_submit_button("Simpan", use_container_width=True, type="primary")
        if simpan_klaim:
            jam_now=datetime.now().strftime("%H:%M"); existing_idx=next((i for i,x in enumerate(st.session_state.absensi) if x["tanggal"]==hari and x["nama"]==target_mhs),None); record={"tanggal":hari,"minggu":minggu_key(hari),"nama":target_mhs,"status":status_klaim,"jam":jam_now,"jarak_km":"-","keterangan":ket_klaim.strip() or f"Diklaim Ketua ({status_klaim})","foto":existing_idx is not None and st.session_state.absensi[existing_idx].get("foto") or None}
            if existing_idx is not None: st.session_state.absensi[existing_idx]=record
            else: st.session_state.absensi.append(record)
            kirim_ke_sheet({"tanggal":hari,"nama":target_mhs,"status":status_klaim,"jam":jam_now,"jarak_km":"-","keterangan":ket_klaim.strip() or f"Diklaim Ketua ({status_klaim})","foto_base64":""},"ABSENSI"); st.success(f"{target_mhs} -> {status_klaim}"); st.rerun()
    st.divider(); st.markdown("### 📋 Tabel Absensi Hari Ini")
    data_tabel=[]; status_map={x["nama"]:x for x in absen_hari_ini}
    for n in NAMA:
        if n in status_map:
            a=status_map[n]; data_tabel.append({"Tanggal":hari,"Nama":n,"Status":a.get("status","Hadir"),"Jam":a.get("jam","-"),"Jarak (Km)":a.get("jarak_km","-"),"Keterangan":a.get("keterangan","-")})
        else: data_tabel.append({"Tanggal":hari,"Nama":n,"Status":"❌ Belum Absen","Jam":"-","Jarak (Km)":"-","Keterangan":"-"})
    df_tabel=pd.DataFrame(data_tabel); c1,c2,c3,c4=st.columns(4); c1.metric("✅ Hadir", sum(1 for x in data_tabel if x["Status"]=="Hadir")); c2.metric("📝 Izin", sum(1 for x in data_tabel if x["Status"]=="Izin")); c3.metric("⚠️ Alfa", sum(1 for x in data_tabel if x["Status"]=="Alfa")); c4.metric("❌ Belum", sum(1 for x in data_tabel if "Belum Absen" in x["Status"])); st.dataframe(df_tabel, use_container_width=True, hide_index=True); st.download_button("⬇️ Unduh CSV", df_tabel.to_csv(index=False).encode("utf-8"), f"absen_{hari}.csv", "text/csv", use_container_width=True)

elif page=="kas":
    st.markdown("### 💰 Kas Kelas"); k1,k2=st.columns(2); k1.metric("Saldo", format_rp(saldo)); k2.metric("Menunggu", str(len(kas_pending)))
    if udah_bayar_hari_ini: st.info("Kas hari ini sudah dikirim.")
    else:
        if st.button("💰 Bayar Kas Rp 2.000", use_container_width=True, type="primary"):
            status_awal="Terverifikasi" if role=="bendahara" else "Menunggu Verifikasi"; st.session_state.kas.append({"tanggal":hari,"minggu":minggu_key(hari),"nama":st.session_state.nama,"jenis":"Masuk","jumlah":2000,"ket":"Kas Harian","status":status_awal}); kirim_ke_sheet({"tanggal":hari,"nama":st.session_state.nama,"jenis":"Masuk","jumlah":2000,"ket":"Kas Harian","status":status_awal},"KAS"); st.success("Terkirim!"); st.balloons(); st.rerun()
    if role=="bendahara":
        st.divider(); st.markdown("#### 💼 Panel Bendahara")
        if kas_pending:
            for idx,row in enumerate(st.session_state.kas):
                if row.get("status")=="Menunggu Verifikasi":
                    st.write(f"⏳ **{row['nama']}** — {format_rp(row['jumlah'])} ({row['tanggal']})"); co,cn=st.columns(2)
                    if co.button("✅ Verifikasi", key=f"ver_{idx}", use_container_width=True): st.session_state.kas[idx]["status"]="Terverifikasi"; st.rerun()
                    if cn.button("❌ Tolak", key=f"tol_{idx}", use_container_width=True): st.session_state.kas[idx]["status"]="Ditolak"; st.rerun()
        with st.expander("➕ Catat Kas Masuk"):
            with st.form("kas_masuk_form"):
                target_nama=st.selectbox("Anggota", NAMA+["KAS UMUM"]); jumlah_m=st.number_input("Nominal (Rp)", min_value=500, step=500, value=2000); ket_m=st.text_input("Keterangan", value="Kas Kelas"); simpan_m=st.form_submit_button("Simpan", use_container_width=True, type="primary")
            if simpan_m:
                st.session_state.kas.append({"tanggal":hari,"minggu":minggu_key(hari),"nama":target_nama,"jenis":"Masuk","jumlah":int(jumlah_m),"ket":ket_m.strip() or "Kas Masuk","status":"Terverifikasi"}); kirim_ke_sheet({"tanggal":hari,"nama":target_nama,"jenis":"Masuk","jumlah":int(jumlah_m),"ket":ket_m.strip() or "Kas Masuk","status":"Terverifikasi"},"KAS"); st.success("Tersimpan!"); st.rerun()
        with st.expander("➖ Catat Pengeluaran"):
            with st.form("kas_keluar_form"):
                jumlah_k=st.number_input("Nominal Keluar (Rp)", min_value=500, step=500, value=10000); ket_k=st.text_input("Keperluan", placeholder="Fotokopi, spidol"); simpan_k=st.form_submit_button("Simpan", use_container_width=True)
            if simpan_k:
                st.session_state.kas.append({"tanggal":hari,"minggu":minggu_key(hari),"nama":st.session_state.nama,"jenis":"Keluar","jumlah":int(jumlah_k),"ket":ket_k.strip() or "Pengeluaran","status":"Terverifikasi"}); kirim_ke_sheet({"tanggal":hari,"nama":st.session_state.nama,"jenis":"Keluar","jumlah":int(jumlah_k),"ket":ket_k.strip() or "Pengeluaran","status":"Terverifikasi"},"KAS"); st.success("Tersimpan!"); st.rerun()
    st.divider(); st.markdown("### 📋 Tabel Kas")
    data_kas_tabel=[]; kas_hari_ini=[x for x in st.session_state.kas if x["tanggal"]==hari and x["jenis"]=="Masuk"]; kas_map={x["nama"]:x for x in kas_hari_ini}
    for n in NAMA:
        if n in kas_map:
            k=kas_map[n]; data_kas_tabel.append({"Tanggal":hari,"Nama":n,"Status":f"✅ Udah Bayar - {k.get('status','')}","Jumlah":k["jumlah"],"Keterangan":k.get("ket","")})
        else: data_kas_tabel.append({"Tanggal":hari,"Nama":n,"Status":"❌ Belum Bayar","Jumlah":"-","Keterangan":"-"})
    st.dataframe(pd.DataFrame(data_kas_tabel), use_container_width=True, hide_index=True)
    if st.session_state.kas:
        for idx,row in enumerate(reversed(st.session_state.kas)):
            real_idx=len(st.session_state.kas)-1-idx; tanda="+" if row["jenis"]=="Masuk" else "-"; st.write(f"**{row['nama']}** ({row['tanggal']}) — {tanda}{format_rp(row['jumlah'])} · {row['ket']} · `{row.get('status','')}`")
            if role=="bendahara" and st.button("🗑️", key=f"del_kas_{real_idx}"): st.session_state.kas.pop(real_idx); st.rerun()

elif page=="jadwal":
    st.markdown("### 📅 Jadwal Kuliah"); st.markdown("**KAMIS — Online / Zoom**"); st.dataframe(pd.DataFrame(JADWAL_KAMIS), use_container_width=True, hide_index=True); st.markdown("**SABTU — Offline di Kampus**"); st.dataframe(pd.DataFrame(JADWAL_SABTU), use_container_width=True, hide_index=True)

elif page=="matkul":
    st.markdown("### 📚 Matkul & File Materi"); all_template=JADWAL_KAMIS+JADWAL_SABTU; opsi_matkul=[f"{x['Hari']} | {x['Matkul']} ({x['Dosen']})" for x in all_template]+["Custom / Lainnya"]
    with st.form("simpan_matkul_form"):
        pilihan=st.selectbox("Pilih dari Jadwal", opsi_matkul)
        if pilihan=="Custom / Lainnya":
            hari_m=st.selectbox("Hari", ["SENIN","SELASA","RABU","KAMIS","JUMAT","SABTU"]); jam_m=st.text_input("Jam", placeholder="08.00 - 09.30"); nama_m=st.text_input("Nama Matkul"); dosen_m=st.text_input("Dosen"); ruang_m=st.text_input("Ruang / Link")
        else:
            idx_p=opsi_matkul.index(pilihan); base=all_template[idx_p]; hari_m,jam_m,nama_m,dosen_m,ruang_m=base["Hari"],base["Jam"],base["Matkul"],base["Dosen"],base["Ruang"]
        catatan_m=st.text_area("Catatan / Tugas"); files_m=st.file_uploader("Upload File", type=["pdf","doc","docx","ppt","pptx","xls","xlsx","txt","csv","jpg","jpeg","png","webp","zip"], accept_multiple_files=True); simpan_m=st.form_submit_button("Simpan Matkul", use_container_width=True, type="primary")
    if simpan_m:
        if not nama_m.strip(): st.error("Nama matkul wajib diisi.")
        else:
            lampiran=[]
            for f in files_m or []:
                raw=f.getvalue()
                if len(raw)>10*1024*1024: st.warning(f"File '{f.name}' dilewati (maks 10 MB)."); continue
                lampiran.append({"name":f.name,"mime":f.type or "application/octet-stream","data":raw})
            st.session_state.matkul_tersimpan.append({"pemilik":st.session_state.nama,"hari":hari_m,"jam":jam_m.strip() or "-","matkul":nama_m.strip(),"dosen":dosen_m.strip() or "-","ruang":ruang_m.strip() or "-","catatan":catatan_m.strip(),"files":lampiran}); st.success("Tersimpan!"); st.rerun()
    st.divider(); st.markdown("**Daftar Matkul**")
    for i,item in enumerate(st.session_state.matkul_tersimpan):
        if item["pemilik"]==st.session_state.nama or role=="ketua":
            with st.container(border=True):
                st.markdown(f"**{item['matkul']}** · `{item['hari']} {item['jam']}`"); st.caption(f"Dosen: {item['dosen']} | Ruang: {item['ruang']} | Oleh: {item['pemilik']}")
                if item.get("catatan"): st.write(item["catatan"])
                for f_idx,f_item in enumerate(item.get("files",[])): st.download_button(label=f"📎 {f_item['name']}", data=f_item["data"], file_name=f_item["name"], mime=f_item["mime"], key=f"dl_mk_{i}_{f_idx}", use_container_width=True)
                if st.button("Hapus", key=f"del_mk_{i}"): st.session_state.matkul_tersimpan.pop(i); st.rerun()

elif page=="sandi":
    st.markdown("### 👤 Profil"); st.write(f"Nama: **{st.session_state.nama}**"); st.write(f"Role: **{role_info['badge']} ({role_info['label']})**")
    st.divider(); st.markdown("### 🔑 Ganti Sandi")
    with st.form("ganti_sandi_form"):
        sandi_lama=st.text_input("Sandi Lama", type="password", placeholder="Masukkan sandi lama")
        sandi_baru=st.text_input("Sandi Baru", type="password", placeholder="Minimal 4 karakter")
        sandi_baru2=st.text_input("Ulangi Sandi Baru", type="password", placeholder="Ulangi sandi baru")
        simpan_sandi=st.form_submit_button("💾 SIMPAN SANDI BARU", use_container_width=True, type="primary")
    if simpan_sandi:
        users_now,_=load_users_fresh(); nama_n=normal_nama(st.session_state.nama)
        if sandi_lama.strip()!=users_now.get(nama_n,""): st.error("❌ Sandi lama salah!")
        elif len(sandi_baru.strip())<4: st.error("❌ Sandi baru minimal 4 karakter!")
        elif sandi_baru.strip()!=sandi_baru2.strip(): st.error("❌ Sandi baru gak sama!")
        else:
            kirim_ke_sheet({"nama":nama_n,"sandi_baru":sandi_baru.strip(),"action":"ganti_sandi"},"USERS"); st.success("✅ Sandi baru dikirim ke Sheet! Login lagi pake sandi baru!"); st.balloons()
    st.info("Ganti sandi lewat Sheet USERS juga bisa! Ubah kolom Sandi di Sheet, terus login lagi pake sandi baru!")
    if st.button("🔄 Refresh Data dari Sheet", use_container_width=True):
        st.session_state.absensi=load_absensi_dari_sheet(); st.session_state.kas=load_kas_dari_sheet(); st.session_state.pengumuman=load_pengumuman(); st.success("Data ditarik ulang!"); st.rerun()
    if st.button("🚪 Logout", use_container_width=True, type="primary"):
        st.session_state.login=False; st.session_state.nama=""; st.session_state.page="beranda"; st.rerun()

render_back_button()
