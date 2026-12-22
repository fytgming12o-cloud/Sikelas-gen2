import base64
import html
import math
import re
import time
from datetime import datetime
from zoneinfo import ZoneInfo
import os
import tempfile
import pandas as pd
import streamlit as st
import requests
import streamlit.components.v1 as components

SHEET_ID = "1zXcZ3UH8XYi_52kttomd1YtRXUTGdTzt26TDiuAD1Fc"
FOLDER_ID = "1VtGMcLOxDeGBKDlRVFR1YmrmM7zDrrzo"
APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbzIZuKzc34Tg1sbg0Crve7xn1-E595psSphxdcAZh6OHeWoo-Le7GT9Gws4jjeiW0_o/exec"

# LOGO FIX - GAK PAKE .COM LAGI!
LOGO_URL = "https://i.ibb.co/bjzH74Xh/logo.jpg"
LOGO_DATA = "data:image/jpeg;base64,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"
st.set_page_config(page_title="SIKELAS", page_icon=("static/ikon-192.png" if os.path.exists("static/ikon-192.png") else LOGO_URL), layout="centered")

def sekarang(): return datetime.now(ZoneInfo("Asia/Jakarta"))
def aman(x): return html.escape(str(x))

IKON_JS = """<script>
(function () {
  var wins = [];
  try { wins.push(window.parent); } catch (e) {}
  try { if (window.top !== window.parent) wins.push(window.top); } catch (e) {}
  wins.forEach(function (w) {
    try {
      var d = w.document, o = w.location.origin, head = d.head;
      d.title = "SIKELAS";
      d.querySelectorAll('link[rel~="icon"],link[rel="shortcut icon"],link[rel="apple-touch-icon"],link[rel="manifest"],meta[name="theme-color"]').forEach(function (n) { n.remove(); });
      function link(rel, href, sizes, type) {
        var l = d.createElement("link"); l.rel = rel; l.href = href;
        if (sizes) l.setAttribute("sizes", sizes); if (type) l.type = type; head.appendChild(l);
      }
      var base = o + "/app/static/";
      link("icon", base + "ikon-192.png", "192x192", "image/png");
      link("apple-touch-icon", base + "ikon-180.png", "180x180");
      var start = (function () { try { return w.top.location.href.split("?")[0].split("#")[0]; } catch (e) { return o + "/"; } })();
      var m = { name: "SIKELAS", short_name: "SIKELAS", description: "Sistem Informasi Kelas",
                start_url: start, scope: start, display: "standalone", background_color: "#0A1020", theme_color: "#0A1020",
                icons: [{ src: base + "ikon-192.png", sizes: "192x192", type: "image/png", purpose: "any" },
                        { src: base + "ikon-512.png", sizes: "512x512", type: "image/png", purpose: "any" }] };
      link("manifest", w.URL.createObjectURL(new w.Blob([JSON.stringify(m)], { type: "application/manifest+json" })));
      var t = d.createElement("meta"); t.name = "theme-color"; t.content = "#0A1020"; head.appendChild(t);
    } catch (e) {}
  });
})();
</script>"""

def pasang_ikon_layar():
    components.html(IKON_JS, height=0)

def kirim_ke_sheet(data_dict, sheet_tujuan):
    try:
        data_dict['sheet'] = sheet_tujuan
        data_dict['folder_id'] = FOLDER_ID
        r = requests.post(APPS_SCRIPT_URL, json=data_dict, timeout=25)
        return r.json()
    except Exception: return None

@st.cache_data(ttl=15, show_spinner=False)
def load_sheet_fresh(sheet_name):
    try:
        url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
        df = pd.read_csv(url)
        df.columns = [str(c).strip().lower() for c in df.columns]
        return df
    except Exception as e:
        df = pd.DataFrame(); df.attrs["error"] = str(e)[:200]; return df

BULAN_ID = {"januari":"January","februari":"February","maret":"March","mei":"May","juni":"June","juli":"July","agustus":"August","oktober":"October","desember":"December","agu":"Aug","okt":"Oct","des":"Dec"}
HARI_NAMA = ("senin","selasa","rabu","kamis","jumat","jum'at","sabtu","minggu","monday","tuesday","wednesday","thursday","friday","saturday","sunday")
FORMAT_TGL = ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%m/%d/%Y", "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y", "%d-%b-%Y")
def norm_tgl(s):
    t = re.sub(r"(?<=\d)T(?=\d)", " ", str(s).strip())
    for h in HARI_NAMA:
        if t.lower().startswith(h): t = t[len(h):].lstrip(" ,"); break
    kata = [w for w in t.split() if ":" not in w and w.upper() not in ("AM", "PM", "Z")]
    t = " ".join(BULAN_ID.get(w.lower().strip(","), w) for w in kata)
    for f in FORMAT_TGL:
        try: return datetime.strptime(t, f).strftime("%d-%m-%Y")
        except ValueError: pass
    return str(s).strip()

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
        tgl=norm_tgl(r.get("tanggal",""))
        hasil.append({"tanggal":tgl,"minggu":minggu_key(tgl) if tgl else "","nama":normal_nama(r.get("nama","")),"status":str(r.get("status","Hadir")),"jam":str(r.get("jam","")),"jarak_km":str(r.get("jarak_km","")),"keterangan":str(r.get("keterangan","")),"foto":None})
    return hasil

def load_kas_dari_sheet():
    df = load_sheet_fresh("KAS")
    if df.empty: return []
    hasil=[]
    for _, r in df.iterrows():
        try: jml=int(float(str(r.get("jumlah",0)).replace(",","").replace("Rp","").strip()))
        except: jml=0
        tgl=norm_tgl(r.get("tanggal",""))
        ket_val=r.get("keterangan","")
        if str(ket_val).strip()=="" or str(ket_val)=="nan": ket_val=r.get("ket","")
        hasil.append({"tanggal":tgl,"minggu":minggu_key(tgl) if tgl else "","nama":normal_nama(r.get("nama","")),"jenis":str(r.get("jenis","Masuk")),"jumlah":jml,"ket":str(ket_val),"status":str(r.get("status","Terverifikasi"))})
    return hasil

USERS_FRESH, ROLES_FRESH = load_users_fresh()
SALDO_AWAL=0; RADIUS_KAMPUS_KM=1.0; KAMPUS_LAT=-6.575883; KAMPUS_LON=106.650615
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

def load_profil_sheet():
    df = load_sheet_fresh("PROFIL"); hasil = {}
    if not df.empty and "nama" in df.columns:
        for _, r in df.iterrows():
            n = normal_nama(r.get("nama", ""))
            if n: hasil[n] = {"nim": "" if pd.isna(r.get("nim")) else str(r.get("nim")).removesuffix(".0"), "email": "" if pd.isna(r.get("email")) else str(r.get("email")), "foto": (str(r.get("foto")).strip() if str(r.get("foto")).strip().startswith("https://drive.google.com/") else None)}
    return hasil

def init_state()->None:
    awal = {"ROLES": lambda: dict(ROLE_DEFAULT), "kode_absen": lambda: KODE_ABSEN_PATEN, "login": lambda: False, "nama": lambda: "",
            "absensi": load_absensi_dari_sheet, "kas": load_kas_dari_sheet,
            "matkul_tersimpan": lambda: [{"pemilik":"FITRA RAMDAN","hari":"SABTU","jam":"08.00 - 09.00","matkul":"Dasar-Dasar Pemrograman","dosen":"Niko Sasvito, M.Kom.","ruang":"RUANG 4","catatan":"Latihan IDLE & enumerate","files":[]}],
            "pengumuman": load_pengumuman, "show_welcome": lambda: False, "page": lambda: "beranda", "profil": load_profil_sheet}
    for k, f in awal.items():
        if k not in st.session_state: st.session_state[k] = f()
    st.session_state.ROLES["FITRA RAMDAN"] = "ketua"; st.session_state.ROLES["SITI ZAHROTUNNAJIAH"] = "bendahara"

WARNA_MENU = {"absensi":"#E24B4B","kas":"#D99A1C","jadwal":"#7C5CE6","matkul":"#1FA58A","pengumuman":"#3B82F6","sandi":"#6B7280"}
def md(s): st.markdown(s, unsafe_allow_html=True)
def pergi(p): st.session_state.page = p

def inject_css():
    css = """
[data-testid="stHeader"],[data-testid="stToolbar"],footer{display:none!important}
.stApp{background:radial-gradient(circle at 85% 8%,rgba(109,93,246,.45),transparent 42%),linear-gradient(180deg,#0B1030,#101A42 55%,#17143A)!important;color:#E8EEFA}
.block-container{max-width:480px!important;padding:14px 14px 130px!important}
[data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:8px!important}
[data-testid="stColumn"]{min-width:0!important}
.sub{font-size:12px;color:#8FA0BC}
.top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px}
.brand{display:flex;gap:10px;align-items:center}
.ikon{width:44px;height:44px;border-radius:12px;object-fit:cover}
.judul{font-size:20px;font-weight:800;line-height:1.1}
.kanan{display:flex;gap:10px;align-items:center;font-size:20px}
.ava{border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;flex:none;border:2px solid rgba(255,255,255,.18)}
.sapa{font-size:24px;font-weight:800;margin:6px 0 0}.sapa+div{margin-bottom:8px}
.card{background:rgba(22,31,52,.92);border:1px solid #243452;border-radius:16px;padding:14px;margin-bottom:8px;box-shadow:0 6px 18px rgba(0,0,0,.25)}
.hero{background:linear-gradient(135deg,#3B2F9E,#2A4BB8);border:0;display:flex;align-items:center;justify-content:space-between;gap:10px}
.hero .besar{font-size:26px}.hero .bar{background:rgba(255,255,255,.25)}
.ring{--p:0;width:78px;height:78px;border-radius:50%;background:conic-gradient(#A5B4FF calc(var(--p)*1%),rgba(255,255,255,.2) 0);display:flex;align-items:center;justify-content:center;position:relative;flex:none}
.ring::before{content:"";position:absolute;inset:8px;border-radius:50%;background:#33359F}
.ring b{position:relative;font-size:17px}
.besar{font-size:24px;font-weight:800;margin:4px 0}
.baris{display:flex;justify-content:space-between;align-items:center;gap:6px;font-size:12px;margin-top:3px}
.hijau{color:#4ADE80}.merah{color:#F87171}.kuning{color:#FBBF24}
.tag{display:inline-block;border-radius:999px;padding:2px 9px;font-size:11px;font-weight:700;background:rgba(96,165,250,.16);color:#7DB4FF}
.tag.g{background:rgba(34,197,94,.16);color:#4ADE80}.tag.r{background:rgba(248,113,113,.16);color:#F87171}.tag.y{background:rgba(251,191,36,.16);color:#FBBF24}.tag.x{background:rgba(148,163,184,.16);color:#A8B5CA}
.bar{height:7px;background:#26334D;border-radius:9px;margin-top:9px}.bar span{display:block;height:7px;background:#34D399;border-radius:9px}
.kotak3{display:flex;gap:8px}.kotak3>div{flex:1;text-align:center;border-radius:12px;padding:10px 4px;background:#17233D;border:1px solid #243452}
.kotak3 b{display:block;font-size:24px}.kotak3 span{font-size:11px;color:#8FA0BC}
.item{display:flex;gap:10px;align-items:center;font-size:13px;padding:8px 0;border-bottom:1px solid #243452}.item:last-child{border:0}
.item .isi{flex:1;min-width:0}.item small{color:#8FA0BC;display:block;font-size:11px}
.kelas{border-left:4px solid var(--w,#6D5DF6)}
.garis{border-left:4px solid #3B82F6}
.file{background:#0F1830;border:1px solid #243452;border-radius:10px;padding:7px 10px;font-size:12px;margin-top:6px}
.hdr{font-size:15px;font-weight:700;margin:14px 0 6px}
.frame{width:96px;height:96px;margin:4px auto 10px;border-radius:50%;padding:3px;background:linear-gradient(135deg,#38BDF8,#8B5CF6);display:flex}
.frame .ava{width:100%!important;height:100%!important;font-size:30px!important;border:0}
.stButton button,[data-testid="stFormSubmitButton"] button,.stDownloadButton button{border-radius:12px!important;min-height:44px;font-weight:700}
button[kind="primary"],button[kind="primaryFormSubmit"]{background:linear-gradient(90deg,#3B6FE8,#8B5CF6)!important;color:#fff!important;border:0!important}
[data-testid="stForm"]{background:rgba(22,31,52,.92);border:1px solid #243452!important;border-radius:16px}
.st-key-nav_bawah{position:fixed!important;bottom:0;left:50%;transform:translateX(-50%);width:100%!important;max-width:480px;background:#0E1630;border-top:1px solid #243452;padding:6px 8px 12px;z-index:999999}
.st-key-nav_bawah [data-testid="stHorizontalBlock"]{align-items:center}
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stNumberInput"] input,[data-baseweb="select"]>div{background:#131C30!important;color:#E8EEFA!important;border-color:#243452!important;border-radius:12px!important}
.stApp label,.stApp [data-testid="stWidgetLabel"] p,.stApp [data-testid="stCaptionContainer"],.stApp [data-testid="stMarkdownContainer"]{color:#E8EEFA}
[data-testid="stExpander"] details,[data-testid="stFileUploaderDropzone"]{background:#131C30!important;border-color:#243452!important;color:#E8EEFA}
button[kind="secondary"]{background:#1B2744!important;color:#E8EEFA!important;border:1px solid #2B3B5E!important}
button[kind="tertiary"]{color:#9DB4FF!important}
"""
    css += '''
.orang{display:flex;gap:10px;justify-content:space-between;margin-top:12px}.orang>div{flex:1;text-align:center;min-width:0}
.nm{font-size:13px;margin-top:6px;color:#E8EEFA}
.pil{display:inline-block;background:rgba(248,113,113,.14);color:#F87171;border-radius:8px;padding:2px 6px;font-size:10px;margin-top:4px;white-space:nowrap}
.dot{position:absolute;top:0;right:0;width:13px;height:13px;border-radius:50%;background:#EF4444;border:2px solid #131C30}
.kode{width:46px;height:46px;border-radius:12px;background:#2B2F7A;color:#A5B4FF;display:flex;align-items:center;justify-content:center;font-weight:800;flex:none}
.tag.p{background:rgba(139,92,246,.22);color:#C4B5FD}
.kelas.sorot{border-color:#7C5CE6;box-shadow:0 0 0 1px #7C5CE6,0 0 18px rgba(124,92,230,.35)}
.kodebar{display:flex;justify-content:space-between;align-items:center;background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.35);color:#4ADE80;border-radius:12px;padding:12px 14px;margin-bottom:10px;font-size:14px}
.item.big{padding:12px 0}.item.big b{font-size:16px}.item.big small{font-size:13px}.kanan2{text-align:right}
.garis2{height:1px;background:#243452;margin:8px 0}.duo2{display:flex;gap:12px}.duo2>div{flex:1}.pisah{flex:none!important;width:1px;background:#243452}
[class*="st-key-kartu_"]{background:rgba(22,31,52,.92);border:1px solid #243452;border-radius:16px;padding:14px;margin-bottom:8px}
.stApp [class*="st-key-ver_"] button{background:rgba(34,197,94,.14)!important;color:#4ADE80!important;border:1px solid #166534!important}
.stApp [class*="st-key-tol_"] button{background:rgba(239,68,68,.14)!important;color:#F87171!important;border:1px solid #7F1D1D!important}
.stDownloadButton button{background:#0F1830!important;border:1px solid #243452!important;color:#E8EEFA!important;justify-content:flex-start!important;font-weight:600!important}
[data-testid="stFormSubmitButton"]{display:flex;justify-content:flex-end}
.frame{width:124px;height:124px;box-shadow:0 0 28px rgba(99,102,241,.55)}
.st-key-foto_profil{margin:-24px auto 6px;max-width:170px}
.st-key-foto_profil [data-testid="stFileUploaderDropzone"]{background:transparent!important;border:0!important;padding:0!important;justify-content:center}
.st-key-foto_profil [data-testid="stFileUploaderDropzoneInstructions"],.st-key-foto_profil [data-testid="stFileUploaderFile"]{display:none!important}
.st-key-foto_profil [data-testid="stFileUploaderDropzone"] button{font-size:0!important;background:linear-gradient(90deg,#3B6FE8,#8B5CF6)!important;color:#fff!important;border:0!important;border-radius:999px!important;padding:6px 16px!important;min-height:0!important}
.st-key-foto_profil [data-testid="stFileUploaderDropzone"] button::after{content:"📷 Ganti Foto";font-size:13px;font-weight:700}
'''
    from urllib.parse import quote
    for p, (ikon, w) in {"absensi":("📋","#E24B4B"),"kas":("💰","#D99A1C"),"jadwal":("📅","#7C5CE6"),"matkul":("📚","#1FA58A"),"pengumuman":("📢","#3B82F6"),"sandi":("👤","#6B7280")}.items():
        css += f'.stApp .st-key-btn_{p} button{{background:{w}!important;border:0!important;width:100%!important;height:84px!important;flex-direction:column!important;gap:4px;border-radius:16px!important;box-shadow:0 6px 14px rgba(0,0,0,.3)}}.stApp .st-key-btn_{p} button::before{{content:url("data:image/svg+xml,{quote(svg_menu(p))}");width:30px;height:30px;line-height:0}}.stApp .st-key-btn_{p} button p{{font-size:12px!important;font-weight:800;color:#fff!important}}'
    aktif = st.session_state.get("page", "beranda")
    for p, jalur in IKON_NAV.items():
        warna = "#60A5FA" if aktif == p else "#8FA0BC"
        svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24' fill='none' stroke='{warna}' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'>{jalur.replace(chr(34), chr(39))}</svg>"
        css += f'.stApp .st-key-nvb_{p} button{{flex-direction:column!important;gap:2px;height:58px!important;padding:0!important;background:transparent!important;border:0!important}}.stApp .st-key-nvb_{p} button::before{{content:url("data:image/svg+xml,{quote(svg)}");width:24px;height:24px;line-height:0}}.stApp .st-key-nvb_{p} button p{{font-size:11px!important;color:{warna}!important}}'
    css += '.stApp .st-key-nvb_absensi{display:flex;justify-content:center}.stApp .st-key-nvb_absensi button{width:54px!important;height:54px!important;border-radius:50%!important;background:linear-gradient(135deg,#6D5DF6,#8B5CF6)!important;box-shadow:0 6px 18px rgba(109,93,246,.55)}.stApp .st-key-nvb_absensi button::before{content:none}.stApp .st-key-nvb_absensi button p{font-size:30px!important;color:#fff!important;line-height:1}'
    css += '.stApp input::placeholder,.stApp textarea::placeholder{color:#7F90AD!important;opacity:1}[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"]{background:#131C30!important;border-color:#243452!important;border-radius:12px!important}'
    md(f"<style>{css}</style>")

WARNA_AVA = ["#2563EB","#7C3AED","#DB2777","#EA580C","#0D9488","#CA8A04","#4F46E5"]
def avatar(nama, ukuran=38):
    n = normal_nama(str(nama).split(" (")[0])
    foto = st.session_state.profil.get(n, {}).get("foto")
    if foto and not foto.startswith(("data:image/", "https://drive.google.com/")): foto = None
    gaya = f"width:{ukuran}px;height:{ukuran}px;font-size:{int(ukuran*.38)}px"
    if foto: return f'<img class="ava" style="{gaya};object-fit:cover" src="{aman(foto)}">'
    ini = "".join(x[0] for x in n.split()[:2]) or "?"
    return f'<div class="ava" style="{gaya};background:{WARNA_AVA[sum(map(ord, n)) % len(WARNA_AVA)]}">{aman(ini)}</div>'

def brand(sub="Sistem Informasi Kelas"):
    return f'<div class="brand"><svg width="38" height="44" viewBox="0 0 38 44"><defs><linearGradient id="gs" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8BD8FF"/><stop offset="1" stop-color="#2F5BEA"/></linearGradient></defs><text x="19" y="37" text-anchor="middle" font-family="Arial Black,Arial,sans-serif" font-weight="900" font-size="46" fill="url(#gs)">S</text></svg><div><div class="judul" style="letter-spacing:1px">SIKELAS</div><div class="sub" style="letter-spacing:1.5px;text-transform:uppercase;font-size:10px">{sub}</div></div></div>'

def kepala(judul):
    a, b = st.columns([1, 6], vertical_alignment="center")
    a.button("←", key="kembali", type="tertiary", on_click=pergi, args=("beranda",))
    b.markdown(f"### {judul}")

def tag_status(s):
    return f'<span class="tag {dict(Hadir="g", Izin="y", Sakit="y", Alfa="r").get(s, "r")}">{aman(s)}</span>'

def svg_menu(p):
    return f"<svg xmlns='http://www.w3.org/2000/svg' width='30' height='30' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'>{IKON_MENU[p].replace(chr(34), chr(39))}</svg>"

IKON_NAV = {
 "beranda": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
 "jadwal": '<path d="M12 6c-2-1.5-5-2-8-2v14c3 0 6 .5 8 2 2-1.5 5-2 8-2V4c-3 0-6 .5-8 2z"/><path d="M12 6v14"/>',
 "matkul": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4h6v3H9z"/><path d="M9 12h6M9 16h6"/>',
 "sandi": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>'}

IKON_MENU = {
 "absensi": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M9 15l2 2 4-4"/>',
 "kas": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/>',
 "jadwal": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M8 14h.01M12 14h.01M16 14h.01"/>',
 "matkul": IKON_NAV["jadwal"],
 "pengumuman": '<path d="M3 11v2a1 1 0 0 0 1 1h2l5 4V6L6 10H4a1 1 0 0 0-1 1z"/><path d="M15 9a4 4 0 0 1 0 6M18 7a7 7 0 0 1 0 10"/>',
 "sandi": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'}

def nav_bawah():
    with st.container(key="nav_bawah"):
        item = [("beranda","Beranda"),("jadwal","Kelas"),("absensi","＋"),("matkul","Tugas"),("sandi","Profil")]
        for kolom, (p, label) in zip(st.columns(5), item):
            kolom.button(label, key=f"nvb_{p}", type="tertiary", on_click=pergi, args=(p,), use_container_width=(p != "absensi"))

def menit(s):
    j, m = s.strip().split("."); return int(j) * 60 + int(m)
def sedang_berlangsung(j):
    now = sekarang()
    if now.weekday() != {"KAMIS": 3, "SABTU": 5}.get(j["Hari"], -1): return False
    try: a, b = j["Jam"].split("-"); return menit(a) <= now.hour * 60 + now.minute < menit(b)
    except Exception: return False

def kartu_kelas(j, warna="#6D5DF6", status=None):
    pill = {"berlangsung": '<span class="tag p">● Berlangsung</span>', "berikutnya": '<span class="tag">● Berikutnya</span>'}.get(status, "")
    sorot = " sorot" if status == "berlangsung" else ""
    return f'<div class="card kelas{sorot}" style="--w:{warna}"><div class="baris"><b style="font-size:21px">{aman(j["Jam"])}</b>{pill}</div><div style="font-size:18px;font-weight:700;margin-top:2px">{aman(j["Matkul"])}</div><div class="sub">{aman(j["Dosen"])}</div></div>'

def kartu_hari_ini(j):
    return f'<div class="card" style="display:flex;align-items:center;gap:12px"><div class="kode">&lt;/&gt;</div><div style="flex:1;min-width:0"><b style="font-size:16px">{aman(j["Matkul"])}</b><div class="sub">{aman(j["Jam"].replace(".", ":"))} • {aman(j["Ruang"])}</div></div><span style="color:#8FA0BC;font-size:24px">›</span></div>'

def status_jadwal(daftar):
    now = sekarang(); hasil = []; ada = False
    for j in daftar:
        if sedang_berlangsung(j): hasil.append("berlangsung"); continue
        try: mulai = menit(j["Jam"].split("-")[0])
        except Exception: mulai = None
        hari_ini = now.weekday() == {"KAMIS": 3, "SABTU": 5}.get(j["Hari"], -1)
        if hari_ini and mulai is not None and mulai > now.hour * 60 + now.minute and not ada: hasil.append("berikutnya"); ada = True
        else: hasil.append(None)
    return hasil

def baris_orang(nama, sub, kanan):
    return f'<div class="item big">{avatar(nama, 48)}<div class="isi"><b>{aman(nama.title())}</b><small>{aman(sub)}</small></div><div class="kanan2">{kanan}</div></div>'

def daftar_orang(judul, daftar, pill):
    isi = "".join(f'<div><div style="position:relative;width:52px;margin:0 auto">{avatar(n, 52)}<i class="dot"></i></div><div class="nm">{aman(n.split()[0].title())}</div><span class="pil">{pill}</span></div>' for n in daftar[:4])
    lebih = f'<div class="sub" style="margin-top:8px">+{len(daftar)-4} lainnya</div>' if len(daftar) > 4 else ""
    md(f'<div class="card"><b>{judul}</b><div class="orang">{isi or "<span class=sub>Semua sudah ✅</span>"}</div>{lebih}</div>')

def hal_beranda():
    nama = st.session_state.nama; depan = nama.split()[0].title(); n = len(NAMA)
    md(f'<div class="top">{brand()}<div class="kanan">🔔 {avatar(nama, 38)}</div></div>')
    md(f'<div class="sapa">Halo, {aman(depan)} {role_info["badge"].split()[0]}</div><div class="sub">Siap kelas hari ini?<br>Cek kas & tugasmu.</div>')
    cari = st.text_input("Cari", key="cari", placeholder="🔍 Cari kelas, materi, tugas...", label_visibility="collapsed").strip().lower()
    if cari:
        hit = [j for j in JADWAL_KAMIS + JADWAL_SABTU if cari in f'{j["Matkul"]} {j["Dosen"]}'.lower()]
        for j in hit: md(kartu_kelas(j))
        for m in st.session_state.matkul_tersimpan:
            for f in m["files"]:
                if cari in f["name"].lower(): md(f'<div class="card">📎 {aman(f["name"])}<div class="sub">{aman(m["matkul"])}</div></div>')
        if not hit: st.caption("Tidak ada hasil.")
        return
    n_hadir = sum(x["status"] == "Hadir" for x in absen_hari_ini); n_izin = sum(x["status"] in ("Izin","Sakit") for x in absen_hari_ini)
    n_alfa = n - n_hadir - n_izin; persen = round(n_hadir / n * 100)
    md(f'<div class="card hero"><div style="flex:1;min-width:0"><div class="besar">{n_hadir} dari {n}</div><div class="sub" style="color:#C7D2FE">Siswa hadir hari ini</div><div class="bar"><span style="width:{persen}%"></span></div><div class="baris" style="justify-content:flex-start;gap:16px;color:#C7D2FE;margin-top:8px"><span>🟢 Hadir {n_hadir}</span><span>🟡 Izin {n_izin}</span><span>🔴 Alfa {n_alfa}</span></div></div><div class="ring" style="--p:{persen}"><b>{persen}%</b></div></div>')
    menu = [("absensi","📋","Absen"),("kas","💰","Kas"),("jadwal","📅","Jadwal"),("matkul","📚","Matkul"),("pengumuman","📢","Pengum."),("sandi","👤","Sandi")]
    for baris in (menu[:3], menu[3:]):
        for kolom, (p, ikon, label) in zip(st.columns(3), baris):
            kolom.button(label, key=f"btn_{p}", on_click=pergi, args=(p,), use_container_width=True)
    if role == "bendahara" and kas_pending: st.warning(f"Ada {len(kas_pending)} pembayaran kas menunggu verifikasi.")
    md('<div class="hdr">Belum Bayar Kas & Belum Absen Hari Ini</div>')
    sudah_bayar = {x["nama"] for x in st.session_state.kas if x["tanggal"] == hari and x["jenis"] == "Masuk" and x.get("status") != "Ditolak"}
    daftar_orang("<span class='merah'>⚠️</span> Belum Bayar Kas", [x for x in NAMA if x not in sudah_bayar], "Belum bayar")
    sudah_absen = {x["nama"] for x in absen_hari_ini}
    daftar_orang("<span class='merah'>❌</span> Belum Absen Hari Ini", [x for x in NAMA if x not in sudah_absen], "Belum absen")
    wd = sekarang().weekday()
    if wd == 3: judul, daftar = "Kelas Hari Ini", JADWAL_KAMIS
    elif wd == 5: judul, daftar = "Kelas Hari Ini", JADWAL_SABTU
    elif wd == 4: judul, daftar = "Kelas Berikutnya (Sabtu)", JADWAL_SABTU
    else: judul, daftar = "Kelas Berikutnya (Kamis)", JADWAL_KAMIS
    a, b = st.columns([3, 2], vertical_alignment="center"); a.markdown(f"**{judul}**"); b.button("Lihat Semua ›", key="lihat", type="tertiary", on_click=pergi, args=("jadwal",))
    for j in daftar[:2]: md(kartu_hari_ini(j))

GPS_HTML = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{margin:0;font-family:"Source Sans Pro",system-ui,sans-serif}
button{width:100%;min-height:48px;border:0;border-radius:12px;color:#fff;font-weight:800;font-size:15px;letter-spacing:.5px;font-family:inherit;background:linear-gradient(90deg,#3B6FE8,#8B5CF6)}
.t{color:#9FB0CC;font-size:12px;margin-top:6px;text-align:center}
</style></head><body><button id="b">📍 IZINKAN LOKASI &amp; ABSEN</button><div class="t" id="t"></div><script>
function kirim(type, data){ window.parent.postMessage(Object.assign({isStreamlitMessage:true, type:type}, data), "*"); }
function tinggi(){ kirim("streamlit:setFrameHeight", {height: document.body.scrollHeight + 4}); }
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

def simpan_absen(nama, status, jarak, ket, foto=None):
    jam = sekarang().strftime("%H:%M")
    data = {"tanggal":hari,"nama":nama,"status":status,"jam":jam,"jarak_km":jarak,"keterangan":ket}
    lama = [x for x in st.session_state.absensi if not (x["tanggal"] == hari and x["nama"] == nama)]
    st.session_state.absensi = lama + [{**data, "minggu":minggu_key(hari), "foto":foto}]
    kirim_ke_sheet({**data, "foto_base64": foto["data_url"] if foto else ""}, "ABSENSI")

def sudah_ada_absen():
    load_sheet_fresh.clear()
    if load_sheet_fresh("ABSENSI").attrs.get("error"): return None
    for x in load_absensi_dari_sheet():
        if x["tanggal"] == hari and x["nama"] == st.session_state.nama:
            if not any(y["tanggal"] == hari and y["nama"] == x["nama"] for y in st.session_state.absensi): st.session_state.absensi.append(x)
            return True
    return False

def sudah_ada_bayar():
    load_sheet_fresh.clear()
    if load_sheet_fresh("KAS").attrs.get("error"): return None
    for x in load_kas_dari_sheet():
        if x["tanggal"] == hari and x["nama"] == st.session_state.nama and x["jenis"] == "Masuk" and x.get("status") != "Ditolak":
            if not any(y["tanggal"] == hari and y["nama"] == x["nama"] and y["jenis"] == "Masuk" and y.get("status") != "Ditolak" for y in st.session_state.kas): st.session_state.kas.append(x)
            return True
    return False

def hal_absensi():
    kepala("Presensi & Kehadiran")
    md(f'<div class="kodebar"><span>🪪 KODE ABSEN: <b>{KODE_ABSEN_PATEN}</b></span><span class="tag g">Aktif</span></div>')
    kode = st.text_input("Kode Absen", placeholder="Masukkan kode absen").strip().upper()
    md('<div class="hdr" style="margin:4px 0 6px">Camera Selfie</div>')
    foto = st.camera_input("Camera Selfie", label_visibility="collapsed")
    if foto is not None:
        md(f'<div class="card" style="display:flex;gap:12px;align-items:center"><span style="font-size:28px">📷</span><div><b>Foto Berhasil Diambil <span class="hijau">✓</span></b><div class="sub">{sekarang().strftime("%d-%m-%Y %H:%M")}</div></div></div>')
    with st.container(key="kartu_lokasi"):
        info = st.empty()
        loc = buat_tombol_gps()(key="gps", default=None)
        jarak = jarak_km(float(loc["latitude"]), float(loc["longitude"]), KAMPUS_LAT, KAMPUS_LON) if loc and loc.get("latitude") is not None else None
        if jarak is None: teks = "📍 Lokasi belum terdeteksi"
        elif jarak <= RADIUS_KAMPUS_KM: teks = f"📍 Lokasi Kampus Terdeteksi • <b>{jarak:.2f} km</b>"
        else: teks = f"📍 Di luar jangkauan kampus • <b class='merah'>{jarak:.2f} km</b>"
        info.markdown(f'<div style="font-size:14px;margin-bottom:8px">{teks}</div>', unsafe_allow_html=True)
    status_saya = next((x["status"] for x in absen_hari_ini if x["nama"] == st.session_state.nama), None)
    if status_saya: st.success(f"Status kehadiranmu hari ini: **{status_saya}**")
    elif jarak is None: st.caption("Isi kode, ambil foto, lalu tekan IZINKAN LOKASI & ABSEN.")
    elif jarak <= RADIUS_KAMPUS_KM:
        if kode != KODE_ABSEN_PATEN: st.warning("Isi kode absen yang benar, absen otomatis tercatat setelah itu.")
        elif foto is None: st.warning("Ambil foto selfie dulu, absen otomatis tercatat setelah itu.")
        else:
            ada = sudah_ada_absen()
            if ada is None: st.error("Sheet gagal dibaca, absen ditahan supaya tidak tercatat dobel. Coba lagi sebentar.")
            else:
                if not ada: simpan_absen(st.session_state.nama, "Hadir", round(jarak, 2), "GPS + Foto Kamera Langsung", encode_foto(foto))
                st.rerun()
    if role == "ketua":
        with st.expander("👑 Klaim Izin / Alfa (Ketua)"):
            with st.form("klaim_form"):
                target = st.selectbox("Mahasiswa", NAMA); status = st.selectbox("Status", ["Izin","Alfa","Hadir"]); ket = st.text_input("Catatan")
                if st.form_submit_button("Simpan", type="primary", use_container_width=True):
                    simpan_absen(target, status, "-", ket.strip() or f"Diklaim Ketua ({status})"); st.rerun()
    peta = {x["nama"]: x for x in absen_hari_ini}
    data = [{"Tanggal":hari,"Nama":n,"Status":peta[n]["status"] if n in peta else "Belum Absen","Jam":peta[n]["jam"] if n in peta else "-","Keterangan":peta[n]["keterangan"] if n in peta else "-"} for n in NAMA]
    hadir = sum(x["Status"] == "Hadir" for x in data); izin = sum(x["Status"] in ("Izin","Sakit") for x in data); alfa = len(NAMA) - hadir - izin
    md('<div class="hdr">Presensi Siswa</div>')
    md(f'<div class="kotak3"><div><b class="hijau">{hadir}</b><span>Hadir</span></div><div><b class="kuning">{izin}</b><span>Izin</span></div><div><b class="merah">{alfa}</b><span>Alfa</span></div></div>')
    md('<div style="margin-top:6px">' + "".join(baris_orang(x["Nama"], x["Nama"].split()[0].title() if x["Jam"] == "-" else f'{x["Nama"].split()[0].title()} • {x["Jam"]}', tag_status(x["Status"])) for x in data) + '</div>')
    st.download_button("⬇️ Unduh CSV", pd.DataFrame(data).to_csv(index=False).encode("utf-8"), f"absen_{hari}.csv", "text/csv", use_container_width=True)

def tambah_kas(nama, jenis, jumlah, ket, status):
    data = {"tanggal":hari,"nama":nama,"jenis":jenis,"jumlah":int(jumlah),"ket":ket,"status":status}
    st.session_state.kas.append({**data, "minggu":minggu_key(hari)}); kirim_ke_sheet(dict(data), "KAS")
def ubah_status(i, s):
    x = st.session_state.kas[i]; x["status"] = s
    kirim_ke_sheet({"action":"update_status_kas","tanggal":x["tanggal"],"nama":x["nama"],"jenis":x["jenis"],"jumlah":x["jumlah"],"status":s}, "KAS")

def hal_kas():
    kepala("Kas Kelas Kelompok 5")
    md(f'<div class="card"><div class="sub">Saldo Kas</div><div class="besar" style="font-size:34px">{format_rp(saldo)}</div><div class="garis2"></div><div class="duo2"><div><span class="hijau">＋</span> <span class="sub">Masuk:</span><br><b class="hijau" style="font-size:18px">{format_rp(total_masuk)}</b></div><div class="pisah"></div><div><span class="merah">－</span> <span class="sub">Keluar:</span><br><b class="merah" style="font-size:18px">{format_rp(total_keluar)}</b></div></div></div>')
    if kas_pending:
        with st.container(key="kartu_pending"):
            md(f'<div class="baris"><b>Menunggu Verifikasi ({len(kas_pending)})</b><span class="sub" style="font-size:18px">›</span></div>')
            for i, x in enumerate(st.session_state.kas):
                if x.get("status") != "Menunggu Verifikasi": continue
                md(baris_orang(x["nama"], x["ket"], f'<b class="hijau" style="font-size:16px">+{format_rp(x["jumlah"])}</b>'))
                if role == "bendahara":
                    a, b = st.columns(2)
                    a.button("✓ Terima", key=f"ver_{i}", on_click=ubah_status, args=(i,"Terverifikasi"), use_container_width=True)
                    b.button("✕ Tolak", key=f"tol_{i}", on_click=ubah_status, args=(i,"Ditolak"), use_container_width=True)
    if role == "bendahara":
        a, b = st.columns(2)
        with a.popover("＋ Masuk", use_container_width=True):
            with st.form("masuk"):
                nm = st.selectbox("Anggota", NAMA + ["KAS UMUM"]); jml = st.number_input("Nominal", 500, step=500, value=2000); ket = st.text_input("Keterangan", "Kas Kelas")
                if st.form_submit_button("Simpan", type="primary"): tambah_kas(nm, "Masuk", jml, ket.strip() or "Kas Masuk", "Terverifikasi"); st.rerun()
        with b.popover("－ Pengeluaran", use_container_width=True):
            with st.form("keluar"):
                jml = st.number_input("Nominal", 500, step=500, value=10000); ket = st.text_input("Keperluan")
                if st.form_submit_button("Simpan", type="primary"): tambah_kas(st.session_state.nama, "Keluar", jml, ket.strip() or "Pengeluaran", "Terverifikasi"); st.rerun()
    if udah_bayar_hari_ini: st.info("Kas hari ini sudah dikirim.")
    elif st.button("💰 BAYAR KAS Rp 2.000", type="primary", use_container_width=True):
        ada = sudah_ada_bayar()
        if ada is None: st.error("Sheet gagal dibaca, pembayaran ditahan supaya tidak tercatat dobel. Coba lagi sebentar.")
        else:
            if not ada: tambah_kas(st.session_state.nama, "Masuk", 2000, "Kas Harian", "Terverifikasi" if role == "bendahara" else "Menunggu Verifikasi")
            st.rerun()
    md('<div class="hdr">Riwayat Transaksi</div>')
    isi = ""
    for x in list(reversed(st.session_state.kas))[:20]:
        masuk = x["jenis"] == "Masuk"; st_ = x["status"]
        warna = "g" if st_ == "Terverifikasi" else "y" if st_ == "Menunggu Verifikasi" else "r"
        isi += baris_orang(x["nama"], x["ket"], f'<b class="{"hijau" if masuk else "merah"}" style="font-size:16px">{"+" if masuk else "-"}{format_rp(x["jumlah"])}</b><br><span class="tag {warna}">{aman(st_)}</span>')
    sudah = {x["nama"] for x in st.session_state.kas if x["tanggal"] == hari and x["jenis"] == "Masuk" and x.get("status") != "Ditolak"}
    for n_ in NAMA:
        if n_ not in sudah: isi += baris_orang(n_, "Tunggakan", '<span class="tag r">- Belum Bayar</span>')
    md(f'<div>{isi}</div>')

def hal_jadwal():
    kepala("Jadwal Kuliah K-5")
    wd = sekarang().weekday()
    pilih = st.segmented_control("Hari", ["Kamis (Gabung)","Sabtu (Offline)","Ujian"], default="Sabtu (Offline)" if wd in (4, 5) else "Kamis (Gabung)", label_visibility="collapsed")
    if pilih == "Ujian": md('<div class="card sub">Belum ada jadwal ujian.</div>'); return
    daftar = JADWAL_SABTU if pilih == "Sabtu (Offline)" else JADWAL_KAMIS
    if pilih == "Sabtu (Offline)": md('<div class="card" style="font-weight:700;color:#A8B5CA">🗓️ SABTU (OFFLINE - RUANG 4)</div>')
    for j, st_, w in zip(daftar, status_jadwal(daftar), ["#6D5DF6","#2DD4BF","#EC4899","#F59E0B"]): md(kartu_kelas(j, w, st_))

def ikon_file(nama):
    return {"pdf":"📕","zip":"🗜️","pptx":"📙","ppt":"📙","xlsx":"📗","xls":"📗","docx":"📘","doc":"📘","png":"🖼️","jpg":"🖼️","jpeg":"🖼️"}.get(nama.lower().rsplit(".", 1)[-1], "📄")

def hal_matkul():
    kepala("Mata Kuliah & Materi")
    cari = st.text_input("Cari", placeholder="🔍 Cari materi, modul, tugas...", label_visibility="collapsed", key="cari_matkul").lower()
    saya = [m for m in st.session_state.matkul_tersimpan if m["pemilik"] == st.session_state.nama or role == "ketua"]
    semua = JADWAL_SABTU[:1] + JADWAL_KAMIS + JADWAL_SABTU[1:]
    nama_jadwal = {j["Matkul"] for j in semua}
    semua = semua + [{"Hari":m["hari"],"Jam":m["jam"],"Matkul":m["matkul"],"Dosen":m["dosen"],"Ruang":m["ruang"]} for m in saya if m["matkul"] not in nama_jadwal]
    for i, j in enumerate(semua):
        catatan = [m for m in saya if m["matkul"] == j["Matkul"]]; berkas = [f for m in catatan for f in m["files"]]
        if cari and cari not in " ".join([j["Matkul"], j["Dosen"]] + [f["name"] for f in berkas]).lower(): continue
        with st.container(key=f"kartu_mk_{i}"):
            catat = "".join(f'<div class="sub">📝 {aman(m["catatan"])}</div>' for m in catatan if m["catatan"])
            md(f'<b style="font-size:17px">{aman(j["Matkul"])}</b><div class="sub">Dosen: {aman(j["Dosen"])}</div>{catat}')
            for n, f in enumerate(berkas): st.download_button(f"{ikon_file(f['name'])} {f['name']}", f["data"], f["name"], f["mime"], key=f"dl_{i}_{n}", use_container_width=True)
            if not berkas: md('<div class="sub" style="margin-top:6px">Belum ada materi.</div>')
    st.button("＋ Tambah File / Materi", type="primary", use_container_width=True, on_click=lambda: st.session_state.update(tambah=not st.session_state.get("tambah", False)))
    if st.session_state.get("tambah"):
        opsi = [j["Matkul"] for j in JADWAL_SABTU + JADWAL_KAMIS] + ["Custom / Lainnya"]
        pilih = st.selectbox("Mata kuliah", opsi)
        with st.form("matkul_form", clear_on_submit=True):
            if pilih == "Custom / Lainnya":
                h = st.selectbox("Hari", ["SENIN","SELASA","RABU","KAMIS","JUMAT","SABTU"]); jm = st.text_input("Jam"); nm = st.text_input("Nama Matkul"); ds = st.text_input("Dosen"); rg = st.text_input("Ruang / Link")
            else:
                b = next(j for j in JADWAL_SABTU + JADWAL_KAMIS if j["Matkul"] == pilih); h, jm, nm, ds, rg = b["Hari"], b["Jam"], b["Matkul"], b["Dosen"], b["Ruang"]
            cat = st.text_area("Catatan / Tugas"); up = st.file_uploader("Upload File", accept_multiple_files=True, type=["pdf","doc","docx","ppt","pptx","xls","xlsx","txt","csv","jpg","jpeg","png","webp","zip"])
            if st.form_submit_button("Simpan", type="primary", use_container_width=True):
                if not nm.strip(): st.error("Nama matkul wajib diisi.")
                else:
                    lampiran = [{"name":f.name,"mime":f.type or "application/octet-stream","data":f.getvalue()} for f in up or [] if len(f.getvalue()) <= 10*1024*1024]
                    st.session_state.matkul_tersimpan.append({"pemilik":st.session_state.nama,"hari":h,"jam":jm,"matkul":nm.strip(),"dosen":ds,"ruang":rg,"catatan":cat.strip(),"files":lampiran}); st.session_state.tambah = False; st.rerun()

def hal_pengumuman():
    kepala("Pengumuman Kelas")
    if role == "ketua":
        with st.container(key="kartu_post"):
            with st.form("posting", clear_on_submit=True, border=False):
                st.markdown("👑 **Buat Pengumuman Baru**")
                a, b = st.columns([1, 4])
                a.markdown(avatar(st.session_state.nama, 44), unsafe_allow_html=True)
                isi = b.text_area("Isi", placeholder="Tulis pengumuman kelas di sini...", label_visibility="collapsed", height=110)
                if st.form_submit_button("Posting", type="primary") and isi.strip():
                    data = {"tanggal":hari,"isi":isi.strip(),"oleh":f"{st.session_state.nama.title()} (Ketua)","kategori":"Umum"}
                    st.session_state.pengumuman.append(data); kirim_ke_sheet({**data, "judul":"Pengumuman"}, "PENGUMUMAN"); st.rerun()
    for p in reversed(st.session_state.pengumuman):
        oleh = p["oleh"] or "Pengurus"; depan = oleh.split(" (")[0].split()[0].title()
        md(f'<div class="card" style="display:flex;gap:12px">{avatar(oleh, 44)}<div style="min-width:0"><b style="font-size:16px">{aman(depan)}</b><div style="margin-top:2px">📢 {aman(p["isi"])}</div><div class="sub" style="margin-top:4px">{aman(p["tanggal"])}</div></div></div>')
    if st.button("🔄 Refresh", use_container_width=True): st.session_state.pengumuman = load_pengumuman(); st.rerun()

def umpan_balik(r):
    """Ubah balasan Apps Script jadi pesan untuk pengguna."""
    if r is None: return ("error", "Tidak bisa terhubung ke Apps Script/Sheet, data BELUM tersimpan permanen. Coba lagi.")
    if r.get("versi") != 2: return ("warning", "Apps Script belum versi terbaru, jadi data hanya tersimpan sementara. Di Apps Script: Terapkan → Kelola penerapan → ikon pensil → Versi baru → Terapkan.")
    if r.get("result") != "OK": return ("error", f"Sheet menolak: {r.get('error', 'tidak diketahui')}")
    return ("success", "Tersimpan permanen di Sheet.")

def segarkan_profil():
    baru = load_profil_sheet()
    for k, v in baru.items():
        lama = st.session_state.profil.get(k, {}).get("foto")
        if not v["foto"] and lama: v["foto"] = lama
    for k, v in st.session_state.profil.items(): baru.setdefault(k, v)
    st.session_state.profil = baru

def proses_foto(f):
    raw = f.getvalue(); mime = "image/jpeg"
    try:
        import io
        from PIL import Image, ImageOps
        im = ImageOps.fit(ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB"), (256, 256))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=85); raw = buf.getvalue()
    except Exception:
        mime = f.type or "image/jpeg"
        if len(raw) > 1_500_000: return None
    return f"data:{mime};base64," + base64.b64encode(raw).decode()

def hal_sandi():
    kepala("Profil & Keamanan")
    nama = st.session_state.nama; n = normal_nama(nama)
    prof = st.session_state.profil.setdefault(n, {"nim": "", "email": "", "foto": None})
    md(f'<div style="text-align:center"><div class="frame" style="margin:6px auto 0">{avatar(nama, 118)}</div></div>')
    if st.session_state.get("pesan"): jenis, teks = st.session_state.pop("pesan"); getattr(st, jenis)(teks)
    up = st.file_uploader("Ganti Foto", type=["jpg","jpeg","png","webp"], key="foto_profil", label_visibility="collapsed")
    if up is not None:
        baru = proses_foto(up)
        if baru is None: st.error("Foto terlalu besar.")
        elif baru != prof["foto"]:
            prof["foto"] = baru; st.session_state.pesan = umpan_balik(kirim_ke_sheet({"nama": n, "nim": prof["nim"], "email": prof["email"], "foto_base64": baru}, "PROFIL")); st.rerun()
    md(f'<div style="text-align:center;margin-bottom:12px"><div class="judul" style="font-size:26px;letter-spacing:.5px">{aman(nama)}</div><div class="kuning" style="margin-top:4px">👑 {role_info["label"]}{" (Admin)" if role in ("ketua","bendahara") else ""}</div><div class="hijau" style="font-size:14px">✔ Akun Terverifikasi</div></div>')
    with st.form("edit_profil"):
        st.markdown("✏️ **Edit Profil / Update Profil**")
        st.text_input("Nama Lengkap", value=nama.title(), disabled=True, help="Nama dipakai untuk login, ubah lewat Sheet USERS.")
        nim = st.text_input("NIM", value=prof["nim"]); email = st.text_input("Email", value=prof["email"])
        if st.form_submit_button("Simpan Profil", type="primary", use_container_width=True):
            prof["nim"], prof["email"] = nim.strip(), email.strip(); jenis, teks = umpan_balik(kirim_ke_sheet({"nama": n, "nim": prof["nim"], "email": prof["email"]}, "PROFIL")); getattr(st, jenis)(teks)
    with st.form("ganti_sandi"):
        st.markdown("🔑 **Ganti Sandi**")
        lama = st.text_input("Sandi Lama", type="password"); baru = st.text_input("Sandi Baru", type="password", placeholder="Minimal 4 karakter"); ulang = st.text_input("Ulangi Sandi Baru", type="password")
        if st.form_submit_button("💾 SIMPAN SANDI BARU", type="primary", use_container_width=True):
            users, _ = load_users_fresh()
            if lama.strip() != users.get(n): st.error("Sandi lama salah!")
            elif len(baru.strip()) < 4: st.error("Sandi baru minimal 4 karakter!")
            elif baru.strip() != ulang.strip(): st.error("Sandi baru tidak sama!")
            else:
                jenis, teks = umpan_balik(kirim_ke_sheet({"nama": n, "sandi_baru": baru.strip(), "action": "ganti_sandi"}, "USERS")); getattr(st, jenis)(teks)
    if role in ("ketua", "bendahara"):
        with st.expander("🛠️ Diagnosa Sheet & Apps Script"):
            if st.button("Jalankan diagnosa", key="diag"):
                r = kirim_ke_sheet({"action": "ping"}, "PING")
                if r is None: st.error("Apps Script tidak bisa dihubungi (URL salah, belum diterapkan, atau akses bukan 'Siapa saja').")
                elif r.get("versi") != 2: st.warning("Apps Script masih VERSI LAMA. Terapkan Code.gs yang baru (Terapkan → Kelola penerapan → Versi baru).")
                else: st.success("Apps Script versi 2 aktif.")
                load_sheet_fresh.clear()
                for nm_ in ("ABSENSI", "KAS", "PROFIL"):
                    df = load_sheet_fresh(nm_)
                    if df.attrs.get("error"): st.error(f"{nm_}: gagal dibaca ({df.attrs['error']})"); continue
                    if df.empty: st.info(f"{nm_}: terbaca, tetapi belum ada baris data."); continue
                    ada = "tanggal" in df.columns
                    st.write(f"**{nm_}**: {len(df)} baris, kolom: {', '.join(df.columns)}")
                    if ada:
                        cuplikan = df.tail(3)[["tanggal"] + [c for c in ("nama",) if c in df.columns]].copy()
                        cuplikan["terbaca_sebagai"] = cuplikan["tanggal"].map(norm_tgl)
                        st.dataframe(cuplikan, hide_index=True, use_container_width=True)
                    else: st.warning(f"{nm_}: kolom 'tanggal' tidak ada, cek baris judul di Sheet.")
                st.caption(f"Hari ini menurut aplikasi: {hari}")
    if st.button("🔄 Refresh Data dari Sheet", use_container_width=True):
        st.cache_data.clear(); segarkan_profil(); st.session_state.absensi = load_absensi_dari_sheet(); st.session_state.kas = load_kas_dari_sheet(); st.session_state.pengumuman = load_pengumuman(); st.rerun()
    if st.button("🚪 Logout", type="primary", use_container_width=True):
        st.session_state.login = False; st.session_state.nama = ""; pergi("beranda"); st.rerun()

init_state(); inject_css(); pasang_ikon_layar()
if not st.session_state.login:
    md(f'<div style="text-align:center;margin-top:20px"><img src="{LOGO_DATA}" width="140" style="border-radius:28px"><div style="font-size:40px;font-weight:900;letter-spacing:4px">SIKELAS</div><div class="sub">Sistem Informasi Kelas • Kelompok 5 - ITB Vinus Bogor</div></div>')
    with st.form("login_form"):
        st.markdown("**Selamat Datang!**")
        nama = st.text_input("Nama", placeholder="Masukkan nama Anda"); sandi = st.text_input("Sandi", type="password", placeholder="Masukkan sandi Anda")
        if st.form_submit_button("MASUK  →", type="primary", use_container_width=True):
            st.cache_data.clear(); users, roles = load_users_fresh(); n = normal_nama(nama)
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
nav_bawah()
