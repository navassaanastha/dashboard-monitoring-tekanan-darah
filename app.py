import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from utils.google_sheet import (
    get_sheet_names,
    load_data
)

from pegawai import halaman_pegawai

# ======================================
# KONFIGURASI HALAMAN
# ======================================

st.set_page_config(
    page_title="Dashboard Monitoring Tekanan Darah",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>

/* Hilangkan status Running ... */
[data-testid="stStatusWidget"]{
    display:none !important;
}

/* Hilangkan loading kecil di bawah sidebar */
[data-testid="stDecoration"]{
    display:none !important;
}

</style>
""", unsafe_allow_html=True)

# ======================================
# LOAD CSS
# ======================================

with open("assets/style.css") as css:

    st.markdown(
        f"<style>{css.read()}</style>",
        unsafe_allow_html=True
    )

# ======================================
# DASHBOARD
# ======================================

def dashboard():
    
    # ======================================
    # SIDEBAR
    # ======================================
    with st.sidebar:

        st.image(
            "assets/logo_bps.png",
            width=120
        )

        st.title("Badan Pusat Statistik Provinsi Sumatera Selatan")

        st.write(
            "Selamat Datang!"
        )
        
        st.divider()

        st.subheader("Menu")

        menu = st.radio(
            "",
            ["Dashboard", "Login"],
            label_visibility="collapsed"
        )

        # ===============================
        # PILIH BULAN
        # ===============================
        daftar_bulan = get_sheet_names()

        pilih_bulan = st.selectbox(
            "Pilih Bulan",
            daftar_bulan
        )

        # ===============================
        # LOAD DATA
        # ===============================
        df = load_data(
            pilih_bulan
        )

        st.divider()
            
# =========================
# MENU RIWAYAT (PENTING INI)
# =========================

    if menu == "Login":
        halaman_pegawai()
        return
    
    # ======================================
    # HEADER DASHBOARD
    # ======================================

    st.title(
        "Dashboard Monitoring Tekanan Darah"
    )

    st.caption(
        f"Data Pemeriksaan Bulan : {pilih_bulan}"
    )

    st.divider()
    
    # ======================================
    # CEK NAMA KOLOM KATEGORI
    # ======================================

    if "Kategori Tekanan Darah" in df.columns:
        kategori = df["Kategori Tekanan Darah"]
    else:
        kategori = df["Kategori"]

    # ======================================
    # HITUNG KPI
    # ======================================

    total = len(df)

    normal = len(
        df[kategori == "Normal"]
    )

    pre = len(
        df[kategori == "Pre Hipertensi"]
    )

    hiper = len(
        df[kategori == "Hipertensi"]
    )

    hipo = len(
        df[kategori == "Hipotensi"]
    )

    # ======================================
    # KPI CARD
    # ======================================

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        st.metric(
            label="Total Pegawai",
            value=total
        )

    with c2:
        st.metric(
            label="Normal",
            value=normal
        )

    with c3:
        st.metric(
            label="Pre Hipertensi",
            value=pre
        )

    with c4:
        st.metric(
            label="Hipertensi",
            value=hiper
        )

    with c5:
        st.metric(
            label="Hipotensi",
            value=hipo
        )

    st.divider()

    # ======================================
    # KETERANGAN KATEGORI
    # ======================================

    st.subheader(
        "Keterangan Kategori Tekanan Darah"
    )

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.info("""
**Hipotensi**

Tensi Atas < 90 mmHg

Tensi Bawah < 60 mmHg
""")

    with k2:
        st.success("""
**Normal**

Tensi Atas 90–119 mmHg

Tensi Bawah 60–79 mmHg
""")

    with k3:
        st.warning("""
**Pre Hipertensi**

Tensi Atas 120–139 mmHg

Tensi Bawah 80–89 mmHg
""")

    with k4:
        st.error("""
**Hipertensi**

Tensi Atas ≥ 140 mmHg

Tensi Bawah ≥ 90 mmHg
""")

    st.divider()
    
    # ======================================
    # DATA GRAFIK
    # ======================================

    kategori = [
        "Hipotensi",
        "Normal",
        "Pre Hipertensi",
        "Hipertensi"
    ]

    jumlah = [
        hipo,
        normal,
        pre,
        hiper
    ]

    col1, col2 = st.columns(2)

    # ======================================
    # BAR CHART
    # ======================================

    with col1:

        st.subheader(
            "Grafik Kategori Tekanan Darah"
        )

        fig, ax = plt.subplots(
            figsize=(7,5)
        )

        ax.bar(
            kategori,
            jumlah
        )

        ax.set_xlabel(
            "Kategori"
        )

        ax.set_ylabel(
            "Jumlah Pegawai"
        )

        ax.set_title(
            "Distribusi Kategori Tekanan Darah"
        )

        # tampilkan jumlah di atas batang
        for i, v in enumerate(jumlah):

            ax.text(
                i,
                v,
                str(v),
                ha="center",
                va="bottom",
                fontsize=10
            )

        st.pyplot(fig)

    # ======================================
    # PIE CHART
    # ======================================

    with col2:

        st.subheader(
            "Persentase Kategori"
        )

        fig2, ax2 = plt.subplots(
            figsize=(7,5)
        )

        if sum(jumlah) > 0:

            ax2.pie(
                jumlah,
                labels=kategori,
                autopct="%1.1f%%",
                startangle=90
            )

            ax2.axis("equal")

            st.pyplot(fig2)

        else:

            st.info(
                "Belum ada data untuk ditampilkan."
            )

    st.divider()
    
    st.subheader("Tren Kategori Tekanan Darah per Bulan")

    sheet_names = get_sheet_names()

    trend_data = []

    for sheet in sheet_names:

        df_sheet = load_data(sheet)

        if "Kategori Tekanan Darah" in df_sheet.columns:
            kolom = "Kategori Tekanan Darah"
        else:
            kolom = "Kategori"

        trend_data.append({
            "Periode": sheet,
            "Hipotensi": (df_sheet[kolom] == "Hipotensi").sum(),
            "Normal": (df_sheet[kolom] == "Normal").sum(),
            "Pre Hipertensi": (df_sheet[kolom] == "Pre Hipertensi").sum(),
            "Hipertensi": (df_sheet[kolom] == "Hipertensi").sum()
        })

    trend = pd.DataFrame(trend_data)

    c1, c2 = st.columns(2)
    c3, c4 = st.columns(2)

    grafik = [
        ("Hipotensi", c1),
        ("Normal", c2),
        ("Pre Hipertensi", c3),
        ("Hipertensi", c4),
    ]

    for kategori, col in grafik:

        with col:

            fig, ax = plt.subplots(figsize=(6,3))

            ax.plot(
                trend["Periode"],
                trend[kategori],
                marker="o"
            )

            ax.set_title(kategori)
            ax.set_xlabel("Periode")
            ax.set_ylabel("Jumlah")
            ax.tick_params(axis="x", rotation=45)

            st.pyplot(fig)
            
    st.divider()
    st.subheader("Tren Kategori Tekanan Darah per Tahun")
    # ===========================
    # TREN TAHUNAN
    # ===========================

    sheet_names = get_sheet_names()

    trend_tahun = []

    for sheet in sheet_names:

        df_sheet = load_data(sheet)

        # Samakan nama kolom kategori
        if "Kategori Tekanan Darah" in df_sheet.columns:
            kolom = "Kategori Tekanan Darah"
        else:
            kolom = "Kategori"

        # Ambil tahun dari nama sheet
        try:
            tahun = sheet.split()[-1]
        except:
            continue

        trend_tahun.append({
            "Tahun": tahun,
            "Hipotensi": (df_sheet[kolom] == "Hipotensi").sum(),
            "Normal": (df_sheet[kolom] == "Normal").sum(),
            "Pre Hipertensi": (df_sheet[kolom] == "Pre Hipertensi").sum(),
            "Hipertensi": (df_sheet[kolom] == "Hipertensi").sum()
        })

    trend_tahun = (
        pd.DataFrame(trend_tahun)
        .groupby("Tahun", as_index=False)
        .sum()
    )

    fig, ax = plt.subplots(figsize=(10,5))

    ax.plot(
        trend_tahun["Tahun"],
        trend_tahun["Hipotensi"],
        marker="o",
        label="Hipotensi"
    )

    ax.plot(
        trend_tahun["Tahun"],
        trend_tahun["Normal"],
        marker="o",
        label="Normal"
    )

    ax.plot(
        trend_tahun["Tahun"],
        trend_tahun["Pre Hipertensi"],
        marker="o",
        label="Pre Hipertensi"
    )

    ax.plot(
        trend_tahun["Tahun"],
        trend_tahun["Hipertensi"],
        marker="o",
        label="Hipertensi"
    )

    ax.set_title("Tren Kategori Tekanan Darah per Tahun")

    ax.set_xlabel("Tahun")

    ax.set_ylabel("Jumlah Pegawai")

    ax.legend()

    ax.grid(True)

    st.pyplot(fig)
        
    st.caption(
        "Dashboard Monitoring Tekanan Darah | Badan Pusat Statistik Provinsi Sumatera Selatan"
    )
            
# ======================================
# MAIN
# ======================================
dashboard()