import base64
import html
import math
import time
from datetime import datetime
from zoneinfo import ZoneInfo
import os
import tempfile
import pandas as pd
import streamlit as st
import requests
import streamlit.components.v1 as components

SHEET_ID = "15syahA4bBaqaX4OGStZKhtattuHfFDNSPstieHyMX24"
FOLDER_ID = "1VtGMcLOxDeGBKDlRVFR1YmrmM7zDrrzo"
APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbxVfd0_QCyljG5jaUqRAueDw8EnM65RuW-LuMOQLc-o49Hq_Bl6ifbQZjD1U3rBnRCP_w/exec"

# LOGO FIX - GAK PAKE .COM LAGI!
LOGO_URL = "https://i.ibb.co/bjzH74Xh/logo.jpg"
st.set_page_config(page_title="SIKELAS", page_icon=LOGO_URL, layout="centered")
st.markdown(f'<link rel="shortcut icon" href="{LOGO_URL}"><link rel="icon" href="{LOGO_URL}"><link rel="apple-touch-icon" href="{LOGO_URL}">', unsafe_allow_html=True)

def sekarang(): return datetime.now(ZoneInfo("Asia/Jakarta"))
def aman(x): return html.escape(str(x))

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
    if df.empty: return []
    col = "isi" if "isi" in df.columns else df.columns[-1]
    hasil = []
    for _, r in df.dropna(subset=[col]).iterrows():
        d = {k: ("" if pd.isna(r.get(k)) else str(r.get(k))) for k in ("tanggal", "oleh", "kategori")}
        d["isi"] = str(r[col]); hasil.append(d)
    return hasil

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
SALDO_AWAL=150_000; RADIUS_KAMPUS_KM=1.0; KAMPUS_LAT=-6.575883; KAMPUS_LON=106.650615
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

def init_state()->None:
    defaults={"ROLES":dict(ROLE_DEFAULT),"kode_absen":KODE_ABSEN_PATEN,"login":False,"nama":"","absensi":load_absensi_dari_sheet(),"kas":load_kas_dari_sheet(),"matkul_tersimpan":[{"pemilik":"FITRA RAMDAN","hari":"SABTU","jam":"08.00 - 09.00","matkul":"Dasar-Dasar Pemrograman","dosen":"Niko Sasvito, M.Kom.","ruang":"RUANG 4","catatan":"Latihan IDLE & enumerate","files":[]}],"pengumuman":load_pengumuman(),"show_welcome":False,"page":"beranda"}
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k]=v
    st.session_state.ROLES["FITRA RAMDAN"]="ketua"; st.session_state.ROLES["SITI ZAHROTUNNAJIAH"]="bendahara"


def md(s): st.markdown(s, unsafe_allow_html=True)
def pergi(p): st.session_state.page = p

def inject_css():
    css = """
[data-testid="stHeader"],[data-testid="stToolbar"],footer{display:none!important}
.stApp{background:linear-gradient(180deg,#fff,#EEF4FC)!important;color:#1B2338}
.block-container{max-width:480px!important;padding:14px 14px 110px!important}
[data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:8px!important}
[data-testid="stColumn"]{min-width:0!important;flex:1 1 0!important}
.top{display:flex;justify-content:space-between;align-items:center;gap:8px}
.brand{display:flex;gap:10px;align-items:center}
.ikon{width:46px;height:46px;border-radius:12px;object-fit:cover}
.judul{font-size:21px;font-weight:800;line-height:1.1}.sub{font-size:12px;color:#64748B}
.pill{background:#33415C;color:#fff;border-radius:999px;padding:8px 13px;font-size:12px;white-space:nowrap}
.pill b{color:#FBBF24}
.card{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:14px;margin-bottom:6px;box-shadow:0 4px 14px rgba(30,58,138,.07)}
.sapa{background:linear-gradient(135deg,#EAF0F9,#D9E5F3)}
.sapa h4{margin:0 0 8px;padding:0;font-size:20px;color:#1B2338}
.sapa div{background:rgba(255,255,255,.6);border-radius:10px;padding:8px 10px;font-size:12px}
.h2{font-size:26px;font-weight:800;margin:6px 0}.h2 i{color:#F59E0B;font-style:normal}
.duo{display:flex;gap:10px}.duo>.card{flex:1;min-width:0}
.besar{font-size:24px;font-weight:800;margin:4px 0}
.baris{display:flex;justify-content:space-between;gap:6px;font-size:12px;margin-top:3px}
.hijau{color:#16A34A}.merah{color:#DC2626}.kuning{color:#D97706}
.tag{display:inline-block;border-radius:999px;padding:2px 9px;font-size:11px;font-weight:700;background:#E0ECFF;color:#1D4ED8}
.tag.g{background:#DCFCE7;color:#15803D}.tag.r{background:#FEE2E2;color:#B91C1C}.tag.y{background:#FEF3C7;color:#B45309}.tag.x{background:#EEF2F7;color:#475569}
.bar{height:8px;background:#E2E8F0;border-radius:9px;margin-top:9px}.bar span{display:block;height:8px;background:#10B981;border-radius:9px}
.item{display:flex;gap:8px;align-items:center;font-size:13px;padding:9px 0;border-bottom:1px solid #EEF2F7}
.item:last-child{border:0}.item small{margin-left:auto;color:#64748B;white-space:nowrap}
.banner{background:linear-gradient(90deg,#1E3A5F,#12809A);color:#fff;border-radius:16px;padding:13px 14px;font-size:13px}
.garis{border-left:4px solid #3B5BDB}
table.absen{width:100%;border-collapse:collapse;font-size:13px}.absen td,.absen th{padding:6px 4px;border:0;border-bottom:1px solid #EEF2F7;text-align:left}
.avatar{width:64px;height:64px;margin:0 auto 8px;border-radius:50%;background:linear-gradient(135deg,#2563EB,#7C3AED);color:#fff;font-weight:800;font-size:22px;display:flex;align-items:center;justify-content:center}
.stButton button,[data-testid="stFormSubmitButton"] button,.stDownloadButton button{border-radius:12px!important;min-height:44px;font-weight:700}
button[kind="primary"],button[kind="primaryFormSubmit"]{background:linear-gradient(90deg,#2F6BEA,#7C4DDB)!important;color:#fff!important;border:0!important}
[data-testid="stForm"]{background:#fff;border:1px solid #E2E8F0!important;border-radius:16px}
.st-key-nav_bawah{position:fixed!important;bottom:0;left:50%;transform:translateX(-50%);width:100%!important;max-width:480px;background:#fff;border-top:1px solid #E2E8F0;padding:8px 14px 14px;z-index:999999}
.st-key-nav_bawah button{width:100%;border:0!important;background:transparent!important;color:#64748B!important}
"""
    warna = {"absensi":"#D64545","kas":"#CC9426","jadwal":"#6C5CD9","matkul":"#159A74","pengumuman":"#2563EB","sandi":"#64748B"}
    for k, w in warna.items():
        css += f".st-key-menu_{k} button{{background:{w}!important;border:0!important;color:#fff!important;width:100%;height:80px;padding:4px 0!important}}"
        css += f".st-key-menu_{k} button p{{font-size:10px!important;font-weight:800!important;line-height:1.5}}.st-key-menu_{k} button p::first-line{{font-size:24px}}"
    md(f"<style>{css}</style>")

def brand(judul, sub):
    return f'<div class="brand"><img class="ikon" src="{LOGO_URL}" alt="Logo SIKELAS"><div><div class="judul">{judul}</div><div class="sub">{sub}</div></div></div>'

def kepala(judul):
    md(brand("SIKELAS", "Kelompok 5 • ITB Vinus Bogor"))
    a, b = st.columns([1, 6], vertical_alignment="center")
    a.button("←", key="kembali", on_click=pergi, args=("beranda",))
    b.markdown(f"**{judul}**")

def tag_status(s):
    return f'<span class="tag {dict(Hadir="g", Izin="y", Alfa="r").get(s, "x")}">{aman(s)}</span>'

def hal_beranda():
    nama = st.session_state.nama
    md(f'<div class="top">{brand("SIKELAS", "Sistem Informasi Kelas")}<div class="pill">Halo, {aman(nama.title())} <b>{role_info["badge"]}</b></div></div>')
    jam = sekarang().hour
    salam = "☀️ Selamat Pagi" if 4 <= jam < 11 else "🌤️ Selamat Siang" if jam < 15 else "🌇 Selamat Sore" if 15 <= jam < 18 else "🌙 Selamat Malam"
    if jam < 4: salam = "🌙 Selamat Malam"
    md(f'<div class="card sapa"><h4>{salam}, Kelas K-5</h4><div>📅 {hari} | 📍 {KAMPUS_ALAMAT}</div></div>')
    menu = [("absensi","📋","ABSEN"),("kas","💰","KAS"),("jadwal","📅","JADWAL"),("matkul","📚","MATKUL"),("pengumuman","📢","PENGUM."),("sandi","👤","SANDI")]
    for kolom, (p, ikon, label) in zip(st.columns(6), menu):
        kolom.button(f"{ikon}  \n{label}", key=f"menu_{p}", on_click=pergi, args=(p,), use_container_width=True)
    n_hadir = sum(x["status"] == "Hadir" for x in absen_hari_ini)
    n_izin = sum(x["status"] in ("Izin", "Sakit") for x in absen_hari_ini)
    n_alfa = len(NAMA) - n_hadir - n_izin
    persen = round(n_hadir / len(NAMA) * 100)
    md('<div class="h2">Aktivitas Kelas <i>•</i></div>')
    md(f'<div class="duo"><div class="card">💰 Saldo Kas<div class="besar">{format_rp(saldo)}</div><div class="sub">● Terverifikasi</div><div class="baris"><span>Kas Masuk:</span><b class="hijau">{format_rp(total_masuk)}</b></div><div class="baris"><span>Pengeluaran:</span><b class="merah">{format_rp(total_keluar)}</b></div></div>'
       f'<div class="card">✅ Hadir Hari Ini<div class="besar">{n_hadir} / {len(NAMA)}</div><span class="tag y">{persen}% Hadir</span><div class="baris"><span>Hadir:</span><b>{n_hadir} orang</b></div><div class="baris"><span>Izin/Sakit:</span><b>{n_izin} orang</b></div><div class="baris"><span>Alfa/Belum:</span><b>{n_alfa} orang</b></div><div class="bar"><span style="width:{persen}%"></span></div></div></div>')
    a, b = st.columns([3, 2], vertical_alignment="center")
    a.markdown("**Data Kas & Absen Terbaru**")
    b.button("Lihat Semua ›", key="lihat", type="tertiary", on_click=pergi, args=("kas",))
    baris = ""
    for jenis, kelas, tanda, warna in (("Masuk","g","+","hijau"), ("Keluar","r","-","merah")):
        x = next((k for k in reversed(kas_verif) if k["jenis"] == jenis), None)
        if x: baris += f'<div class="item"><span class="tag {kelas}">{"Kas Masuk" if jenis=="Masuk" else "Pengeluaran"}</span><b class="{warna}">{tanda}{format_rp(x["jumlah"])}</b><span>{aman(x["ket"])} - {aman(x["nama"].split()[0].title())}</span><small>{aman(x["tanggal"])}</small></div>'
    if st.session_state.absensi:
        x = st.session_state.absensi[-1]
        baris += f'<div class="item"><span class="tag">Absen Terakhir</span><span>{aman(x["nama"].title())} ({aman(x["status"])})</span><small>{aman(x["tanggal"])}, {aman(x["jam"])}</small></div>'
    md(f'<div class="card">{baris or "Belum ada data."}</div>')
    if role == "bendahara" and kas_pending: st.warning(f"Ada {len(kas_pending)} pembayaran kas menunggu verifikasi.")
    if st.session_state.pengumuman:
        p = st.session_state.pengumuman[-1]
        md(f'<div class="banner">🗓️ <b>{aman(p["tanggal"] or hari)}</b> | 📢 {aman(p["isi"])}</div>')
    with st.container(key="nav_bawah"):
        for kolom, (p, ikon) in zip(st.columns(4), [("beranda","home"),("kas","bar_chart"),("absensi","group"),("sandi","settings")]):
            kolom.button("", icon=f":material/{ikon}:", key=f"nav_{p}", on_click=pergi, args=(p,), use_container_width=True)

def simpan_absen(nama, status, jarak, ket, foto=None):
    jam = sekarang().strftime("%H:%M")
    data = {"tanggal":hari,"nama":nama,"status":status,"jam":jam,"jarak_km":jarak,"keterangan":ket}
    lama = [x for x in st.session_state.absensi if not (x["tanggal"] == hari and x["nama"] == nama)]
    st.session_state.absensi = lama + [{**data, "minggu":minggu_key(hari), "foto":foto}]
    kirim_ke_sheet({**data, "foto_base64": foto["data_url"] if foto else ""}, "ABSENSI")

GPS_HTML = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{margin:0;font-family:"Source Sans Pro",system-ui,sans-serif}
.kotak{background:#FFF8E6;border:1px solid #FBE3A6;border-radius:14px;padding:12px 14px}
.j{color:#B45309;font-weight:800;font-size:15px}.t{color:#475569;font-size:13px;margin:4px 0 10px}
button{width:100%;min-height:42px;border:0;border-radius:10px;color:#fff;font-weight:700;font-size:14px;font-family:inherit;background:linear-gradient(90deg,#2F6BEA,#7C4DDB)}
</style></head><body><div class="kotak"><div class="j">⚠️ Akses Lokasi Diperlukan</div><div class="t" id="t">Izinkan GPS lalu klik lagi jika lokasi belum terbaca</div><button id="b">📍 Izinkan Lokasi / GPS</button></div><script>
function kirim(type, data){ window.parent.postMessage(Object.assign({isStreamlitMessage:true, type:type}, data), "*"); }
function tinggi(){ kirim("streamlit:setFrameHeight", {height: document.body.scrollHeight + 2}); }
var t = document.getElementById("t"), b = document.getElementById("b");
function pesan(s){ t.textContent = s; tinggi(); }
window.addEventListener("message", function(e){ if (e.data.type === "streamlit:render") tinggi(); });
b.onclick = function(){
  if (!navigator.geolocation) return pesan("Browser ini tidak mendukung GPS.");
  pesan("Mencari lokasi...");
  navigator.geolocation.getCurrentPosition(function(p){
    pesan("Lokasi terbaca ✓ (akurasi sekitar " + Math.round(p.coords.accuracy) + " m)");
    kirim("streamlit:setComponentValue", {value:{latitude:p.coords.latitude, longitude:p.coords.longitude}, dataType:"json"});
  }, function(err){
    pesan(err.code === 1 ? "Izin lokasi ditolak. Aktifkan lewat pengaturan situs di browser." : "Lokasi belum terbaca. Nyalakan GPS lalu coba lagi.");
  }, {enableHighAccuracy:true, timeout:15000, maximumAge:0});
};
kirim("streamlit:componentReady", {apiVersion:1}); tinggi();
</script></body></html>"""

@st.cache_resource
def buat_tombol_gps():
    folder = os.path.join(tempfile.gettempdir(), "sikelas_gps")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "index.html"), "w", encoding="utf-8") as f: f.write(GPS_HTML)
    return components.declare_component("sikelas_gps", path=folder)

def hal_absensi():
    kepala("Absensi & Bukti Foto")
    md(f'<div class="card"><div class="sub">KODE ABSEN:</div><div class="baris"><span class="besar">{KODE_ABSEN_PATEN}</span><span><span class="tag g">● Aktif</span></span></div></div>')
    kode = st.text_input("Kode Absen", placeholder="Masukkan kode absen").strip().upper()
    foto = st.camera_input("Ambil foto selfie di kampus")
    if foto is not None: st.success("Foto berhasil diambil ✓")
    loc = buat_tombol_gps()(key="gps", default=None)
    status_saya = next((x["status"] for x in absen_hari_ini if x["nama"] == st.session_state.nama), None)
    if status_saya: st.success(f"Status kehadiranmu hari ini: **{status_saya}**")
    elif st.button("✅ ABSEN DI SINI", type="primary", use_container_width=True):
        if kode != KODE_ABSEN_PATEN: st.error("Kode salah!")
        elif foto is None: st.warning("Foto dulu pakai kamera!")
        elif not loc or loc.get("latitude") is None: st.warning("Lokasi belum terbaca.")
        else:
            jarak = jarak_km(float(loc["latitude"]), float(loc["longitude"]), KAMPUS_LAT, KAMPUS_LON)
            if jarak > RADIUS_KAMPUS_KM: st.error(f"Di luar jangkauan kampus ({jarak:.2f} km).")
            else:
                simpan_absen(st.session_state.nama, "Hadir", round(jarak, 2), "GPS + Foto Kamera Langsung", encode_foto(foto)); st.rerun()
    if role == "ketua":
        with st.expander("👑 Klaim Izin / Alfa (Ketua)"):
            with st.form("klaim_form"):
                target = st.selectbox("Mahasiswa", NAMA); status = st.selectbox("Status", ["Izin","Alfa","Hadir"]); ket = st.text_input("Catatan")
                if st.form_submit_button("Simpan", type="primary", use_container_width=True):
                    simpan_absen(target, status, "-", ket.strip() or f"Diklaim Ketua ({status})"); st.rerun()
    peta = {x["nama"]: x for x in absen_hari_ini}
    data = [{"Tanggal":hari,"Nama":n,"Status":peta[n]["status"] if n in peta else "Belum Absen","Jam":peta[n]["jam"] if n in peta else "-","Keterangan":peta[n]["keterangan"] if n in peta else "-"} for n in NAMA]
    hitung = lambda s: sum(x["Status"] == s for x in data)
    isi = "".join(f'<tr><td>{aman(x["Nama"].title())}</td><td>{aman(x["Jam"])}</td><td>{tag_status(x["Status"])}</td></tr>' for x in data)
    md(f'<div class="card"><b>Tabel Absensi Hari Ini</b><br><span class="tag g">Hadir: {hitung("Hadir")}</span> <span class="tag y">Izin: {hitung("Izin")}</span> <span class="tag r">Alfa: {hitung("Alfa")}</span> <span class="tag x">Belum: {hitung("Belum Absen")}</span><table class="absen"><tr><th>Nama</th><th>Jam</th><th>Status</th></tr>{isi}</table></div>')
    st.download_button("⬇️ Unduh CSV", pd.DataFrame(data).to_csv(index=False).encode("utf-8"), f"absen_{hari}.csv", "text/csv", use_container_width=True)

def tambah_kas(nama, jenis, jumlah, ket, status):
    data = {"tanggal":hari,"nama":nama,"jenis":jenis,"jumlah":int(jumlah),"ket":ket,"status":status}
    st.session_state.kas.append({**data, "minggu":minggu_key(hari)}); kirim_ke_sheet(dict(data), "KAS")

def ubah_status(i, s): st.session_state.kas[i]["status"] = s

def hal_kas():
    kepala("Kas Kelas")
    md(f'<div class="card">💰 Saldo Kas<div class="besar">{format_rp(saldo)}</div><span class="tag g">✔ Terverifikasi</span><div class="baris"><span>Kas Masuk:</span><span>Pengeluaran:</span></div><div class="baris"><b class="hijau">{format_rp(total_masuk)}</b><b class="merah">{format_rp(total_keluar)}</b></div></div>')
    if kas_pending:
        with st.container(border=True):
            st.markdown(f"⏳ **Menunggu Verifikasi ({len(kas_pending)})**")
            for i, x in enumerate(st.session_state.kas):
                if x.get("status") != "Menunggu Verifikasi": continue
                st.markdown(f"**{x['nama'].title()}** · {format_rp(x['jumlah'])} · {x['ket']}")
                if role == "bendahara":
                    a, b = st.columns(2)
                    a.button("✓ Verifikasi", key=f"ver_{i}", on_click=ubah_status, args=(i,"Terverifikasi"), use_container_width=True)
                    b.button("✕ Tolak", key=f"tol_{i}", on_click=ubah_status, args=(i,"Ditolak"), use_container_width=True)
    if role == "bendahara":
        a, b = st.columns(2)
        with a.popover("➕ Catat Kas Masuk", use_container_width=True):
            with st.form("masuk"):
                nm = st.selectbox("Anggota", NAMA + ["KAS UMUM"]); jml = st.number_input("Nominal", 500, step=500, value=2000); ket = st.text_input("Keterangan", "Kas Kelas")
                if st.form_submit_button("Simpan", type="primary"):
                    tambah_kas(nm, "Masuk", jml, ket.strip() or "Kas Masuk", "Terverifikasi"); st.rerun()
        with b.popover("➖ Catat Pengeluaran", use_container_width=True):
            with st.form("keluar"):
                jml = st.number_input("Nominal", 500, step=500, value=10000); ket = st.text_input("Keperluan")
                if st.form_submit_button("Simpan", type="primary"):
                    tambah_kas(st.session_state.nama, "Keluar", jml, ket.strip() or "Pengeluaran", "Terverifikasi"); st.rerun()
    if udah_bayar_hari_ini: st.info("Kas hari ini sudah dikirim.")
    elif st.button("💳 Bayar Kas Rp 2.000", type="primary", use_container_width=True):
        tambah_kas(st.session_state.nama, "Masuk", 2000, "Kas Harian", "Terverifikasi" if role == "bendahara" else "Menunggu Verifikasi"); st.rerun()
    st.markdown("**Riwayat Transaksi Terbaru**")
    for x in list(reversed(st.session_state.kas))[:20]:
        masuk = x["jenis"] == "Masuk"
        md(f'<div class="card"><div class="baris"><span class="tag {"g" if masuk else "r"}">{"Kas Masuk" if masuk else "Pengeluaran"}</span><b class="{"hijau" if masuk else "merah"}">{"" if masuk else "- "}{format_rp(x["jumlah"])}</b></div><div class="sub">{aman(x["ket"])} - {aman(x["nama"].title())} • {aman(x["tanggal"])} • {aman(x["status"])}</div></div>')

def hal_jadwal():
    kepala("Jadwal Kuliah")
    for judul, daftar in (("🗓️ KAMIS — Kuliah Online / Zoom", JADWAL_KAMIS), ("🗓️ SABTU — Kuliah Offline di Kampus", JADWAL_SABTU)):
        st.markdown(f"**{judul}**")
        for j in daftar:
            md(f'<div class="card garis"><div class="baris"><b>{j["Jam"]}</b><span class="tag">{j["Ruang"]}</span></div><b>{aman(j["Matkul"])}</b><div class="sub">{j["Dosen"]}</div></div>')

def hal_matkul():
    kepala("Mata Kuliah & Materi")
    cari = st.text_input("Cari", placeholder="🔍 Cari matkul atau materi...", label_visibility="collapsed").lower()
    saya = [m for m in st.session_state.matkul_tersimpan if m["pemilik"] == st.session_state.nama or role == "ketua"]
    semua = JADWAL_SABTU[:1] + JADWAL_KAMIS + JADWAL_SABTU[1:]
    nama_jadwal = {j["Matkul"] for j in semua}
    semua = semua + [{"Hari":m["hari"],"Jam":m["jam"],"Matkul":m["matkul"],"Dosen":m["dosen"],"Ruang":m["ruang"]} for m in saya if m["matkul"] not in nama_jadwal]
    for i, j in enumerate(semua):
        catatan = [m for m in saya if m["matkul"] == j["Matkul"]]
        berkas = [f for m in catatan for f in m["files"]]
        if cari and cari not in " ".join([j["Matkul"], j["Dosen"]] + [f["name"] for f in berkas]).lower(): continue
        with st.container(border=True):
            warna = "g" if j["Hari"] == "SABTU" else ""
            md(f'<span class="tag {warna}">{aman(j["Hari"])} • {aman(j["Jam"])}</span><br><b>{aman(j["Matkul"])}</b><div class="sub">Dosen: {aman(j["Dosen"])} • {aman(j["Ruang"])}</div>')
            for m in catatan:
                if m["catatan"]: st.caption(m["catatan"])
            for n, f in enumerate(berkas):
                st.download_button(f"📎 {f['name']}", f["data"], f["name"], f["mime"], key=f"dl_{i}_{n}")
    with st.expander("➕ Tambah Matkul / Tugas"):
        opsi = [j["Matkul"] for j in JADWAL_SABTU + JADWAL_KAMIS] + ["Custom / Lainnya"]
        pilih = st.selectbox("Mata kuliah", opsi)
        with st.form("matkul_form", clear_on_submit=True):
            if pilih == "Custom / Lainnya":
                h = st.selectbox("Hari", ["SENIN","SELASA","RABU","KAMIS","JUMAT","SABTU"]); jm = st.text_input("Jam"); nm = st.text_input("Nama Matkul"); ds = st.text_input("Dosen"); rg = st.text_input("Ruang / Link")
            else:
                b = next(j for j in JADWAL_SABTU + JADWAL_KAMIS if j["Matkul"] == pilih)
                h, jm, nm, ds, rg = b["Hari"], b["Jam"], b["Matkul"], b["Dosen"], b["Ruang"]
            cat = st.text_area("Catatan / Tugas"); up = st.file_uploader("Upload File", accept_multiple_files=True, type=["pdf","doc","docx","ppt","pptx","xls","xlsx","txt","csv","jpg","jpeg","png","webp","zip"])
            if st.form_submit_button("Simpan", type="primary", use_container_width=True):
                if not nm.strip(): st.error("Nama matkul wajib diisi.")
                else:
                    lampiran = [{"name":f.name,"mime":f.type or "application/octet-stream","data":f.getvalue()} for f in up or [] if len(f.getvalue()) <= 10*1024*1024]
                    st.session_state.matkul_tersimpan.append({"pemilik":st.session_state.nama,"hari":h,"jam":jm,"matkul":nm.strip(),"dosen":ds,"ruang":rg,"catatan":cat.strip(),"files":lampiran}); st.rerun()

def hal_pengumuman():
    kepala("📢 Pengumuman Kelas")
    tab = st.segmented_control("Kategori", ["Semua","Penting","Akademik","Kas"], default="Semua", label_visibility="collapsed") or "Semua"
    if role == "ketua":
        with st.form("posting", clear_on_submit=True):
            st.markdown("👑 **Buat Pengumuman Baru**")
            isi = st.text_area("Isi", placeholder="Tulis pengumuman kelas di sini...", label_visibility="collapsed")
            kat = st.selectbox("Kategori", ["Penting","Akademik","Kas"])
            if st.form_submit_button("Posting", type="primary") and isi.strip():
                data = {"tanggal":hari,"isi":isi.strip(),"oleh":f"{st.session_state.nama.title()} (Ketua)","kategori":kat}
                st.session_state.pengumuman.append(data); kirim_ke_sheet({**data, "judul":"Pengumuman"}, "PENGUMUMAN"); st.rerun()
    for p in reversed(st.session_state.pengumuman):
        if tab != "Semua" and p["kategori"] != tab: continue
        kaki = " • ".join(x for x in (p["tanggal"], p["oleh"] and "Oleh: " + p["oleh"]) if x)
        md(f'<div class="card garis">📢 {aman(p["isi"])}<div class="sub">{aman(kaki)}</div></div>')
    if st.button("🔄 Refresh", use_container_width=True): st.session_state.pengumuman = load_pengumuman(); st.rerun()

def hal_sandi():
    kepala("👤 Profil & Keamanan")
    nama = st.session_state.nama
    inisial = "".join(x[0] for x in nama.split()[:2])
    md(f'<div class="card" style="text-align:center"><div class="avatar">{aman(inisial)}</div><div class="judul">{aman(nama)}</div><span class="tag y">{role_info["badge"]}</span><div class="sub">Mahasiswa ITB Vinus Bogor</div><div class="sub hijau">● Akun Terverifikasi • {role_info["label"]}</div></div>')
    with st.form("ganti_sandi"):
        st.markdown("🔑 **Ganti Sandi**")
        lama = st.text_input("Sandi Lama", type="password"); baru = st.text_input("Sandi Baru", type="password", placeholder="Minimal 4 karakter"); ulang = st.text_input("Ulangi Sandi Baru", type="password")
        if st.form_submit_button("💾 SIMPAN SANDI BARU", type="primary", use_container_width=True):
            users, _ = load_users_fresh()
            if lama.strip() != users.get(normal_nama(nama)): st.error("Sandi lama salah!")
            elif len(baru.strip()) < 4: st.error("Sandi baru minimal 4 karakter!")
            elif baru.strip() != ulang.strip(): st.error("Sandi baru tidak sama!")
            else:
                kirim_ke_sheet({"nama":normal_nama(nama),"sandi_baru":baru.strip(),"action":"ganti_sandi"}, "USERS"); st.success("Sandi baru dikirim ke Sheet.")
    st.info("**Keamanan Akun**: pastikan sandi kuat dan tidak dibagikan ke orang lain.")
    if st.button("🔄 Refresh Data dari Sheet", use_container_width=True):
        st.session_state.absensi = load_absensi_dari_sheet(); st.session_state.kas = load_kas_dari_sheet(); st.session_state.pengumuman = load_pengumuman(); st.rerun()
    if st.button("🚪 Logout", type="primary", use_container_width=True):
        st.session_state.login = False; st.session_state.nama = ""; pergi("beranda"); st.rerun()

init_state(); inject_css()
if not st.session_state.login:
    md(f'<div style="text-align:center;margin-top:20px"><img src="{LOGO_URL}" width="140" style="border-radius:28px"><div style="font-size:40px;font-weight:900;letter-spacing:4px">SIKELAS</div><div class="sub">Sistem Informasi Kelas • Kelompok 5 - ITB Vinus Bogor</div></div>')
    with st.form("login_form"):
        st.markdown("**Selamat Datang!**")
        nama = st.text_input("Nama", placeholder="Masukkan nama Anda"); sandi = st.text_input("Sandi", type="password", placeholder="Masukkan sandi Anda")
        if st.form_submit_button("MASUK  →", type="primary", use_container_width=True):
            users, roles = load_users_fresh(); n = normal_nama(nama)
            if n in users and users[n] == sandi.strip():
                st.session_state.login = True; st.session_state.nama = n; pergi("beranda"); st.rerun()
            else: st.error("Nama atau sandi salah.")
    st.stop()

role_info = deteksi_role(st.session_state.nama); role = role_info["role"]
hari = sekarang().strftime("%d-%m-%Y")
kas_verif = [x for x in st.session_state.kas if x.get("status","Terverifikasi") == "Terverifikasi"]
kas_pending = [x for x in st.session_state.kas if x.get("status") == "Menunggu Verifikasi"]
total_masuk = SALDO_AWAL + sum(x["jumlah"] for x in kas_verif if x["jenis"] == "Masuk")
total_keluar = sum(x["jumlah"] for x in kas_verif if x["jenis"] != "Masuk")
saldo = total_masuk - total_keluar
absen_hari_ini = [x for x in st.session_state.absensi if x["tanggal"] == hari]
udah_bayar_hari_ini = any(x["nama"] == st.session_state.nama and x["tanggal"] == hari and x["jenis"] == "Masuk" and x.get("status") != "Ditolak" for x in st.session_state.kas)
{"beranda":hal_beranda,"absensi":hal_absensi,"kas":hal_kas,"jadwal":hal_jadwal,"matkul":hal_matkul,"pengumuman":hal_pengumuman,"sandi":hal_sandi}.get(st.session_state.page, hal_beranda)()
