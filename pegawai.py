import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.google_sheet import get_history_by_nip
DEFAULT_PASSWORD = "bps123"

from utils.google_sheet import (
    get_history_by_name,
    simpan_pemeriksaan,
    hapus_pemeriksaan,
    update_pemeriksaan,
    get_all_history,
    get_daftar_pegawai
)

def halaman_pegawai():
    
    # simpan riwayat agar tidak hilang saat rerun
    if "history" not in st.session_state:
        st.session_state.history = None
        
    if "pegawai_login" not in st.session_state:
        st.session_state.pegawai_login = False
        
    if "edit_mode" not in st.session_state:
        st.session_state.edit_mode = False
        
    if "update_success" not in st.session_state:
        st.session_state.update_success = False
        
    if "save_success" not in st.session_state:
        st.session_state.save_success = False


    # Session Login
    if "history" not in st.session_state:
        st.session_state.history = None
        
    # Login
    if st.session_state.history is None:
        st.title("Login")
        st.write(
            "Silahkan login menggunakan NIP dan Password"
        )

        nip = st.text_input(
            "NIP",
            placeholder="Masukkan NIP"
        )
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Masukkan Password"
        )

        login = st.button(
            "Login",
            use_container_width=True
        )
        
        if login:
        
            if password != DEFAULT_PASSWORD:
                st.error("Password salah.")
                st.stop()

            with st.spinner("login..."):
                history = get_all_history()

            if history.empty:
                st.error("NIP tidak ditemukan.")
                st.stop()

            st.session_state.history = history

            st.rerun()
            
    else:

        daftar_pegawai = get_daftar_pegawai()

        pegawai_pilih = st.selectbox(
            "Pilih Pegawai",
            daftar_pegawai["Nama"].tolist()
        )

        data_pegawai = daftar_pegawai[
            daftar_pegawai["Nama"] == pegawai_pilih
        ].iloc[0]

        history_all = get_all_history()

        history = history_all[
            history_all["NIP"].astype(str) == str(data_pegawai["NIP"])
        ]

        if history.empty:

            history = pd.DataFrame([{
                "NIP": data_pegawai["NIP"],
                "Nama": data_pegawai["Nama"],
                "Tim": data_pegawai["Tim"]
            }])

        nama = data_pegawai["Nama"]

        st.success("Login berhasil.")

        # ===========================
        # IDENTITAS PEGAWAI
        # ===========================
        c1, c2, c3 = st.columns(3)

        with c1:
            st.markdown(f"""
            <div style="font-size:15px;color:#666;">NIP</div>
            <div style="
                font-size:18px;
                font-weight:500;
                font-family: Arial, sans-serif;
                word-break: break-word;
            ">
                {history.iloc[0]["NIP"]}
            </div>
            """, unsafe_allow_html=True)

        with c2:
            st.markdown(f"""
            <div style="font-size:15px;color:#666;">Nama</div>
            <div style="
                font-size:18px;
                font-weight:500;
                font-family: Arial, sans-serif;
                word-break: break-word;
            ">
                {history.iloc[0]["Nama"]}
            </div>
            """, unsafe_allow_html=True)

        with c3:
            st.markdown(f"""
            <div style="font-size:15px;color:#666;">Tim</div>
            <div style="
                font-size:18px;
                font-weight:500;
                font-family: Arial, sans-serif;
                word-break: break-word;
            ">
                {history.iloc[0]["Tim"]}
            </div>
            """, unsafe_allow_html=True)
        
        #kelola data
        st.subheader("Kelola Data")

        bulan_pilih = st.selectbox(
            "Pilih Bulan Pemeriksaan",
            history["Bulan"]
        )
        
        st.markdown("""
        <style>

        /* Kelola Data */
        div[data-testid="stHorizontalBlock"]:nth-of-type(1) > div:nth-child(1) button{
            background:#2E7D32 !important;
        }

        div[data-testid="stHorizontalBlock"]:nth-of-type(1) > div:nth-child(2) button{
            background:#F9A825 !important;
        }

        div[data-testid="stHorizontalBlock"]:nth-of-type(1) > div:nth-child(3) button{
            background:#D32F2F !important;
        }

        </style>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="btn-tambah">', unsafe_allow_html=True)

            if st.button(
                "Tambah Data",
                use_container_width=True
            ):
                st.session_state.tambah_popup = True

            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="btn-edit">', unsafe_allow_html=True)

            if st.button(
                "Edit Data",
                use_container_width=True
            ):
                st.session_state.edit_popup = True

            st.markdown('</div>', unsafe_allow_html=True)

        with col3:
            st.markdown('<div class="btn-hapus">', unsafe_allow_html=True)

            if st.button(
                "Hapus Data",
                use_container_width=True
            ):
                st.session_state.hapus_popup = True

            st.markdown('</div>', unsafe_allow_html=True)
            
        #Popup tambah
        if st.session_state.get("tambah_popup", False):
    
            @st.dialog("Tambah Pemeriksaan")
            def popup_tambah():

                from datetime import datetime
                
                bulan = st.selectbox(
                    "Bulan",
                    [
                        "Januari","Februari","Maret",
                        "April","Mei","Juni",
                        "Juli","Agustus","September",
                        "Oktober","November","Desember"
                    ]
                )   
                
                tahun = st.selectbox(
                    "Tahun",
                    list(range(
                        datetime.now().year-1,
                        datetime.now().year+6
                    ))
                )
                
                tensi_atas=st.number_input(
                    "Tensi Atas",
                    min_value=50
                )

                tensi_bawah=st.number_input(
                    "Tensi Bawah",
                    min_value=30
                )

                detak=st.number_input(
                    "Detak Jantung",
                    min_value=40
                )
                
                if tensi_atas < 90 or tensi_bawah < 60:
                    kategori="Hipotensi"

                elif tensi_atas >=140 or tensi_bawah>=90:
                    kategori="Hipertensi"

                elif tensi_atas >=120 or tensi_bawah>=80:
                    kategori="Pre Hipertensi"
                    
                else:
                    kategori="Normal"

                st.info(
                    f"Kategori : {kategori}"
                )

                c1,c2=st.columns(2)
                
                with c1:

                    if st.button(
                        "Simpan"
                    ):
                        
                        berhasil=simpan_pemeriksaan(
                            history.iloc[0]["NIP"],
                            history.iloc[0]["Nama"],
                            history.iloc[0]["Tim"],
                            bulan,
                            str(tahun),
                            tensi_atas,
                            tensi_bawah,
                            detak,
                            kategori
                        )
                        
                        if berhasil:
    
                            st.cache_data.clear()

                            st.session_state.history = get_all_history()

                            st.session_state.tambah_popup = False

                            st.rerun()
                            
                        else:
                            st.warning(
                                f"Data {bulan} {tahun} sudah ada"
                            )
                with c2:

                    if st.button(
                        "Batal"
                    ):

                        st.session_state.tambah_popup=False
                        st.rerun()
                        
            popup_tambah()
            
            
        #Popup edit
        if st.session_state.get("edit_popup", False):
    
            @st.dialog("Edit Pemeriksaan")
            def popup_edit():
                
                bulan_pilih = st.selectbox(
                "Pilih Pemeriksaan",
                history["Bulan"].tolist()
                )
                
                data_edit = history[
                    history["Bulan"] == bulan_pilih
                ].iloc[0]

                tensi_atas_awal = int(data_edit["Tensi Atas"]) if str(data_edit["Tensi Atas"]).strip() else 0

                tensi_atas_edit = st.number_input(
                    "Tensi Atas",
                    value=tensi_atas_awal
                )

                tensi_bawah_awal = int(data_edit["Tensi Bawah"]) if str(data_edit["Tensi Bawah"]).strip() else 0

                tensi_bawah_edit = st.number_input(
                    "Tensi Bawah",
                    value=tensi_bawah_awal
                )

                detak_awal = int(data_edit["Detak Jantung"]) if str(data_edit["Detak Jantung"]).strip() else 0

                detak_edit = st.number_input(
                    "Detak Jantung",
                    value=detak_awal
                )

                if tensi_atas_edit < 90 or tensi_bawah_edit < 60:
                    kategori = "Hipotensi"

                elif tensi_atas_edit >= 140 or tensi_bawah_edit >= 90:
                    kategori = "Hipertensi"

                elif tensi_atas_edit >= 120 or tensi_bawah_edit >= 80:
                    kategori = "Pre Hipertensi"
                            
                else:
                    kategori = "Normal"

                st.info(
                    f"Kategori : {kategori}"
                )

                c1,c2 = st.columns(2)

                with c1:

                    if st.button(
                        "Simpan"
                    ):
                        
                        bulan = bulan_pilih.split()[0]
                        tahun = bulan_pilih.split()[1]

                        berhasil = update_pemeriksaan(
                            history.iloc[0]["NIP"],
                            bulan,
                            tahun,
                            tensi_atas_edit,
                            tensi_bawah_edit,
                            detak_edit,
                            kategori
                        )
                                
                        if berhasil:
            
                            st.cache_data.clear()

                            st.session_state.history = get_all_history()

                            st.session_state.edit_popup = False

                            st.rerun()
    
                        else:
                            st.error(
                                "Data gagal diperbarui"
                            )
                            
                with c2:
                    if st.button(
                        "Batal"
                    ):
                        st.session_state.edit_popup=False
                        st.rerun()

            popup_edit()    
            
        #Popup hapus
        if st.session_state.get("hapus_popup", False):
            
            @st.dialog("Konfirmasi Hapus")
            def popup_hapus():
                
                bulan_pilih = st.selectbox(
                    "Pilih Pemeriksaan",
                    history["Bulan"].tolist()
                )             

                st.warning(
                    f"Anda yakin ingin menghapus data {bulan_pilih}?"
                )
                
                c1,c2 = st.columns(2)

                with c1:
                    if st.button("Ya"):

                        bulan = bulan_pilih.split()[0]
                        tahun = bulan_pilih.split()[1]

                        berhasil = hapus_pemeriksaan(
                            history.iloc[0]["NIP"],
                            bulan,
                            tahun
                        )
                                  
                        if berhasil:
    
                            st.cache_data.clear()

                            st.session_state.history = get_all_history()

                            st.session_state.hapus_popup = False

                            st.rerun()
                            
                        else:
                            st.error(
                                "Data gagal dihapus"
                            ) 
                                
                with c2:
                    if st.button("Tidak"):
                        
                        st.session_state.hapus_popup=False
                        st.rerun()
                        
            popup_hapus()
            
        st.divider()
        
        # ===========================
        # TABEL RIWAYAT
        # ===========================

        st.subheader("Riwayat Pemeriksaan")

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )
        
        if st.session_state.update_success:
            st.success("Data berhasil diperbarui")
            st.session_state.update_success = False

        # ==========================
        # GRAFIK KATEGORI
        # ==========================

        kategori_map = {
            "Hipotensi": 1,
            "Normal": 2,
            "Pre Hipertensi": 3,
            "Hipertensi": 4
        }

        if "Kategori" in history.columns:
            history["Kategori Angka"] = history["Kategori"].map(kategori_map)
        elif "Kategori Tekanan Darah" in history.columns:
            history["Kategori Angka"] = history["Kategori Tekanan Darah"].map(kategori_map)
        else:
            st.error("Kolom kategori tidak ditemukan.")
            st.stop()

        fig, ax = plt.subplots(figsize=(10,4))

        ax.plot(
            history["Bulan"],
            history["Kategori Angka"],
            marker="o"
        )

        ax.set_title("Perkembangan Kategori Tekanan Darah")
        ax.set_xlabel("Bulan")
        ax.set_ylabel("Kategori")

        ax.set_yticks([1,2,3,4])
        ax.set_yticklabels([
            "Hipotensi",
            "Normal",
            "Pre Hipertensi",
            "Hipertensi"
        ])

        st.pyplot(fig)

        st.divider()
            
        # ===========================
        # LOGOUT
        # ===========================
        st.divider()
        
        col1, col2, col3 = st.columns([1,3,1])

        with col2:
            st.markdown('<div class="logout-btn">', unsafe_allow_html=True)
            if st.button(
                "Logout",
                use_container_width=True
            ):

                st.session_state.history = None
                st.cache_data.clear()

                st.rerun()
                
            st.markdown('</div>', unsafe_allow_html=True)