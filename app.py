import json
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="KPOP vs Indonesian Pop", layout="wide")

DATA_PATH = Path("data/processed/kworb_kpop_indopop_filtered.csv")
MODEL_PATH = Path("models/longevity_model.pkl")
METRICS_PATH = Path("models/metrics.json")

INDUSTRY_ORDER = ["Indonesian Pop", "KPOP"]
MOOD_ORDER = ["Galau/Sedih", "Senang", "Energik", "Tenang/Calm"]
WARNA_INDUSTRI = {"Indonesian Pop": "#E74C3C", "KPOP": "#2ECC71"}

@st.cache_data
def baca_data() -> pd.DataFrame:
    if not DATA_PATH.exists(): return pd.DataFrame()
    df = pd.read_csv(DATA_PATH)
    for col in ["Dataset_Rank","Days","T10","Peak_Rank","Peak_Count","PkStreams","Total"]:
        if col in df.columns: df[col] = pd.to_numeric(df[col], errors="coerce")
    if "Industry_Label" not in df.columns: df["Industry_Label"] = df["Genre_Group"]
    if "Music_Genre" not in df.columns: df["Music_Genre"] = "Unknown"
    if "Music_Subgenre" not in df.columns: df["Music_Subgenre"] = "Unknown"
    return df

def format_angka(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    out = df.copy()
    for col in cols:
        if col in out.columns:
            out[col] = out[col].map(lambda x: "-" if pd.isna(x) else f"{int(float(x)):,}")
    return out

def input_angka(label: str, default: int) -> int:
    raw = st.text_input(label, value=f"{default:,}")
    try: val = int(str(raw).replace(",", "").replace(".", "").strip())
    except ValueError: val = default
    st.caption(f"Nilai terbaca: **{val:,}**")
    return val

def buat_input_model(row: dict) -> pd.DataFrame:
    return pd.DataFrame([{
        "Genre_Group": row["Industry_Label"],
        "Industry_Label": row["Industry_Label"],
        "Music_Genre": row["Music_Genre"],
        "Mood_Class": row["Mood_Class"],
        "T10": row["T10"],
        "Peak_Rank": row["Peak_Rank"],
        "Peak_Count": row["Peak_Count"],
        "PkStreams": row["PkStreams"],
        "Total": row["Total"],
    }])

def tampilkan_proba(model, x):
    if hasattr(model, "predict_proba"):
        p = model.predict_proba(x)[0]
        classes = model.classes_
        prob = pd.DataFrame({"Kelas Ketahanan": classes, "Probabilitas": p})
        prob["Probabilitas"] = prob["Probabilitas"].map(lambda v: f"{v:.2%}")
        st.dataframe(prob, use_container_width=True, hide_index=True)

def tabel_lagu(data):
    tampilan = data.reset_index(drop=True).copy()
    tampilan.insert(0, "No Urut", range(1, len(tampilan) + 1))

    kolom_tabel = [
        "No Urut",
        "Artist",
        "Title",
        "Industry_Label",
        "Music_Genre",
        "Music_Subgenre",
        "Mood_Class",
        "Mood_Source",
        "Days",
        "T10",
        "Peak_Rank",
        "Peak_Count",
        "PkStreams",
        "Total",
    ]

    kolom_tabel = [kolom for kolom in kolom_tabel if kolom in tampilan.columns]
    tampilan = tampilan[kolom_tabel]

    rename_kolom = {
        "No Urut": "No",
        "Artist": "Artis",
        "Title": "Judul Lagu",
        "Industry_Label": "Label Industri",
        "Music_Genre": "Genre Musik",
        "Music_Subgenre": "Subgenre",
        "Mood_Class": "Mood",
        "Mood_Source": "Sumber Mood",
        "Days": "Hari di Chart",
        "T10": "Hari Top 10",
        "Peak_Rank": "Ranking Terbaik",
        "Peak_Count": "Jumlah Mencapai Peak",
        "PkStreams": "Peak Stream Harian",
        "Total": "Total Stream",
    }

    return tampilan.rename(columns=rename_kolom)

def format_number_short(value):
    try:
        value = float(value)
    except Exception:
        return "-"
    if value >= 1_000_000_000:
        return f"{value/1_000_000_000:.2f} Miliar"
    if value >= 1_000_000:
        return f"{value/1_000_000:.1f} Juta"
    return f"{value:,.0f}"

def show_insight_box(title, bullets):
    text = "**" + str(title) + "**\n\n"
    text += "\n".join([f"- {bullet}" for bullet in bullets])
    st.info(text)

df = baca_data()

st.title("Music Genre Intelligence and Song Longevity Prediction in Spotify Indonesia Daily Chart")
if df.empty:
    st.error("Dataset belum tersedia."); st.stop()

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "1. Ringkasan",
    "2. Label Industri vs Genre Musik",
    "3. Music Genre Intelligence",
    "4. Mood dan Ketahanan",
    "5. Faktor Ketahanan",
    "6. Machine Learning",
])

with tab1:
    st.header("1. Ringkasan Project")
    st.write("Di tab ini menampilkan lagu-lagu yang ingin di analisis berdasarkan metrik artis, judul lagu, label industri, genre musik, sub genre, mood lagu, sumber mood, hari di chart, hari di top 10 chart, ranking terbaik selama di chart, jumlah hari selama mencapai puncak di chart, puncak stream harian tertinggi, total stream.")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Jumlah Lagu", f"{len(df):,}")
    c2.metric("KPOP", f"{(df['Industry_Label']=='KPOP').sum():,}")
    c3.metric("Indonesian Pop", f"{(df['Industry_Label']=='Indonesian Pop').sum():,}")
    c4.metric("Jumlah Genre Musik", f"{df['Music_Genre'].nunique():,}")

    try:
        top_genre_days = df.groupby("Music_Genre")["Days"].median().reset_index(name="Median_Days").sort_values("Median_Days", ascending=False).iloc[0]
        top_genre_stream = df.groupby("Music_Genre")["Total"].sum().reset_index(name="Total_Stream").sort_values("Total_Stream", ascending=False).iloc[0]
    except Exception:
        pass

    st.subheader("Tabel Lagu yang Dianalisis")
    st.dataframe(tabel_lagu(df), use_container_width=True, hide_index=True)

with tab2:
    st.header("2. Label Industri vs Genre Musik")
    st.write("Di tab ini dijelaskan bahwa KPOP dan Indonesian Pop bukan genre musik, lebih cocok disebut label industri. Semua lagu yang terdapat pada dataset terdiri dari genre musik seperti alternative pop, folk pop, indie pop, pop, pop ballad, pop rock, alternative r&b, dance pop, disco pop, edm pop, hip-hop pop, r&b pop.")
    industry = df['Industry_Label'].value_counts().reindex(INDUSTRY_ORDER, fill_value=0).reset_index()
    industry.columns = ['Label Industri','Jumlah Lagu']
    fig1 = px.bar(industry, x='Label Industri', y='Jumlah Lagu', color='Label Industri', text='Jumlah Lagu', title='Jumlah Lagu Berdasarkan Label Industri', color_discrete_map=WARNA_INDUSTRI)
    st.plotly_chart(fig1, use_container_width=True)
    gi = df.groupby(['Industry_Label','Music_Genre']).size().reset_index(name='Jumlah Lagu')
    fig2 = px.bar(gi, x='Music_Genre', y='Jumlah Lagu', color='Industry_Label', barmode='group', title='Sebaran Genre Musik di Dalam KPOP dan Indonesian Pop', labels={'Music_Genre':'Genre Musik','Industry_Label':'Label Industri'}, color_discrete_map=WARNA_INDUSTRI)
    st.plotly_chart(fig2, use_container_width=True)
    
with tab3:
    st.header("3. Music Genre Intelligence")
    st.write("Di tab ini menganalisis genre musik berdasarkan dua sisi utama: pertama dari ketahanan chart atau longevity dan kedua dari volume streaming. Longevity dibaca dari (median hari sebuah lagu selama di chart), sedangkan performa konsumsi dibaca dari (total stream dan median total stream sebuah lagu selama di chart).")
    summary = df.groupby('Music_Genre').agg(Jumlah_Lagu=('Title','count'), Median_Days=('Days','median'), Median_Total=('Total','median'), Total_Stream=('Total','sum'), Median_Peak_Stream=('PkStreams','median')).reset_index().sort_values('Median_Days', ascending=False)
    show = summary.copy()
    for col in ['Median_Days','Median_Total','Total_Stream','Median_Peak_Stream']:
        show[col] = show[col].map(lambda x: f"{x:,.0f}")
    st.dataframe(show.rename(columns={'Music_Genre':'Genre Musik','Jumlah_Lagu':'Jumlah Lagu','Median_Days':'Median Hari di Chart','Median_Total':'Median Total Stream','Total_Stream':'Total Stream','Median_Peak_Stream':'Median Peak Stream'}), use_container_width=True, hide_index=True)

    try:
        longevity_rank = summary.sort_values("Median_Days", ascending=False).head(3)
        stream_rank = summary.sort_values("Total_Stream", ascending=False).head(3)
        longevity_text = ", ".join([f"{r['Music_Genre']} ({r['Median_Days']:,.0f} hari)" for _, r in longevity_rank.iterrows()])
        stream_text = ", ".join([f"{r['Music_Genre']} ({format_number_short(r['Total_Stream'])})" for _, r in stream_rank.iterrows()])
        show_insight_box("Insight Music Genre Intelligence", [
            f"Genre lagu dengan longevity tertinggi: {longevity_text}.",
            f"Genre lagu dengan total stream terbesar: {stream_text}.",
            "Genre lagu yang paling lama bertahan tidak selalu menjadi genre lagu dengan total stream terbesar.",
            "Jumlah lagu per genre tidak seimbang, sehingga median digunakan agar analisis lebih tahan terhadap outlier."
        ])
    except Exception:
        pass

    fig_days = px.bar(summary, x='Music_Genre', y='Median_Days', text=summary['Median_Days'].map(lambda x: f"{x:,.0f}"), title='Median Hari di Chart Berdasarkan Genre Musik', labels={'Music_Genre':'Genre Musik','Median_Days':'Median Hari di Chart'})
    fig_days.update_traces(textposition='outside', cliponaxis=False)
    st.plotly_chart(fig_days, use_container_width=True)
    fig_total = px.bar(summary.sort_values('Total_Stream', ascending=False), x='Music_Genre', y='Total_Stream', text=summary.sort_values('Total_Stream', ascending=False)['Total_Stream'].map(lambda x: f"{x:,.0f}"), title='Total Stream Berdasarkan Genre Musik', labels={'Music_Genre':'Genre Musik','Total_Stream':'Total Stream'})
    fig_total.update_traces(textposition='outside', cliponaxis=False)
    st.plotly_chart(fig_total, use_container_width=True)

with tab4:
    st.header("4. Mood dan Ketahanan Lagu")
    st.write("Di tab ini menghubungkan mood lagu dengan genre musik dan ketahanan lagu selama di chart.")
    mg = df.groupby(['Mood_Class','Music_Genre']).size().reset_index(name='Jumlah Lagu')
    fig = px.bar(mg, x='Mood_Class', y='Jumlah Lagu', color='Music_Genre', barmode='stack', title='Komposisi Genre Musik Berdasarkan Mood', labels={'Mood_Class':'Mood','Music_Genre':'Genre Musik'})
    st.plotly_chart(fig, use_container_width=True)
    md = df.groupby(['Mood_Class','Industry_Label'])['Days'].median().reset_index(name='Median_Days')
    figm = px.bar(md, x='Mood_Class', y='Median_Days', color='Industry_Label', barmode='group', text=md['Median_Days'].map(lambda x: f"{x:,.0f}"), title='Median Hari di Chart Berdasarkan Mood dan Label Industri', labels={'Mood_Class':'Mood','Median_Days':'Median Hari di Chart','Industry_Label':'Label Industri'}, color_discrete_map=WARNA_INDUSTRI)
    figm.update_traces(textposition='outside', cliponaxis=False)
    st.plotly_chart(figm, use_container_width=True)

with tab5:
    st.header("5. Faktor Ketahanan Lagu")
    st.write("Di tab ini membaca faktor apa saja yang berkaitan dengan ketahanan lagu atau longevity di Spotify Indonesia Daily Chart.")
    fig = px.scatter(df, x='PkStreams', y='Days', color='Music_Genre', symbol='Industry_Label', hover_data=['Artist','Title','Industry_Label','Mood_Class','Total','T10'], title='Peak Stream Harian vs Hari Bertahan di Chart', labels={'PkStreams':'Peak Stream Harian','Days':'Hari di Chart'})
    st.plotly_chart(fig, use_container_width=True)
    figb = px.box(df, x='Music_Genre', y='Days', color='Industry_Label', points='all', title='Distribusi Ketahanan Lagu Berdasarkan Genre Musik', labels={'Music_Genre':'Genre Musik','Days':'Hari di Chart'}, color_discrete_map=WARNA_INDUSTRI)
    st.plotly_chart(figb, use_container_width=True)
    
with tab6:
    st.header("6. Machine Learning: Prediksi Jangka Ketahanan Lagu")
    st.write("Model memprediksi apakah sebuah lagu cenderung masuk kategori Jangka Pendek, Jangka Menengah, atau Jangka Panjang.")
    q1, q2 = df['Days'].quantile(1/3), df['Days'].quantile(2/3)

    st.subheader("Ringkasan Evaluasi Model")
    try:
        metrics_path = Path("models/metrics.json")
        if metrics_path.exists():
            metrics_data = json.loads(metrics_path.read_text(encoding="utf-8"))
            m1, m2, m3 = st.columns(3)
            m1.metric("Accuracy", f"{metrics_data.get('accuracy', 0):.2%}")
            m2.metric("F1 Macro", f"{metrics_data.get('f1_macro', 0):.2%}")
            m3.metric("Rows Used", f"{metrics_data.get('rows_used', len(df)):,}")
            st.write("Best parameter hasil GridSearchCV:")
            st.json(metrics_data.get("best_params", {}))
        else:
            st.warning("File metrics.json belum ditemukan di folder models.")
    except Exception as e:
        st.warning(f"Ringkasan evaluasi model belum bisa ditampilkan: {e}")

    try:
        cm_path = Path("models/confusion_matrix.csv")
        if cm_path.exists():
            st.subheader("Confusion Matrix")
            cm_df = pd.read_csv(cm_path, index_col=0)
            st.dataframe(cm_df, use_container_width=True)
            st.caption("Confusion matrix menunjukkan perbandingan antara kelas aktual dan kelas hasil prediksi model.")
    except Exception:
        pass

    try:
        report_path = Path("models/classification_report.csv")
        if report_path.exists():
            st.subheader("Classification Report")
            report_df = pd.read_csv(report_path, index_col=0)
            st.dataframe(report_df, use_container_width=True)
            st.caption("Classification report menampilkan precision, recall, dan F1-score untuk setiap kelas target. Precision berfungsi mengukur seberapa banyak prediksi pada suatu kelas yang benar, recall berfungsi mengukur kemampuan model menemukan seluruh anggota pada suatu kelas, f1-score itu rata-rata dari precision dan recall dan berfungsi memberikan keseimbangan antara kemampuan model dalam menemukan data yang benar dan menghindari prediksi yang salah.")
    except Exception:
        pass

    st.subheader("Tabel Batas Tertile")
    batas_tertile = pd.DataFrame({
        "Batas": ["T1", "T2"],
        "Persentil": ["33,33%", "66,67%"],
        "Nilai Days Aktual": [round(q1, 2), round(q2, 2)],
        "Nilai Dibulatkan": [round(q1), round(q2)],
        "Makna": [
            "Batas Jangka Pendek menuju Jangka Menengah",
            "Batas Jangka Menengah menuju Jangka Panjang",
        ],
    })
    st.dataframe(batas_tertile, use_container_width=True, hide_index=True)
    st.caption(
        "Catatan: nilai T1 dan T2 didapatkan dari perhitungan quantile kolom Days, bukan dari nomor urut pada tabel utama. "
        "Tabel utama sengaja tidak diurutkan berdasarkan target agar tidak membocorkan kelas prediksi."
    )

    st.subheader("Catatan Sumber Mood Lagu")
    st.markdown(
        """
        Alur pembentukan mood:

        1. Project ini memakai file dataset referensi dari audio_mood_reference.csv yang berada di kaggle dengan link https://www.kaggle.com/datasets/alifputradewantara/spotify-indonesia-2023/data?select=audio_mood.csv.
        2. File tersebut berisi referensi mood/audio mood untuk lagu, seperti Calm, Energetic, Happy, dan Sad.
        3. Lagu pada dataset kworb spotify dicocokkan dengan referensi tersebut berdasarkan artist dan title.
        4. Mood kemudian diterjemahkan ke label presentasi:
           - Sad → Galau/Sedih
           - Happy → Senang
           - Energetic → Energik
           - Calm → Tenang/Calm
        """
    )

    if not MODEL_PATH.exists():
        st.warning('File model belum ditemukan.')
    else:
        model = joblib.load(MODEL_PATH)
        mode = st.radio('Pilih mode prediksi', ['Mode 1 — Pilih lagu dari dataset', 'Mode 2 — Input manual untuk lagu baru'], horizontal=True)
        if mode.startswith('Mode 1'):
            df['Pilihan_Lagu'] = df['Artist'].astype(str) + ' — ' + df['Title'].astype(str)
            pilihan = st.selectbox('Pilih salah satu lagu dari dataset', df['Pilihan_Lagu'].tolist())
            row = df[df['Pilihan_Lagu']==pilihan].iloc[0]
            detail = pd.DataFrame([
                {'Metrik':'Artis','Nilai':row['Artist']}, {'Metrik':'Judul Lagu','Nilai':row['Title']},
                {'Metrik':'Label Industri','Nilai':row['Industry_Label']}, {'Metrik':'Genre Musik','Nilai':row['Music_Genre']},
                {'Metrik':'Subgenre','Nilai':row['Music_Subgenre']}, {'Metrik':'Mood Lagu','Nilai':row['Mood_Class']},
                {'Metrik':'T10: jumlah hari masuk Top 10','Nilai':f"{int(row['T10']):,}"}, {'Metrik':'Ranking terbaik','Nilai':f"{int(row['Peak_Rank']):,}"},
                {'Metrik':'Jumlah mencapai peak','Nilai':f"{int(row['Peak_Count']):,}"}, {'Metrik':'Peak stream harian','Nilai':f"{int(row['PkStreams']):,}"},
                {'Metrik':'Total stream selama charting','Nilai':f"{int(row['Total']):,}"},
            ])
            st.dataframe(detail, use_container_width=True, hide_index=True)
            x = buat_input_model(row.to_dict())
            pred = model.predict(x)[0]
            st.success(f"Hasil Prediksi Ketahanan Lagu: {pred}")
            tampilkan_proba(model, x)
        else:
            left,right = st.columns(2)
            with left:
                industry = st.selectbox('Label industri', INDUSTRY_ORDER)
                music_genre = st.selectbox('Genre musik', sorted(df['Music_Genre'].dropna().unique().tolist()))
                mood = st.selectbox('Mood lagu', MOOD_ORDER)
                t10 = input_angka('T10: jumlah hari masuk Top 10', 20)
            with right:
                peak_rank = input_angka('Ranking terbaik', 10)
                peak_count = input_angka('Jumlah mencapai peak', 1)
                pkstreams = input_angka('Peak stream harian', 250000)
                total = input_angka('Total stream selama charting', 50000000)
            if st.button('Prediksi Lagu Baru'):
                row = {'Industry_Label':industry,'Music_Genre':music_genre,'Mood_Class':mood,'T10':t10,'Peak_Rank':peak_rank,'Peak_Count':peak_count,'PkStreams':pkstreams,'Total':total}
                x = buat_input_model(row)
                pred = model.predict(x)[0]
                st.success(f"Hasil Prediksi Ketahanan Lagu: {pred}")
                tampilkan_proba(model, x)

def show_insight_box(title, bullets):
    st.info("**" + title + "**\n\n" + "\n".join([f"- {b}" for b in bullets]))


