import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import gdown
import os

st.set_page_config(
    page_title="E-Commerce Dashboard",
    layout="wide"
)

st.title("E-Commerce Public Dataset Dashboard by Abdel MISNANDI ")
st.markdown("Dashboard ini menyajikan hasil analisis data transaksi e-commerce Brasil periode 2016–2018 ( CODING CAMP PROJECT )")

warna_utama = '#2E86AB'
warna_aksen = '#F39C12'
warna_netral = '#5D6D7E'

@st.cache_data
def load_data():
    all_data_id = '1QOFXS4vjRKXCW90Cilc6BAK3jrzYW2yz'
    rfm_data_id = '1M3HiQVuEybvZrS8eKWSe_gePfeUU6MKs'
    
    #all_data.csv
    url_all = f'https://drive.google.com/uc?id={all_data_id}'
    gdown.download(url_all, 'all_data.csv', quiet=False)
    
    # rfm_data.csv
    url_rfm = f'https://drive.google.com/uc?id={rfm_data_id}'
    gdown.download(url_rfm, 'rfm_data.csv', quiet=False)
    
    
    all_df = pd.read_csv('all_data.csv')
    rfm_df = pd.read_csv('rfm_data.csv')
    
    # Hapus file setelah dibaca (opsional)
    os.remove('all_data.csv')
    os.remove('rfm_data.csv')
    
    all_df['order_purchase_timestamp'] = pd.to_datetime(all_df['order_purchase_timestamp'])
    return all_df, rfm_df

all_df, rfm_df = load_data()

st.sidebar.header("Filter Data")
tahun_tersedia = all_df['order_purchase_timestamp'].dt.year.unique()
tahun_pilihan = st.sidebar.multiselect(
    "Pilih Tahun",
    options=sorted(tahun_tersedia),
    default=sorted(tahun_tersedia)
)

kategori_tersedia = all_df['product_category_name_english'].dropna().unique()
kategori_pilihan = st.sidebar.multiselect(
    "Pilih Kategori",
    options=sorted(kategori_tersedia)
)

data_filter = all_df[all_df['order_purchase_timestamp'].dt.year.isin(tahun_pilihan)]
if kategori_pilihan:
    data_filter = data_filter[data_filter['product_category_name_english'].isin(kategori_pilihan)]

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Order", f"{data_filter['order_id'].nunique():,}")
with col2:
    st.metric("Total Pendapatan", f"Rp {data_filter['revenue'].sum():,.0f}")
with col3:
    st.metric("Pelanggan Unik", f"{data_filter['customer_unique_id'].nunique():,}")
with col4:
    avg_order = data_filter.groupby('order_id')['revenue'].sum().mean()
    st.metric("Rata-rata per Order", f"Rp {avg_order:,.0f}")

st.markdown("---")

st.header("TREN PENJUALAN DAN KATEGORI TERLARIS")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Tren Jumlah Order Bulanan")
    bulanan = data_filter.groupby(data_filter['order_purchase_timestamp'].dt.to_period('M')).agg({
        'order_id': 'nunique',
        'revenue': 'sum'
    }).reset_index()
    bulanan['order_purchase_timestamp'] = bulanan['order_purchase_timestamp'].astype(str)
    bulanan.columns = ['bulan', 'jumlah_order', 'pendapatan']

    fig, ax = plt.subplots(figsize=(10,5))
    ax.plot(bulanan['bulan'], bulanan['jumlah_order'], 
            marker='o', linewidth=2, color=warna_utama)
    ax.set_title('Jumlah Order per Bulan', fontsize=14)
    ax.set_xlabel('Bulan')
    ax.set_ylabel('Jumlah Order')
    plt.xticks(rotation=45)
    st.pyplot(fig)

with col2:
    st.subheader("10 Kategori dengan Pendapatan Tertinggi")
    kategori = data_filter.groupby('product_category_name_english')['revenue'].sum().reset_index()
    kategori = kategori.sort_values('revenue', ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(10,5))
    warna_bar = sns.color_palette("Blues_r", len(kategori))
    ax.barh(kategori['product_category_name_english'], kategori['revenue'], color=warna_bar)
    ax.set_title('10 Kategori dengan Pendapatan Tertinggi', fontsize=14)
    ax.set_xlabel('Total Pendapatan')
    ax.invert_yaxis()
    st.pyplot(fig)

st.markdown("---")

st.header("PELANGGAN PREMIUM")

threshold = rfm_df['monetary'].quantile(0.9)
premium = rfm_df[rfm_df['monetary'] >= threshold]
reguler = rfm_df[rfm_df['monetary'] < threshold]

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Proporsi Pelanggan")
    fig, ax = plt.subplots()
    ax.pie([len(premium), len(reguler)], 
        labels=['Premium', 'Reguler'],
        autopct='%1.1f%%',
        colors=[warna_utama, warna_aksen],
        startangle=90)
    st.pyplot(fig)

with col2:
    st.subheader("Rata-rata Nilai Belanja")
    fig, ax = plt.subplots()
    nilai = [premium['monetary'].mean(), reguler['monetary'].mean()]
    ax.bar(['Premium', 'Reguler'], nilai, color=[warna_utama, warna_aksen])
    ax.set_ylabel('Rata-rata (Rp)')
    for i, v in enumerate(nilai):
        ax.text(i, v + 5, f'Rp {v:,.0f}', ha='center', fontweight='bold')
    st.pyplot(fig)

with col3:
    st.subheader("Rata-rata Frekuensi")
    fig, ax = plt.subplots()
    frek = [premium['frequency'].mean(), reguler['frequency'].mean()]
    ax.bar(['Premium', 'Reguler'], frek, color=[warna_utama, warna_aksen])
    ax.set_ylabel('Rata-rata Transaksi')
    for i, v in enumerate(frek):
        ax.text(i, v + 0.03, f'{v:.1f}x', ha='center', fontweight='bold')
    st.pyplot(fig)

st.subheader("5 Negara Bagian dengan Pelanggan Premium Terbanyak")
data_premium = all_df[all_df['customer_unique_id'].isin(premium['customer_id'])]
top_state = data_premium.groupby('customer_state')['customer_unique_id'].nunique().sort_values(ascending=False).head(5)

fig, ax = plt.subplots(figsize=(10,5))
warna_state = sns.color_palette("Blues", len(top_state))
ax.bar(top_state.index, top_state.values, color=warna_state)
ax.set_title('5 Negara Bagian dengan Pelanggan Premium Terbanyak', fontsize=14)
ax.set_xlabel('Negara Bagian')
ax.set_ylabel('Jumlah Pelanggan Premium')
st.pyplot(fig)

st.markdown("---")

st.header("Analisis RFM")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Distribusi Recency")
    fig, ax = plt.subplots()
    ax.hist(rfm_df['recency'], bins=30, color=warna_utama, alpha=0.7, edgecolor='white')
    ax.set_xlabel('Hari sejak transaksi terakhir')
    ax.set_ylabel('Jumlah Pelanggan')
    st.pyplot(fig)

with col2:
    st.subheader("Distribusi Frequency")
    fig, ax = plt.subplots()
    freq_plot = rfm_df[rfm_df['frequency'] <= 10]['frequency']
    ax.hist(freq_plot, bins=10, color=warna_aksen, alpha=0.7, edgecolor='white')
    ax.set_xlabel('Jumlah Transaksi')
    ax.set_ylabel('Jumlah Pelanggan')
    st.pyplot(fig)

with col3:
    st.subheader("Distribusi Monetary")
    fig, ax = plt.subplots()
    mon_plot = rfm_df[rfm_df['monetary'] <= 2000]['monetary']
    ax.hist(mon_plot, bins=30, color=warna_netral, alpha=0.7, edgecolor='white')
    ax.set_xlabel('Total Belanja (Rp)')
    ax.set_ylabel('Jumlah Pelanggan')
    st.pyplot(fig)

if 'r_score' not in rfm_df.columns:
    rfm_df['r_score'] = pd.qcut(rfm_df['recency'], 5, labels=[5,4,3,2,1]).astype(int)
    rfm_df['f_score'] = pd.qcut(rfm_df['frequency'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
    rfm_df['m_score'] = pd.qcut(rfm_df['monetary'], 5, labels=[1,2,3,4,5]).astype(int)

def tentukan_segmen(row):
    if row['r_score'] >= 4 and row['f_score'] >= 4 and row['m_score'] >= 4:
        return 'Champions'
    elif row['r_score'] >= 4 and row['f_score'] >= 3 and row['m_score'] >= 3:
        return 'Loyal'
    elif row['r_score'] <= 2 and row['f_score'] >= 4 and row['m_score'] >= 4:
        return 'At Risk'
    elif row['r_score'] <= 2 and row['f_score'] <= 2 and row['m_score'] <= 2:
        return 'Lost'
    else:
        return 'Others'

rfm_df['segment'] = rfm_df.apply(tentukan_segmen, axis=1)

st.subheader("Distribusi Segmen Pelanggan")
seg_counts = rfm_df['segment'].value_counts().reset_index()
seg_counts.columns = ['Segmen', 'Jumlah']
seg_counts = seg_counts.sort_values('Jumlah', ascending=False)

fig, ax = plt.subplots(figsize=(10,6))
warna_seg = sns.color_palette("Blues", len(seg_counts))
warna_seg = [warna_seg[i] for i in range(len(seg_counts))]
bars = ax.bar(seg_counts['Segmen'], seg_counts['Jumlah'], color=warna_seg)
ax.set_title('Jumlah Pelanggan per Segmen', fontsize=14)
ax.set_xlabel('Segmen')
ax.set_ylabel('Jumlah Pelanggan')
plt.xticks(rotation=45)

for i, (bar, row) in enumerate(zip(bars, seg_counts.iterrows())):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20, 
            str(int(bar.get_height())), ha='center', fontweight='bold')

st.pyplot(fig)

st.subheader("Ringkasan Segmen")
ringkasan = rfm_df.groupby('segment').agg({
    'recency': 'mean',
    'frequency': 'mean',
    'monetary': 'mean',
    'customer_id': 'count'
}).rename(columns={'customer_id': 'jumlah'}).round(1)
ringkasan['monetary'] = ringkasan['monetary'].round(0)
ringkasan = ringkasan.reindex(seg_counts['Segmen'])
st.dataframe(ringkasan)