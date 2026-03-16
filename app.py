import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# 1. SETINGAN HALAMAN
st.set_page_config(page_title="Sistem UKS Digital", layout="wide", page_icon="🏥")

# 2. SISTEM LOGIN
def login():
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        st.title("🔐 Login Sistem UKS")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Masuk"):
            if username == "admin@gmail.com" and password == "uks123":
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Username atau Password salah!")
        st.stop()

login()

# 3. FUNGSI DATABASE EXCEL
def load_data(file_name, columns):
    if os.path.exists(file_name):
        return pd.read_excel(file_name)
    else:
        return pd.DataFrame(columns=columns)

def save_data(df, file_name):
    df.to_excel(file_name, index=False)

# File Database
FILE_PASIEN = "data_pasien_uks.xlsx"
FILE_OBAT = "data_stok_obat.xlsx"
FILE_KEGIATAN = "data_laporan_kegiatan.xlsx"

df_sakit = load_data(FILE_PASIEN, ['Tanggal', 'Nama', 'Kelas', 'Keluhan', 'Obat'])
df_obat = load_data(FILE_OBAT, ['Obat', 'Stok', 'Satuan'])
df_kegiatan = load_data(FILE_KEGIATAN, ['Tanggal', 'Kegiatan', 'Peserta', 'Catatan'])

if df_obat.empty:
    df_obat = pd.DataFrame([
        {'Obat': 'Paracetamol', 'Stok': 50, 'Satuan': 'Tablet'},
        {'Obat': 'Betadine', 'Stok': 10, 'Satuan': 'Botol'}
    ])
    save_data(df_obat, FILE_OBAT)

# 4. SIDEBAR MENU
with st.sidebar:
    st.title("🏥 Menu Utama")
    menu = st.radio("Pilih Menu:", ["Dashboard", "Input Pasien", "Stok Obat", "Laporan Kegiatan"])
    st.divider()
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

# 5. HALAMAN DASHBOARD
if menu == "Dashboard":
    st.title("📊 Dashboard Monitoring UKS")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Pasien", len(df_sakit))
    c2.metric("Stok Obat", len(df_obat))
    c3.metric("Kegiatan", len(df_kegiatan))

    if not df_sakit.empty:
        st.subheader("Tren Siswa Sakit")
        df_sakit['Tanggal'] = pd.to_datetime(df_sakit['Tanggal'])
        df_trend = df_sakit.groupby(df_sakit['Tanggal'].dt.date).size().reset_index(name='Jumlah')
        fig = px.area(df_trend, x='Tanggal', y='Jumlah', markers=True)
        st.plotly_chart(fig, use_container_width=True)

# 6. HALAMAN INPUT PASIEN
elif menu == "Input Pasien":
    st.title("🤒 Input Pasien")
    with st.form("form_sakit"):
        tgl = st.date_input("Tanggal")
        nama = st.text_input("Nama Siswa")
        kls = st.selectbox("Kelas", ["X", "XI", "XII"])
        klh = st.text_input("Keluhan")
        obt = st.selectbox("Obat", df_obat['Obat'].tolist())
        if st.form_submit_button("Simpan Data"):
            new_row = pd.DataFrame([{'Tanggal': str(tgl), 'Nama': nama, 'Kelas': kls, 'Keluhan': klh, 'Obat': obt}])
            df_sakit = pd.concat([df_sakit, new_row], ignore_index=True)
            save_data(df_sakit, FILE_PASIEN)
            
            # Kurangi stok obat
            df_obat.loc[df_obat['Obat'] == obt, 'Stok'] -= 1
            save_data(df_obat, FILE_OBAT)
            st.success("Data Tersimpan!")
            st.rerun()

# 7. HALAMAN STOK OBAT
elif menu == "Stok Obat":
    st.title("💊 Inventaris Obat")
    st.dataframe(df_obat, use_container_width=True)
    with st.expander("Tambah Obat Baru"):
        with st.form("f_obat"):
            n_o = st.text_input("Nama Obat")
            s_o = st.number_input("Jumlah", min_value=1)
            st_o = st.text_input("Satuan")
            if st.form_submit_button("Tambah"):
                df_obat = pd.concat([df_obat, pd.DataFrame([{'Obat':n_o, 'Stok':s_o, 'Satuan':st_o}])], ignore_index=True)
                save_data(df_obat, FILE_OBAT)
                st.rerun()

# 8. HALAMAN LAPORAN KEGIATAN
else:
    st.title("📅 Laporan Kegiatan")
    with st.form("f_keg"):
        t_k = st.date_input("Tanggal")
        n_k = st.text_input("Nama Kegiatan")
        p_k = st.number_input("Peserta", min_value=0)
        if st.form_submit_button("Simpan"):
            df_kegiatan = pd.concat([df_kegiatan, pd.DataFrame([{'Tanggal':str(t_k), 'Kegiatan':n_k, 'Peserta':p_k}])], ignore_index=True)
            save_data(df_kegiatan, FILE_KEGIATAN)
            st.success("Tersimpan!")
    st.dataframe(df_kegiatan, use_container_width=True)