import io
import zipfile
import shutil
import pandas as pd
import streamlit as st
import sys
from pathlib import Path
from PIL import Image

# Add src to Python path so compression_study can be imported
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from compression_study.algorithms import ALGORITHMS
from compression_study.service import CompressionService
from compression_study.utils import format_bytes


st.set_page_config(
    page_title="Studi Komparasi Kompresi",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better aesthetics
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .main .block-container { 
        padding-top: 2rem; 
        max-width: 95%;
    }
    
    /* Sleek Metric Cards */
    .metric-card {
        background-color: var(--secondary-background-color);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        border: 1px solid rgba(150, 150, 150, 0.2);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 120px;
        height: auto;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
        border-color: #3b82f6;
    }
    .metric-value { 
        font-size: 24px; 
        font-weight: 800; 
        line-height: 1.2;
        word-break: break-word;
        color: var(--text-color);
        background: -webkit-linear-gradient(45deg, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-label { 
        font-size: 13px; 
        font-weight: 600;
        opacity: 0.8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Gallery Image Containers */
    .img-container {
        border-radius: 12px 12px 0 0;
        overflow: hidden;
        background-color: rgba(0,0,0,0.05);
        display: flex;
        justify-content: center;
        align-items: center;
        height: 250px;
        position: relative;
    }
    .img-container img {
        object-fit: contain;
        width: 100%;
        height: 100%;
        transition: transform 0.3s ease;
    }
    .img-container:hover img {
        transform: scale(1.03);
    }
    
    /* Gallery Metadata Cards */
    .meta-card {
        padding: 16px;
        background-color: var(--secondary-background-color);
        border-radius: 0 0 12px 12px;
        border: 1px solid rgba(150, 150, 150, 0.2);
        border-top: none;
        font-size: 14px;
        line-height: 1.6;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        transition: background-color 0.3s ease;
    }
    .meta-card:hover {
        background-color: rgba(59, 130, 246, 0.05);
    }
    
    /* Typography Overrides */
    h1, h2, h3 {
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    </style>
""", unsafe_allow_html=True)


ROOT_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT_DIR / "outputs"
UPLOAD_DIR = OUTPUT_DIR / "uploads"

# Initialize service
@st.cache_resource
def get_service():
    return CompressionService(output_dir=OUTPUT_DIR)


def save_uploaded_files(uploaded_files) -> list[Path]:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    
    # Bersihkan file lama jika ada (abaikan jika terkunci oleh Windows)
    for p in UPLOAD_DIR.iterdir():
        if p.is_file():
            try:
                p.unlink()
            except OSError:
                pass
    
    saved_paths = []
    for uf in uploaded_files:
        path = UPLOAD_DIR / uf.name
        path.write_bytes(uf.getvalue())
        saved_paths.append(path)
    return saved_paths


def main():
    st.title("Studi Komparasi Algoritma Kompresi Lossless pada Citra Digital")
    st.markdown("Membandingkan performa metode kompresi **DEFLATE**, **BZip2**, dan **LZMA** terhadap gambar berformat TIFF.")
    
    with st.sidebar:
        st.header("Dataset Input")
        st.info("Pilih minimal 10 gambar TIFF (.tiff / .tif) untuk memulai studi komparasi.")
        
        input_method = st.radio("Metode Input", ["Upload File", "Path Folder Lokal"])
        
        file_paths_to_process = []
        
        if input_method == "Upload File":
            uploaded_files = st.file_uploader(
                "Upload file TIFF (.tiff, .tif)", 
                type=["tiff", "tif"], 
                accept_multiple_files=True
            )
            if uploaded_files:
                file_paths_to_process = save_uploaded_files(uploaded_files)
        else:
            folder_path = st.text_input("Masukkan Path Folder Lokal", placeholder="Contoh: D:/Gambar/Dataset")
            if folder_path:
                path_obj = Path(folder_path)
                if path_obj.exists() and path_obj.is_dir():
                    valid_exts = [".tiff", ".tif"]
                    scanned_files = sorted([p for p in path_obj.iterdir() if p.is_file() and p.suffix.lower() in valid_exts])
                    st.write(f"Ditemukan {len(scanned_files)} file gambar yang didukung.")
                    file_paths_to_process = scanned_files
                else:
                    st.error("Folder tidak ditemukan atau path tidak valid.")
        
        if file_paths_to_process:
            if len(file_paths_to_process) < 10:
                st.warning(f"Terpilih {len(file_paths_to_process)} file. Masih kurang {10 - len(file_paths_to_process)} file lagi.")
            else:
                st.success(f"{len(file_paths_to_process)} file siap diproses!")
                if st.button("Mulai Kompresi", type="primary", use_container_width=True):
                    st.session_state["start_processing"] = True
                    st.session_state["file_paths_to_process"] = file_paths_to_process

        st.divider()
        st.markdown("**Opsi Lanjutan**")
        if st.button("Reset / Hapus Semua Data", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    if "start_processing" in st.session_state and st.session_state["start_processing"]:
        file_paths = st.session_state.get("file_paths_to_process", [])
        if len(file_paths) < 10:
            st.error("Gagal memulai. Pastikan dataset minimal 10 file.")
            return

        with st.spinner("Menjalankan kompresi ke semua metode..."):
            service = get_service()
            try:
                results = service.compress_dataset(file_paths)
                st.session_state["results"] = results
            except Exception as e:
                st.error(f"Terjadi kesalahan: {e}")
                return
            st.session_state["start_processing"] = False
            
    if "results" in st.session_state:
        results = st.session_state["results"]
        render_theory()
        st.divider()
        render_dashboard(results)
        st.divider()
        render_table(results)
        st.divider()
        render_gallery(results)
        st.divider()
        render_download(results)

def render_theory():
    st.header("Teori Metode Kompresi")
    with st.expander("Klik untuk membaca penjelasan algoritma kompresi lossless", expanded=False):
        st.markdown("""
        Pada studi komparasi ini, kita membandingkan tiga jenis algoritma kompresi **Lossless**, yang artinya 
        tidak ada satupun informasi piksel gambar yang dibuang atau dikurangi kualitasnya selama proses kompresi.
        
        *   **DEFLATE (zlib)**: Menggabungkan algoritma *LZ77* (mencari pola string berulang) dan *Huffman Coding* (memberikan kode bit lebih pendek untuk karakter yang sering muncul). Diciptakan tahun 1993, ini adalah metode kompresi paling umum dan cepat yang digunakan luas di internet (ZIP, PNG).
        *   **BZip2**: Menggunakan *Burrows-Wheeler Transform (BWT)* untuk mengurutkan karakter serupa agar berdekatan, lalu diproses dengan Move-to-Front (MTF) transform dan diakhiri dengan *Huffman Coding*. Biasanya menghasilkan kompresi lebih baik dari DEFLATE namun berjalan jauh lebih lambat.
        *   **LZMA (xz)**: Menggunakan variasi algoritma *Lempel-Ziv* dengan model probabilitas *Markov chain* berukuran besar. Sangat terkenal dengan rasio kompresinya yang sangat tinggi dibandingkan algoritma lain, namun membutuhkan memori dan waktu pemrosesan (komputasi) paling besar.
        """)


def render_dashboard(results):
    st.header("Ringkasan Hasil Komparasi")
    
    # Calculate metrics
    summaries = []
    for algo in ALGORITHMS:
        algo_res = [r for r in results if r.algorithm_name == algo.name]
        if not algo_res:
            continue
        avg_reduction = sum(r.reduction_percent for r in algo_res) / len(algo_res)
        avg_time = sum(r.elapsed_ms for r in algo_res) / len(algo_res)
        avg_ratio = sum((r.original_size / r.compressed_size if r.compressed_size else 0) for r in algo_res) / len(algo_res)
        summaries.append({
            "Algoritma": algo.name,
            "Rata-rata Pengurangan (%)": avg_reduction,
            "Rata-rata Waktu (ms)": avg_time,
            "Rata-rata Rasio Kompresi": avg_ratio
        })
        
    df_summary = pd.DataFrame(summaries)
    best_algo = df_summary.loc[df_summary["Rata-rata Pengurangan (%)"].idxmax()]
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Total Gambar</div>
                <div class="metric-value">{len(results) // len(ALGORITHMS)}</div>
            </div>
        ''', unsafe_allow_html=True)
    with col2:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Total Metode</div>
                <div class="metric-value">{len(ALGORITHMS)}</div>
            </div>
        ''', unsafe_allow_html=True)
    with col3:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Metode Terbaik</div>
                <div class="metric-value best-metric">{best_algo["Algoritma"]}</div>
            </div>
        ''', unsafe_allow_html=True)
    with col4:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Reduksi Terbaik</div>
                <div class="metric-value best-metric">{best_algo["Rata-rata Pengurangan (%)"]:.2f}%</div>
            </div>
        ''', unsafe_allow_html=True)
    with col5:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Rasio Terbaik</div>
                <div class="metric-value best-metric">{best_algo["Rata-rata Rasio Kompresi"]:.2f}x</div>
            </div>
        ''', unsafe_allow_html=True)
        
    st.subheader("Analisis Trade-Off: Waktu vs Reduksi")
    st.markdown("Idealnya algoritma terbaik berada di **kiri atas** (Reduksi besar, Waktu sedikit). Grafik di bawah memetakan keseimbangan ini:")
    st.scatter_chart(
        df_summary,
        x="Rata-rata Waktu (ms)",
        y="Rata-rata Pengurangan (%)",
        color="Algoritma",
        size=150,
        height=350
    )
        
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.subheader("Rata-rata Pengurangan Ukuran")
        st.bar_chart(df_summary.set_index("Algoritma")["Rata-rata Pengurangan (%)"], color="#3b82f6")
    with col_chart2:
        st.subheader("Rata-rata Waktu Eksekusi")
        st.bar_chart(df_summary.set_index("Algoritma")["Rata-rata Waktu (ms)"], color="#f59e0b")

def render_table(results):
    st.header("Tabel Data Komparasi Detail")
    st.markdown("Berikut adalah data komprehensif metrik kompresi untuk seluruh file:")
    
    data = []
    for r in results:
        data.append({
            "File": r.image_path.name,
            "Metode": r.algorithm_name,
            "Ukuran Asli": format_bytes(r.original_size),
            "Ukuran Hasil": format_bytes(r.compressed_size),
            "Rasio": round(r.original_size / r.compressed_size if r.compressed_size else 0, 2),
            "Reduksi (%)": round(r.reduction_percent, 2),
            "Waktu (ms)": round(r.elapsed_ms, 2)
        })
        
    df = pd.DataFrame(data)
    
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Rasio": st.column_config.NumberColumn(
                "Rasio Kompresi",
                help="Ukuran Asli dibagi Ukuran Hasil (contoh 1.25x lebih kecil)",
                format="%.2f x",
            ),
            "Reduksi (%)": st.column_config.NumberColumn(
                "Reduksi (%)",
                help="Persentase pengurangan ukuran file",
                format="%.2f %%",
            ),
            "Waktu (ms)": st.column_config.NumberColumn(
                "Waktu (ms)",
                format="%.2f ms",
            )
        }
    )

def render_gallery(results):
    st.header("Galeri Perbandingan Visual")
    st.markdown("Visual dari setiap gambar tetap **100% sama (Lossless)**, namun metrik ukuran filenya berbeda.")
    
    # Group results by original image
    grouped = {}
    for r in results:
        if r.image_path not in grouped:
            grouped[r.image_path] = []
        grouped[r.image_path].append(r)
        
    for image_path, alg_results in grouped.items():
        with st.expander(f"Hasil untuk: {image_path.name}", expanded=True):
            cols = st.columns(4)
            
            # Original Image
            with cols[0]:
                st.markdown("**Original**")
                st.markdown(f'<div class="img-container">', unsafe_allow_html=True)
                try:
                    with Image.open(image_path) as original_img:
                        st.image(original_img, use_container_width=True)
                except Exception:
                    st.markdown('<div style="height:100%; display:flex; flex-direction:column; align-items:center; justify-content:center; color:#64748b;"><span>📷</span><span>Preview RAW</span></div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
                st.markdown(f'''
                    <div class="meta-card">
                        <b>Size:</b> {format_bytes(alg_results[0].original_size)}<br>
                        <b>Status:</b> Belum dikompresi
                    </div>
                ''', unsafe_allow_html=True)
                
            # Compressed Images
            for i, r in enumerate(alg_results):
                with cols[i+1]:
                    st.markdown(f"**{r.algorithm_name}**")
                    # Display preview image (lossless so it's identical)
                    st.markdown(f'<div class="img-container">', unsafe_allow_html=True)
                    try:
                        with Image.open(r.preview_path) as preview_img:
                            st.image(preview_img, use_container_width=True)
                    except Exception:
                        st.markdown('<div style="height:100%; display:flex; flex-direction:column; align-items:center; justify-content:center; color:#64748b;"><span>📷</span><span>Preview RAW</span></div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    color = "#059669" if r.reduction_percent > 0 else "#ef4444"
                    ratio = r.original_size / r.compressed_size if r.compressed_size else 0
                    st.markdown(f'''
                        <div class="meta-card">
                            <b>Size:</b> {format_bytes(r.compressed_size)}<br>
                            <b>Rasio:</b> {ratio:.2f}x<br>
                            <b>Reduksi:</b> <span style="color: {color}; font-weight: bold;">{r.reduction_percent:.2f}%</span><br>
                            <b>Waktu:</b> {r.elapsed_ms:.1f} ms
                        </div>
                    ''', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

def render_download(results):
    st.header("Download Hasil File Kompresi")
    st.markdown("Anda bisa mengunduh file hasil kompresi (dalam bentuk arsip ZIP) untuk diperiksa secara manual atau dilampirkan pada laporan tugas.")
    
    # We will compress all output files into a single zip in memory
    if not results:
        return
        
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for r in results:
            if r.compressed_path.exists():
                zip_file.write(r.compressed_path, r.compressed_path.name)
    
    zip_buffer.seek(0)
    
    st.download_button(
        label="Download File Hasil Kompresi (.zip)",
        data=zip_buffer,
        file_name="hasil_kompresi.zip",
        mime="application/zip",
        type="primary"
    )

if __name__ == "__main__":
    main()
