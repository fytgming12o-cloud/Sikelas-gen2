import base64
import hashlib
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

# === SAMBUNGAN SHEET + DRIVE + APPS SCRIPT - JANGAN DIHAPUS ===
SHEET_ID = "15syahA4bBaqaX4OGStZKhtattuHfFDNSPstieHyMX24"
FOLDER_ID = "1VtGMcLOxDeGBKDlRVFR1YmrmM7zDrrzo"
APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbyjLmmq1WGFmBEUerUa-lFc5rvFxNQ2TRp7T1Kb68XiTWdT4zQnfO1HA3TXImFHM8Voew/exec"

def kirim_ke_sheet(data_dict, sheet_tujuan):
    try:
        data_dict['sheet'] = sheet_tujuan
        data_dict['folder_id'] = FOLDER_ID
        requests.post(APPS_SCRIPT_URL, json=data_dict, timeout=15)
    except:
        pass

@st.cache_data(ttl=30)
def load_sheet(sheet_name):
    try:
        url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={sheet_name}"
        df = pd.read_csv(url)
        return df
    except:
        return pd.DataFrame()

try:
    _df_users = load_sheet("USERS")
    if not _df_users.empty and 'Nama' in _df_users.columns:
        NAMA_SHEET = _df_users['Nama'].astype(str).str.strip().str.upper().tolist()
        PASS_SHEET = dict(zip(_df_users['Nama'].astype(str).str.strip().str.upper(), _df_users['Sandi'].astype(str)))
        ROLE_SHEET = dict(zip(_df_users['Nama'].astype(str).str.strip().str.upper(), _df_users['Role'].astype(str).str.lower()))
    else:
        raise Exception("Sheet kosong")
except:
    NAMA_SHEET = None
    PASS_SHEET = None
    ROLE_SHEET = None
# === SAMPAI SINI TAMBAHANNYA ===

SALDO_AWAL = 150_000
RADIUS_KAMPUS_KM = 1.0
KAMPUS_LAT = -6.575883
KAMPUS_LON = 106.650615
KAMPUS_ALAMAT = "Jl. Raya Leuwiliang-Cibungbulang, Cemplang, Cibungbulang, Bogor 16630"

NAMA = [
    "ANDIKA RAMDONI",
    "FITRA RAMDAN",
    "GIRI SETIAWAN",
    "HILYAH MASROFAH",
    "ICA ZAHIRA FADLIKA",
    "JAELANI",
    "LAILA ZAHRA",
    "MUHAMAD FAISAL AKBAR",
    "MUHAMAD SYAHDAN MUZAQI",
    "PUTRI ESA",
    "RASYID SIDIQ",
    "SATRIA ALFARIZA",
    "SITI ZAHROTUNNAJIAH",
]
if NAMA_SHEET:
    for n in NAMA_SHEET:
        if n not in NAMA and n != "ADMIN":
            NAMA.append(n)

ROLE_DEFAULT = {n: "siswa" for n in NAMA}
ROLE_DEFAULT["FITRA RAMDAN"] = "ketua"
ROLE_DEFAULT["SITI ZAHROTUNNAJIAH"] = "bendahara"
if ROLE_SHEET:
    for k, v in ROLE_SHEET.items():
        if v == "admin":
            if k == "FITRA RAMDAN":
                ROLE_DEFAULT[k] = "ketua"
            elif k == "SITI ZAHROTUNNAJIAH":
                ROLE_DEFAULT[k] = "bendahara"
            else:
                ROLE_DEFAULT[k] = "siswa"
        else:
            ROLE_DEFAULT[k] = v

ROLE_META = {
    "ketua": {"label": "Ketua Kelas", "badge": "👑 Ketua", "color": "#f59e0b"},
    "bendahara": {"label": "Bendahara", "badge": "💼 Bendahara", "color": "#10b981"},
    "siswa": {"label": "Siswa", "badge": "🎓 Siswa", "color": "#60a5fa"},
}

PASSWORD_AWAL_DEFAULT = {
    "ANDIKA RAMDONI": "andika123",
    "FITRA RAMDAN": "ketua555",
    "GIRI SETIAWAN": "giri123",
    "HILYAH MASROFAH": "hilyah123",
    "ICA ZAHIRA FADLIKA": "ica123",
    "JAELANI": "jael123",
    "LAILA ZAHRA": "laila123",
    "MUHAMAD FAISAL AKBAR": "faisal123",
    "MUHAMAD SYAHDAN MUZAQI": "syahdan123",
    "PUTRI ESA": "putri123",
    "RASYID SIDIQ": "rasyid123",
    "SATRIA ALFARIZA": "satria123",
    "SITI ZAHROTUNNAJIAH": "kas555",
}
if PASS_SHEET:
    for k, v in PASS_SHEET.items():
        PASSWORD_AWAL_DEFAULT[k] = v

JADWAL_KAMIS = [
    {"Hari": "KAMIS", "Jam": "16.00 - 17.00", "Matkul": "Agama", "Dosen": "Dr. Arsyad", "Ruang": "Gabungan / Zoom"},
    {"Hari": "KAMIS", "Jam": "17.00 - 18.10", "Matkul": "Pancasila", "Dosen": "Chikal Akmal Fauzi, S.Sos.", "Ruang": "Gabungan / Zoom"},
    {"Hari": "KAMIS", "Jam": "18.30 - 19.30", "Matkul": "Kreativitas, Inovasi, dan Design Thinking", "Dosen": "Rizki Riyanto, M.Pd.", "Ruang": "Gabungan / Zoom"},
    {"Hari": "KAMIS", "Jam": "19.40 - 20.40", "Matkul": "Pengembangan Karakter, Soft Skill Wirausaha dan Etika Profesi", "Dosen": "Yusfitriadi, M.Pd.", "Ruang": "Gabungan / Zoom"},
]

JADWAL_SABTU = [
    {"Hari": "SABTU", "Jam": "08.00 - 09.00", "Matkul": "Dasar-Dasar Pemrograman", "Dosen": "Niko Sasvito, M.Kom.", "Ruang": "RUANG 4"},
    {"Hari": "SABTU", "Jam": "09.10 - 10.10", "Matkul": "Dasar Sistem Informasi", "Dosen": "Agus Sulistia, S.Kom., M.Kom.", "Ruang": "RUANG 4"},
    {"Hari": "SABTU", "Jam": "10.20 - 11.20", "Matkul": "Literasi Digital & AI Dasar", "Dosen": "Yusfitriadi, M.Pd.", "Ruang": "RUANG 4"},
    {"Hari": "SABTU", "Jam": "11.30 - 12.30", "Matkul": "Matematika Diskret", "Dosen": "Mustopa, M.Mat.", "Ruang": "RUANG 4"},
]

st.set_page_config(page_title="SIKELAS", page_icon="🎓", layout="centered")

def hash_password(plain: str, nama: str) -> str:
    salted = f"sikelas_v1::{nama.strip().upper()}::{plain}"
    return hashlib.sha256(salted.encode("utf-8")).hexdigest()

def format_rp(nominal: int) -> str:
    return f"Rp {nominal:,}".replace(",", ".")

def minggu_key(tanggal_str: str) -> str:
    dt = datetime.strptime(tanggal_str, "%d-%m-%Y")
    iso_year, iso_week, _ = dt.isocalendar()
    return f"{iso_year}-W{iso_week:02d}"

def deteksi_role(nama: str) -> dict:
    role = st.session_state.ROLES.get(nama.strip().upper(), "siswa")
    meta = ROLE_META.get(role, ROLE_META["siswa"])
    return {"role": role, **meta}

def jarak_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return r * 2 * math.asin(math.sqrt(a))

def encode_foto(uploaded_file) -> dict | None:
    if uploaded_file is None:
        return None
    raw = uploaded_file.getvalue()
    mime = uploaded_file.type or "image/jpeg"
    b64 = base64.b64encode(raw).decode("utf-8")
    return {"name": uploaded_file.name if hasattr(uploaded_file, "name") else "foto_kamera.jpg", "mime": mime, "data_url": f"data:{mime};base64,{b64}"}

def init_state() -> None:
    defaults = {
        "AUTH_HASH": {n: hash_password(PASSWORD_AWAL_DEFAULT.get(n, "12345"), n) for n in NAMA},
        "ROLES": dict(ROLE_DEFAULT),
        "kode_absen": "KELAS5",
        "login": False,
        "nama": "",
        "absensi": [],
        "kas": [],
        "matkul_tersimpan": [{"pemilik": "FITRA RAMDAN","hari": "SABTU","jam": "08.00 - 09.00","matkul": "Dasar-Dasar Pemrograman","dosen": "Niko Sasvito, M.Kom.","ruang": "RUANG 4","catatan": "Latihan IDLE & enumerate","files": []}],
        "pengumuman": ["Selamat datang di SIKELAS Kelompok 5!"],
        "show_welcome": False,
        "page": "beranda",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    st.session_state.ROLES["FITRA RAMDAN"] = "ketua"
    st.session_state.ROLES["SITI ZAHROTUNNAJIAH"] = "bendahara"

def inject_css() -> None:
    st.markdown(
        """
        <style>
        [data-testid="stHeader"] { display: none !important; }
        html, body, [data-testid="stAppViewContainer"] {
            overflow: auto !important;
            height: auto !important;
        }
        .block-container {
            max-width: 480px !important;
            padding: 14px 16px 30px 16px !important;
            overflow: visible !important;
        }
        [data-testid="stHorizontalBlock"] {
            flex-wrap: nowrap !important;
            gap: 8px !important;
        }
        [data-testid="stHorizontalBlock"] > div {
            flex: 1 !important;
            min-width: 0 !important;
        }
        .sikelas-card {
            border-radius: 16px;
            padding: 14px 16px;
            margin-bottom: 12px;
            border: 1px solid rgba(255,255,255,0.08);
        }
        .sikelas-greeting {
            background: linear-gradient(90deg, #242933, #353129);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .sikelas-info {
            background: linear-gradient(90deg, #175c7a, #1b8098);
            color: #fff;
            font-size: 13px;
        }
        .role-badge {
            display: inline-block;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 700;
            margin-top: 4px;
            background: rgba(255,255,255,0.08);
        }
        .menu-tile {
            border-radius: 18px;
            padding: 16px 10px 12px 10px;
            text-align: center;
            color: #fff;
            margin-bottom: 6px;
            box-shadow: 0 6px 16px rgba(0,0,0,0.28);
        }
        .tile-red { background: linear-gradient(135deg, #d9534f, #9e2a2b); }
        .tile-gold { background: linear-gradient(135deg, #c7922e, #8a5a19); }
        .tile-purple { background: linear-gradient(135deg, #6e66d6, #43388f); }
        .tile-teal { background: linear-gradient(135deg, #1d7874, #145352); }
        </style>
        """,
        unsafe_allow_html=True,
    )

def render_header_and_banner(hari: str, role_info: dict) -> None:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:10px;">
          <div style="font-size:42px;line-height:1;">🎓</div>
          <div>
            <div style="font-size:28px;font-weight:800;line-height:1.05;">SIKELAS</div>
            <div style="color:#9aa4b2;font-size:13px;">Sistem Informasi Kelas</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="sikelas-card sikelas-greeting" style="margin-top:12px;">
          <div>
            <b style="color:#fff;font-size:15px;">Halo, {st.session_state.nama} 👋</b><br>
            <span class="role-badge" style="color:{role_info['color']};">{role_info['badge']} · {role_info['label']}</span>
          </div>
          <span style="font-size:24px;">👤</span>
        </div>
        <div class="sikelas-card sikelas-info">
          📅 {hari} | {KAMPUS_ALAMAT}
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_menu_card(css_class: str, icon: str, title: str, subtitle: str, target_page: str, key: str) -> None:
    st.markdown(
        f"""
        <div class="menu-tile {css_class}">
          <div style="font-size:32px;line-height:1.1;">{icon}</div>
          <div style="font-size:15px;font-weight:800;margin-top:8px;">{title}</div>
          <div style="font-size:11px;opacity:0.88;">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button(f"Buka {title}", key=key, use_container_width=True):
        st.session_state.page = target_page
        st.rerun()

init_state()
inject_css()

if not st.session_state.login:
    st.markdown(
        """
        <div style="text-align:center;padding-top:44px;">
          <div style="font-size:68px;">🎓</div>
          <h1 style="margin:0;font-size:32px;">SIKELAS</h1>
          <p style="color:#00C6FF;font-size:14px;margin:4px 0;">Sistem Informasi Kelas</p>
          <p style="color:#8b949e;font-size:12px;">Kelompok 5 - ITB Vinus Bogor</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form("login_form"):
        nama = st.text_input("Nama", placeholder="Masukkan Nama")
        sandi = st.text_input("Sandi", placeholder="Masukkan Sandi", type="password")
        submit = st.form_submit_button("MASUK", use_container_width=True, type="primary")
    if submit:
        nama_clean = nama.strip().upper()
        expected_hash = st.session_state.AUTH_HASH.get(nama_clean)
        if expected_hash and expected_hash == hash_password(sandi, nama_clean):
            st.session_state.login = True
            st.session_state.nama = nama_clean
            st.session_state.show_welcome = True
            st.session_state.page = "beranda"
            st.rerun()
        else:
            st.error("Nama atau sandi salah.")
    st.stop()

role_info = deteksi_role(st.session_state.nama)
role = role_info["role"]

if st.session_state.show_welcome:
    st.markdown(
        f"""
        <div style="text-align:center;padding-top:90px;">
          <div style="font-size:68px;">🎓</div>
          <div style="color:#8b949e;font-size:14px;">Selamat Datang,</div>
          <div style="font-size:24px;font-weight:800;">{st.session_state.nama}!</div>
          <div style="color:{role_info['color']};font-size:15px;font-weight:700;margin-top:6px;">
            Terdeteksi: {role_info['badge']} ({role_info['label']})
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    time.sleep(1.0)
    st.session_state.show_welcome = False
    st.rerun()

hari = datetime.now().strftime("%d-%m-%Y")
kas_verif = [x for x in st.session_state.kas if x.get("status", "Terverifikasi") == "Terverifikasi"]
kas_pending = [x for x in st.session_state.kas if x.get("status") == "Menunggu Verifikasi"]
saldo = SALDO_AWAL + sum(x["jumlah"] if x["jenis"] == "Masuk" else -x["jumlah"] for x in kas_verif)
absen_hari_ini = [x for x in st.session_state.absensi if x["tanggal"] == hari]
hadir_count = sum(1 for x in absen_hari_ini if x.get("status", "Hadir") == "Hadir")
udah_catat_absen = any(x["nama"] == st.session_state.nama for x in absen_hari_ini)
udah_bayar_hari_ini = any(x["nama"] == st.session_state.nama and x["tanggal"] == hari and x["jenis"] == "Masuk" and x.get("status") in ("Menunggu Verifikasi", "Terverifikasi") for x in st.session_state.kas)

render_header_and_banner(hari, role_info)
page = st.session_state.page

if page == "beranda":
    c1, c2 = st.columns(2)
    with c1:
        render_menu_card("tile-red", "📋", "ABSEN", "Presensi & Foto", "absensi", "m_absen")
        render_menu_card("tile-purple", "📅", "JADWAL", "Kuliah & Matkul", "jadwal", "m_jadwal")
    with c2:
        render_menu_card("tile-gold", "💰", "BAYAR KAS", "Iuran Kelas", "kas", "m_kas")
        render_menu_card("tile-teal", "📚", "SIMPAN MATKUL", "Catatan & File", "matkul", "m_matkul")
    st.markdown("")
    if st.button("👤 Profil & Ganti Sandi", use_container_width=True):
        st.session_state.page = "sandi"
        st.rerun()
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.login = False
        st.session_state.nama = ""
        st.session_state.page = "beranda"
        st.rerun()
    st.markdown("### Aktivitas Kelas")
    persen_hadir = round(hadir_count/len(NAMA)*100) if len(NAMA) else 0
    st.markdown(f"""
    <div style="display:flex;gap:10px;margin-bottom:12px;">
      <div style="flex:1;background:#1e2a38;border-radius:16px;padding:14px;">
        <div style="font-size:12px;color:#9aa4b2;">💰 Saldo Kas</div>
        <div style="font-size:20px;font-weight:800;color:#fff;margin-top:4px;">{format_rp(saldo)}</div>
        <div style="font-size:11px;color:#10b981;margin-top:2px;">● Terverifikasi</div>
      </div>
      <div style="flex:1;background:#1e2a38;border-radius:16px;padding:14px;">
        <div style="font-size:12px;color:#9aa4b2;">✅ Hadir Hari Ini</div>
        <div style="font-size:20px;font-weight:800;color:#fff;margin-top:4px;">{hadir_count} / {len(NAMA)}</div>
        <div style="font-size:11px;color:#f59e0b;margin-top:2px;">{persen_hadir}% hadir</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    if role == "bendahara" and kas_pending:
        st.warning(f"Ada {len(kas_pending)} pembayaran kas menunggu verifikasi.")
    st.markdown("#### 📢 Pengumuman")
    for idx, p in enumerate(st.session_state.pengumuman):
        st.markdown(f"""
        <div style="background:#1e3a5f;border-left:4px solid #3b82f6;border-radius:12px;padding:12px 14px;margin-bottom:8px;color:#fff;font-size:14px;line-height:1.4;">
          📢 {p}
        </div>
        """, unsafe_allow_html=True)
        if role == "ketua":
            if st.button(f"🗑️ Hapus Pengumuman", key=f"del_p_{idx}"):
                st.session_state.pengumuman.pop(idx)
                st.rerun()
    if role == "ketua":
        with st.expander("👑 Panel Ketua Kelas"):
            kode_baru = st.text_input("Kode Absen Hari Ini", value=st.session_state.kode_absen)
            if st.button("Simpan Kode Absen", use_container_width=True):
                st.session_state.kode_absen = kode_baru.strip().upper() or "KELAS5"
                st.success(f"Kode absen aktif: {st.session_state.kode_absen}")
            p_baru = st.text_input("Tambah Pengumuman Baru", placeholder="Contoh: Tugas Python dikumpul Sabtu")
            if st.button("Posting Pengumuman", use_container_width=True, type="primary"):
                if p_baru.strip():
                    st.session_state.pengumuman.append(p_baru.strip())
                    kirim_ke_sheet({"tanggal": hari, "judul": "Pengumuman", "isi": p_baru.strip()}, "PENGUMUMAN")
                    st.rerun()
    st.markdown("#### ⚡ Absen Terakhir")
    if absen_hari_ini:
        for a in absen_hari_ini[-5:][::-1]:
            st.write(f"- **{a['nama']}** — {a.get('status', 'Hadir')} ({a['jam']})")
    else:
        st.caption("Belum ada catatan absen hari ini.")

elif page == "absensi":
    if st.button("⬅️ Kembali ke Beranda", use_container_width=True):
        st.session_state.page = "beranda"
        st.rerun()
    st.markdown("### ✅ Absen & Bukti Foto Kuliah")
    if role == "ketua":
        st.caption(f"Kode aktif (Ketua): **{st.session_state.kode_absen}**")
    kode_input = st.text_input("Kode Absen", placeholder="Masukkan Kode Absen").strip().upper()
    st.markdown("📸 **Foto Selfie di Kampus (Wajib - Langsung Foto!)**")
    st.caption("⚠️ Wajib foto langsung dari kamera! Gak bisa upload dari galeri biar gak pake stok foto lama!")
    foto_file = st.camera_input("Ambil Foto Sekarang", help="Izinkan akses kamera, lalu foto selfie di kampus!")
    if foto_file is not None:
        st.success("✅ Foto berhasil diambil!")
    else:
        st.warning("⚠️ Kamu belum foto! Kamera harus diizinkan dulu ya!")
    try:
        loc = streamlit_geolocation()
    except:
        loc = None
    if udah_catat_absen:
        status_saya = next((x.get("status", "Hadir") for x in absen_hari_ini if x["nama"] == st.session_state.nama), "Hadir")
        st.success(f"Status kehadiranmu hari ini: **{status_saya}** ✅")
    else:
        if st.button("ABSEN DI SINI", use_container_width=True, type="primary"):
            foto_payload = encode_foto(foto_file)
            if kode_input != st.session_state.kode_absen:
                st.error("❌ Kode salah! Tanya ke Ketua Kelas.")
            elif foto_payload is None:
                st.warning("📸 Foto dulu pake kamera! Gak bisa absen tanpa foto selfie!")
            elif not loc or loc.get("latitude") is None or loc.get("longitude") is None:
                st.warning("Lokasi belum terbaca. Izinkan akses GPS lalu klik lagi.")
            else:
                lat = float(loc["latitude"])
                lon = float(loc["longitude"])
                jarak = jarak_km(lat, lon, KAMPUS_LAT, KAMPUS_LON)
                if jarak <= RADIUS_KAMPUS_KM:
                    jam_now = datetime.now().strftime("%H:%M")
                    st.session_state.absensi.append({"tanggal": hari,"minggu": minggu_key(hari),"nama": st.session_state.nama,"status": "Hadir","jam": jam_now,"jarak_km": round(jarak, 2),"keterangan": "GPS + Foto Kamera Langsung","foto": foto_payload})
                    kirim_ke_sheet({"tanggal": hari, "nama": st.session_state.nama, "status": "Hadir", "jam": jam_now, "jarak_km": round(jarak, 2), "keterangan": "GPS + Foto Kamera Langsung", "foto_base64": foto_payload["data_url"]}, "ABSENSI")
                    st.success(f"✅ Absen berhasil ({jam_now}, jarak {jarak:.2f} km). Foto ke-save ke Drive + Sheet!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"❌ Di luar jangkauan kampus ({jarak:.2f} km > {RADIUS_KAMPUS_KM} km).")
    if role == "ketua":
        st.divider()
        st.markdown("#### 👑 Klaim Izin / Alfa Mahasiswa (Ketua Kelas)")
        with st.form("klaim_izin_alfa_form"):
            target_mhs = st.selectbox("Pilih Mahasiswa", NAMA)
            status_klaim = st.selectbox("Status Klaim", ["Izin", "Alfa", "Hadir"])
            ket_klaim = st.text_input("Catatan / Alasan", placeholder="Contoh: Sakit / Surat izin / Tanpa keterangan")
            simpan_klaim = st.form_submit_button("Simpan Status Kehadiran", use_container_width=True, type="primary")
        if simpan_klaim:
            jam_now = datetime.now().strftime("%H:%M")
            existing_idx = next((i for i, x in enumerate(st.session_state.absensi) if x["tanggal"] == hari and x["nama"] == target_mhs), None)
            record = {"tanggal": hari,"minggu": minggu_key(hari),"nama": target_mhs,"status": status_klaim,"jam": jam_now,"jarak_km": "-","keterangan": ket_klaim.strip() or f"Diklaim Ketua ({status_klaim})","foto": existing_idx is not None and st.session_state.absensi[existing_idx].get("foto") or None}
            if existing_idx is not None:
                st.session_state.absensi[existing_idx] = record
            else:
                st.session_state.absensi.append(record)
            kirim_ke_sheet({"tanggal": hari, "nama": target_mhs, "status": status_klaim, "jam": jam_now, "jarak_km": "-", "keterangan": ket_klaim.strip() or f"Diklaim Ketua ({status_klaim})", "foto_base64": ""}, "ABSENSI")
            st.success(f"Status {target_mhs} diperbarui menjadi **{status_klaim}**.")
            st.rerun()
    st.divider()
    st.markdown("**Rekap Kehadiran Hari Ini:**")
    status_map = {x["nama"]: x for x in absen_hari_ini}
    if absen_hari_ini:
        for a in absen_hari_ini:
            st_label = a.get("status", "Hadir")
            icon_st = "✅" if st_label == "Hadir" else ("📝" if st_label == "Izin" else "⚠️")
            role_mhs = deteksi_role(a["nama"])["badge"]
            st.markdown(f"{icon_st} **{a['nama']}** `{role_mhs}` — **{st_label}** ({a['jam']}) · {a.get('keterangan', '')}")
            if a.get("foto"):
                st.markdown(f'<img src="{a["foto"]["data_url"]}" style="width:100%;max-height:220px;object-fit:cover;border-radius:12px;margin:4px 0 10px 0;">', unsafe_allow_html=True)
        df_export = pd.DataFrame([{k: v for k, v in x.items() if k != "foto"} for x in absen_hari_ini])
        st.download_button("⬇️ Unduh CSV Absen", df_export.to_csv(index=False).encode("utf-8"), f"absen_{hari}.csv", "text/csv")
    else:
        st.caption("Belum ada catatan absen hari ini.")
    st.markdown("**Belum Tercatat:**")
    for n in NAMA:
        if n not in status_map:
            st.write(f"❌ {n}")

elif page == "kas":
    if st.button("⬅️ Kembali ke Beranda", use_container_width=True):
        st.session_state.page = "beranda"
        st.rerun()
    st.markdown("### 💰 Kas Kelas")
    k1, k2 = st.columns(2)
    k1.metric("Saldo Terverifikasi", format_rp(saldo))
    k2.metric("Menunggu Verifikasi", str(len(kas_pending)))
    if udah_bayar_hari_ini:
        st.info("Pembayaran kas hari ini untuk akunmu sudah dikirim/tercatat.")
    else:
        if st.button("💰 Ajukan Bayar Kas Rp 2.000", use_container_width=True, type="primary"):
            status_awal = "Terverifikasi" if role == "bendahara" else "Menunggu Verifikasi"
            st.session_state.kas.append({"tanggal": hari,"minggu": minggu_key(hari),"nama": st.session_state.nama,"jenis": "Masuk","jumlah": 2000,"ket": "Kas Harian","status": status_awal})
            kirim_ke_sheet({"tanggal": hari, "nama": st.session_state.nama, "jenis": "Masuk", "jumlah": 2000, "ket": "Kas Harian", "status": status_awal}, "KAS")
            st.success("Kas tercatat & terverifikasi." if status_awal == "Terverifikasi" else "Pembayaran terkirim, menunggu verifikasi Bendahara.")
            st.balloons()
            st.rerun()
    if role == "bendahara":
        st.divider()
        st.markdown("#### 💼 Panel Bendahara")
        if kas_pending:
            st.markdown("**Verifikasi Pembayaran Kas**")
            for idx, row in enumerate(st.session_state.kas):
                if row.get("status") == "Menunggu Verifikasi":
                    st.write(f"⏳ **{row['nama']}** — {format_rp(row['jumlah'])} ({row['tanggal']})")
                    c_ok, c_no = st.columns(2)
                    if c_ok.button("✅ Verifikasi", key=f"ver_{idx}", use_container_width=True):
                        st.session_state.kas[idx]["status"] = "Terverifikasi"
                        st.rerun()
                    if c_no.button("❌ Tolak", key=f"tol_{idx}", use_container_width=True):
                        st.session_state.kas[idx]["status"] = "Ditolak"
                        st.rerun()
        with st.expander("➕ Catat Kas Masuk"):
            with st.form("kas_masuk_form"):
                target_nama = st.selectbox("Anggota / Sumber", NAMA + ["KAS UMUM"])
                jumlah_m = st.number_input("Nominal Masuk (Rp)", min_value=500, step=500, value=2000)
                ket_m = st.text_input("Keterangan", value="Kas Kelas")
                auto_ver = st.checkbox("Langsung Terverifikasi", value=True)
                simpan_m = st.form_submit_button("Simpan Kas Masuk", use_container_width=True, type="primary")
            if simpan_m:
                st.session_state.kas.append({"tanggal": hari,"minggu": minggu_key(hari),"nama": target_nama,"jenis": "Masuk","jumlah": int(jumlah_m),"ket": ket_m.strip() or "Kas Masuk","status": "Terverifikasi" if auto_ver else "Menunggu Verifikasi"})
                kirim_ke_sheet({"tanggal": hari, "nama": target_nama, "jenis": "Masuk", "jumlah": int(jumlah_m), "ket": ket_m.strip() or "Kas Masuk", "status": "Terverifikasi" if auto_ver else "Menunggu Verifikasi"}, "KAS")
                st.success("Kas masuk tersimpan.")
                st.rerun()
        with st.expander("➖ Catat Pengeluaran"):
            with st.form("kas_keluar_form"):
                jumlah_k = st.number_input("Nominal Pengeluaran (Rp)", min_value=500, step=500, value=10000)
                ket_k = st.text_input("Keperluan Pengeluaran", placeholder="Contoh: Fotokopi modul, spidol, konsumsi")
                simpan_k = st.form_submit_button("Simpan Pengeluaran", use_container_width=True)
            if simpan_k:
                st.session_state.kas.append({"tanggal": hari,"minggu": minggu_key(hari),"nama": st.session_state.nama,"jenis": "Keluar","jumlah": int(jumlah_k),"ket": ket_k.strip() or "Pengeluaran Kelas","status": "Terverifikasi"})
                kirim_ke_sheet({"tanggal": hari, "nama": st.session_state.nama, "jenis": "Keluar", "jumlah": int(jumlah_k), "ket": ket_k.strip() or "Pengeluaran Kelas", "status": "Terverifikasi"}, "KAS")
                st.success("Pengeluaran tersimpan.")
                st.rerun()
    st.divider()
    st.markdown("#### 📊 Rekapan Kas per Tanggal")
    if kas_verif:
        df_v = pd.DataFrame(kas_verif)
        df_v["masuk"] = df_v.apply(lambda r: r["jumlah"] if r["jenis"] == "Masuk" else 0, axis=1)
        df_v["keluar"] = df_v.apply(lambda r: r["jumlah"] if r["jenis"] == "Keluar" else 0, axis=1)
        rekap_tanggal = df_v.groupby("tanggal", as_index=False)[["masuk", "keluar"]].sum().sort_values("tanggal", ascending=False)
        rekap_tanggal["bersih"] = rekap_tanggal["masuk"] - rekap_tanggal["keluar"]
        st.dataframe(rekap_tanggal, use_container_width=True, hide_index=True)
    else:
        st.caption("Belum ada kas terverifikasi untuk direkap.")
    st.markdown("#### 📜 Riwayat Transaksi")
    if st.session_state.kas:
        for idx, row in enumerate(reversed(st.session_state.kas)):
            real_idx = len(st.session_state.kas) - 1 - idx
            tanda = "+" if row["jenis"] == "Masuk" else "-"
            status_txt = row.get("status", "Terverifikasi")
            c_txt, c_act = st.columns([6, 1])
            with c_txt:
                st.write(f"**{row['nama']}** ({row['tanggal']}) — {tanda}{format_rp(row['jumlah'])} · {row['ket']} · `{status_txt}`")
            with c_act:
                if role == "bendahara" and st.button("🗑️", key=f"del_kas_{real_idx}"):
                    st.session_state.kas.pop(real_idx)
                    st.rerun()
        df_kas = pd.DataFrame(st.session_state.kas)
        st.download_button("⬇️ Unduh CSV Kas", df_kas.to_csv(index=False).encode("utf-8"), f"kas_{hari}.csv", "text/csv")
    else:
        st.caption("Belum ada transaksi.")

elif page == "jadwal":
    if st.button("⬅️ Kembali ke Beranda", use_container_width=True):
        st.session_state.page = "beranda"
        st.rerun()
    st.markdown("### 📅 Jadwal Kuliah")
    st.markdown("**KAMIS — Online / Zoom**")
    st.dataframe(pd.DataFrame(JADWAL_KAMIS), use_container_width=True, hide_index=True)
    st.markdown("**SABTU — Offline di Kampus**")
    st.dataframe(pd.DataFrame(JADWAL_SABTU), use_container_width=True, hide_index=True)

elif page == "matkul":
    if st.button("⬅️ Kembali ke Beranda", use_container_width=True):
        st.session_state.page = "beranda"
        st.rerun()
    st.markdown("### 📚 Simpan Matkul & File Materi")
    all_template = JADWAL_KAMIS + JADWAL_SABTU
    opsi_matkul = [f"{x['Hari']} | {x['Matkul']} ({x['Dosen']})" for x in all_template] + ["Custom / Lainnya"]
    with st.form("simpan_matkul_form"):
        pilihan = st.selectbox("Pilih dari Jadwal Kelas", opsi_matkul)
        if pilihan == "Custom / Lainnya":
            hari_m = st.selectbox("Hari", ["SENIN", "SELASA", "RABU", "KAMIS", "JUMAT", "SABTU"])
            jam_m = st.text_input("Jam", placeholder="08.00 - 09.30")
            nama_m = st.text_input("Nama Matkul", placeholder="Basis Data")
            dosen_m = st.text_input("Dosen", placeholder="Nama Dosen")
            ruang_m = st.text_input("Ruang / Link", placeholder="RUANG 4")
        else:
            idx_p = opsi_matkul.index(pilihan)
            base = all_template[idx_p]
            hari_m, jam_m, nama_m, dosen_m, ruang_m = base["Hari"], base["Jam"], base["Matkul"], base["Dosen"], base["Ruang"]
        catatan_m = st.text_area("Catatan / Tugas / RPS", placeholder="Ringkasan materi, deadline tugas...")
        files_m = st.file_uploader("Upload File Materi (PDF, Word, PPT, Gambar, ZIP)", type=["pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx", "txt", "csv", "jpg", "jpeg", "png", "webp", "zip"], accept_multiple_files=True)
        simpan_m = st.form_submit_button("Simpan Matkul", use_container_width=True, type="primary")
    if simpan_m:
        if not nama_m.strip():
            st.error("Nama matkul wajib diisi.")
        else:
            lampiran = []
            for f in files_m or []:
                raw = f.getvalue()
                if len(raw) > 10 * 1024 * 1024:
                    st.warning(f"File '{f.name}' dilewati (maks 10 MB).")
                    continue
                lampiran.append({"name": f.name,"mime": f.type or "application/octet-stream","data": raw})
            st.session_state.matkul_tersimpan.append({"pemilik": st.session_state.nama,"hari": hari_m,"jam": jam_m.strip() or "-","matkul": nama_m.strip(),"dosen": dosen_m.strip() or "-","ruang": ruang_m.strip() or "-","catatan": catatan_m.strip(),"files": lampiran})
            st.success("Matkul & file materi tersimpan.")
            st.rerun()
    st.divider()
    st.markdown("**Daftar Matkul Tersimpan**")
    milik_saya = [(i, item) for i, item in enumerate(st.session_state.matkul_tersimpan) if item["pemilik"] == st.session_state.nama or role == "ketua"]
    if milik_saya:
        for i, item in milik_saya:
            with st.container(border=True):
                st.markdown(f"**{item['matkul']}** · `{item['hari']} {item['jam']}`")
                st.caption(f"Dosen: {item['dosen']} | Ruang: {item['ruang']} | Oleh: {item['pemilik']}")
                if item.get("catatan"):
                    st.write(item["catatan"])
                for f_idx, f_item in enumerate(item.get("files", [])):
                    st.download_button(label=f"📎 Unduh {f_item['name']}", data=f_item["data"], file_name=f_item["name"], mime=f_item["mime"], key=f"dl_mk_{i}_{f_idx}", use_container_width=True)
                if st.button("Hapus", key=f"del_mk_{i}"):
                    st.session_state.matkul_tersimpan.pop(i)
                    st.rerun()
    else:
        st.caption("Belum ada matkul tersimpan.")

elif page == "sandi":
    if st.button("⬅️ Kembali ke Beranda", use_container_width=True):
        st.session_state.page = "beranda"
        st.rerun()
    st.markdown("### 👤 Profil & Password")
    st.write(f"Nama: **{st.session_state.nama}**")
    st.write(f"Role: **{role_info['badge']} ({role_info['label']})**")
    with st.form("ganti_sandi_form"):
        lama = st.text_input("Sandi Lama", type="password")
        baru = st.text_input("Sandi Baru", type="password")
        baru2 = st.text_input("Ulangi Sandi Baru", type="password")
        simpan = st.form_submit_button("Simpan Password Baru", use_container_width=True, type="primary")
    if simpan:
        nama_aktif = st.session_state.nama
        if st.session_state.AUTH_HASH[nama_aktif] != hash_password(lama, nama_aktif):
            st.error("Sandi lama salah.")
        elif len(baru) < 4:
            st.error("Sandi baru minimal 4 karakter.")
        elif baru != baru2:
            st.error("Konfirmasi sandi baru tidak sama.")
        else:
            st.session_state.AUTH_HASH[nama_aktif] = hash_password(baru, nama_aktif)
            st.success("Password berhasil diganti.")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.login = False
        st.session_state.nama = ""
        st.session_state.page = "beranda"
        st.rerun()
