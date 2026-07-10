import gspread
import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials

# ==========================================
# KONEKSI GOOGLE SHEETS
# ==========================================

scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

try:
    # Streamlit Cloud
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=scope
    )
except Exception:
    # Local
    creds = Credentials.from_service_account_file(
        "credentials/dashboard-tekanan-darah-dad01a993702.json",
        scopes=scope
    )

client = gspread.authorize(creds)

sheet = client.open(
    "06_092026_Daftar Nama Tensi Darah Rutin"
)


# ==========================================
# AMBIL SEMUA SHEET BULAN
# ==========================================
@st.cache_data(
    ttl=300,
    show_spinner=False
    )
def get_sheet_names():

    all_sheet = sheet.worksheets()

    exclude = [
        "Daftar Nama",
        "[Template]",
        "Daftar Pegawai"
    ]

    sheet_names = []

    for s in all_sheet:

        if s.title not in exclude:
            sheet_names.append(
                s.title
            )

    return sheet_names


# ==========================================
# LOAD DATA BERDASARKAN BULAN
# ==========================================
@st.cache_data(ttl=60, show_spinner=False)
def load_data(nama_sheet):

    ws = sheet.worksheet(nama_sheet)

    data = ws.get_all_values()

    if len(data) == 0:
        return pd.DataFrame()

    # Cek format sheet
    if data[0][0] == "NIP":
        # format baru
        header = data[0]
        rows = data[1:]
    else:
        # format lama
        header = data[7]
        rows = data[8:]

    df = pd.DataFrame(rows, columns=header)

    if "Kategori" in df.columns and "Kategori Tekanan Darah" not in df.columns:
        df.rename(columns={"Kategori": "Kategori Tekanan Darah"}, inplace=True)

    return df

# ==========================================
# RIWAYAT TEKANAN DARAH PEGAWAI
# ==========================================
@st.cache_data(
    ttl=300,
    show_spinner=False
    )
def get_history_by_name(nama):

    hasil = []

    daftar_bulan = get_sheet_names()

    for bulan in daftar_bulan:

        ws = sheet.worksheet(bulan)

        data = ws.get_all_values()
        
        if data[0][0] == "NIP":
            # format baru
            header = data[0]
            rows = data[1:]
        else:
            # format lama
            header = data[7]
            rows = data[8:]
            
        df = pd.DataFrame(
            rows,
            columns=header
        )
        
        data = df[
            df["Nama"].str.lower() == nama.lower()
        ]
        
        if not data.empty:

            row = data.iloc[0]

            hasil.append({

                "Bulan": bulan,
                "Nama": row["Nama"],
                "NIP": row["NIP"],
                "Tim": row["Tim"],
                "Tensi Atas": row["Tensi Atas"],
                "Tensi Bawah": row["Tensi Bawah"],
                "Detak Jantung": row["Detak Jantung"],
                "Kategori":
                row.get(
                    "Kategori Tekanan Darah",
                    row.get("Kategori","")
                )

            })
            
    st.write(pd.DataFrame(hasil))

    return pd.DataFrame(hasil)

# ==========================================
# LOGIN BERDASARKAN NIP
# ==========================================
@st.cache_data(
    ttl=300,
    show_spinner=False
)
def get_history_by_nip(nip):

    hasil = []

    daftar_bulan = get_sheet_names()

    for bulan in daftar_bulan:

        ws = sheet.worksheet(bulan)

        data = ws.get_all_values()

        if data[0][0] == "NIP":
            # format baru
            header = data[0]
            rows = data[1:]
        else:
            # format lama
            header = data[7]
            rows = data[8:]

        df = pd.DataFrame(
            rows,
            columns=header
        )

        data = df[
            df["NIP"].astype(str) == str(nip)
        ]

        if not data.empty:

            row = data.iloc[0]

            hasil.append({

                "Bulan": bulan,
                "Nama": row["Nama"],
                "NIP": row["NIP"],
                "Tim": row["Tim"],
                "Tensi Atas": row["Tensi Atas"],
                "Tensi Bawah": row["Tensi Bawah"],
                "Detak Jantung": row["Detak Jantung"],
                "Kategori":
                row.get(
                    "Kategori Tekanan Darah",
                    row.get("Kategori", "")
                )

            })
            
    st.write(hasil)

    return pd.DataFrame(hasil)

# ==========================================
# AMBIL SEMUA RIWAYAT PEGAWAI
# ==========================================

@st.cache_data(
    ttl=300,
    show_spinner=False
)
def get_all_history():

    hasil=[]

    daftar_bulan = get_sheet_names()

    for bulan in daftar_bulan:

        ws = sheet.worksheet(bulan)

        data = ws.get_all_values()

        if len(data) >= 8:
            header = data[7]
            rows = data[8:]
        else:
            header = data[0]
            rows = data[1:]

        df = pd.DataFrame(
            rows,
            columns=header
        )
        
        # jika sheet memakai nama "Kategori"
        if "Kategori" not in df.columns and "Kategori Tekanan Darah" in df.columns:
            df["Kategori"] = df["Kategori Tekanan Darah"]

        #ambil kolom yang diperlukan
        kolom = [
            "NIP",
            "Nama",
            "Tim",
            "Tensi Atas",
            "Tensi Bawah",
            "Detak Jantung",
            "Kategori"
        ]

        kolom_ada = []

        for k in kolom:
            if k in df.columns:
                kolom_ada.append(k)

        df = df[kolom_ada]
        
        df["Bulan"] = bulan
        
        hasil.append(df)   
        
    if len(hasil)>0:
        
        return pd.concat(
            hasil,
            ignore_index=True
        )    

    return pd.DataFrame()

# ==========================================
# SIMPAN PEMERIKSAAN
# ==========================================

def simpan_pemeriksaan(
    nip,
    nama,
    tim,
    bulan,
    tahun,
    tensi_atas,
    tensi_bawah,
    detak_jantung,
    kategori
):

    import pandas as pd
    nama_sheet = f"{bulan} {tahun}"

    try:
        ws = sheet.worksheet(nama_sheet)

    except:

        ws = sheet.add_worksheet(
            title=nama_sheet,
            rows=10000,
            cols=10
        )
        
        ws.append_row([
            "NIP",
            "Nama",
            "Tim",
            "Tensi Atas",
            "Tensi Bawah",
            "Detak Jantung",
            "Kategori"
        ])
        
    # ==========================
    # CEK DUPLIKAT
    # ==========================
    data_lama = ws.get_all_records()

    nip_input = str(nip).strip()

    for row in data_lama:

        nip_sheet = str(
            row.get("NIP","")
        ).strip()

        # jika NIP sudah ada di bulan ini
        if nip_sheet == nip_input:

            return False
        
    # bersihkan data
    data = [
        nip,
        nama,
        tim,
        tensi_atas,
        tensi_bawah,
        detak_jantung,
        kategori
    ]
    
    data_bersih=[]
    
    for x in data:
        if pd.isna(x):
            x=""
            
        data_bersih.append(str(x))
        
    ws.append_row(data_bersih)
    return True

# ==========================================
# HAPUS PEMERIKSAAN
# ==========================================

def hapus_pemeriksaan(
    nip,
    bulan,
    tahun
):

    nama_sheet = f"{bulan} {tahun}"

    ws = sheet.worksheet(
        nama_sheet
    )

    data = ws.get_all_records()

    for i,row in enumerate(
        data,
        start=2
    ):

        if str(row["NIP"]) == str(nip):

            ws.delete_rows(i)

            return True

    return False


# ==========================================
# UPDATE PEMERIKSAAN
# ==========================================

def update_pemeriksaan(
    nip,
    bulan,
    tahun,
    tensi_atas,
    tensi_bawah,
    detak_jantung,
    kategori
):

    nama_sheet = f"{bulan} {tahun}"

    ws = sheet.worksheet(
        nama_sheet
    )

    data = ws.get_all_records()

    for i,row in enumerate(
        data,
        start=2
    ):

        if str(row["NIP"]) == str(nip):

            ws.update(
                f"D{i}:G{i}",
                [[
                    tensi_atas,
                    tensi_bawah,
                    detak_jantung,
                    kategori
                ]]
            )

            return True

    return False

#daftar pegawai
@st.cache_data(
    ttl=300,
    show_spinner=False
)
def get_daftar_pegawai():

    ws = sheet.worksheet("Daftar Pegawai")

    data = ws.get_all_values()

    header = data[7]      # baris 8
    rows = data[8:]       # mulai baris 9

    return pd.DataFrame(rows, columns=header)

# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    print("\nDaftar Bulan:")

    bulan = get_sheet_names()

    for b in bulan:
        print("-", b)

    print("\nLoad data:")

    df = load_data(bulan[0])

    print(df.head())