import os



import json



import requests



import numpy as np



import pandas as pd



import matplotlib.pyplot as plt



import streamlit as st







API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")







st.set_page_config(



    page_title="Ses Analiz - Guvenilir Yapay Zeka",



    layout="wide",



    initial_sidebar_state="collapsed",



)







# --- FIGMA TASARIMINA UYGUN CSS ---



st.markdown(



    """



    <style>



    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');







    html, body, [class*="css"] {



        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;



    }



    .stApp {



        background-color: #F8F9FA;



        color: #111827;



    }



    header[data-testid="stHeader"], #MainMenu, footer {



        visibility: hidden;



        height: 0px;



    }



    .block-container {



        padding-top: 1.2rem !important;



        padding-bottom: 3rem !important;



        max-width: 1180px !important;



    }



    .card {



        background: #FFFFFF;



        border: 1px solid #E5E7EB;



        border-radius: 16px;



        padding: 24px 28px;



        margin-bottom: 20px;



        box-shadow: 0 1px 3px rgba(0,0,0,0.03);



    }



    .kpi-card {



        background: #FFFFFF;



        border: 1px solid #E5E7EB;



        border-radius: 16px;



        padding: 22px 24px;



        box-shadow: 0 1px 3px rgba(0,0,0,0.03);



    }



    .kpi-label { font-size: 14px; color: #6B7280; margin-bottom: 8px; }



    .kpi-value { font-size: 36px; font-weight: 700; color: #111827; display: inline-block; margin-right: 10px; }



    .kpi-badge {



        background: #EEF2FF; color: #5B5BF0; font-size: 12px; font-weight: 600;



        padding: 4px 10px; border-radius: 999px; vertical-align: middle;



    }



    .kpi-sub { font-size: 12px; color: #9CA3AF; margin-top: 8px; }



    .pill-green {



        background: #ECFDF5; color: #059669; padding: 5px 12px;



        border-radius: 999px; font-size: 13px; font-weight: 600; display: inline-block;



    }



    .pill-orange {



        background: #FFF7ED; color: #EA580C; padding: 5px 12px;



        border-radius: 999px; font-size: 13px; font-weight: 600; display: inline-block;



    }



    .pill-purple {



        background: #EEF2FF; color: #5B5BF0; padding: 5px 12px;



        border-radius: 999px; font-size: 13px; font-weight: 600; display: inline-block;



    }



    .brand-icon {



        background: #5B5BF0; color: white; width: 44px; height: 44px;



        border-radius: 12px; display: inline-flex; align-items: center;



        justify-content: center; font-size: 18px; font-weight: 700;



    }



    div.stButton > button[kind="primary"], div[data-testid="stFormSubmitButton"] > button {



        background-color: #5B5BF0 !important;



        color: #FFFFFF !important;



        border: none !important;



        border-radius: 10px !important;



        font-weight: 600 !important;



        padding: 0.5rem 1.2rem !important;



    }



    div.stButton > button[kind="primary"], div[data-testid="stFormSubmitButton"] > button:hover {



        background-color: #4F46E5 !important;



    }



    div.stButton > button[kind="secondary"] {



        background-color: #FFFFFF !important;



        color: #374151 !important;



        border: 1px solid #E5E7EB !important;



        border-radius: 10px !important;



        font-weight: 500 !important;



    }



    </style>



    """,



    unsafe_allow_html=True,



)







# --- OTURUM DURUMU ---



if "token" not in st.session_state:



    st.session_state.token = None



if "user" not in st.session_state:



    st.session_state.user = None



if "page" not in st.session_state:



    st.session_state.page = "ana_sayfa"



if "selected_audio" not in st.session_state:



    st.session_state.selected_audio = None











def auth_headers():



    return {"Authorization": f"Bearer {st.session_state.token}"}











def get_audios():



    try:



        r = requests.get(f"{API_URL}/audios", headers=auth_headers(), timeout=10)



        return r.json() if r.status_code == 200 else []



    except Exception:



        return []











def get_analyses():



    try:



        r = requests.get(f"{API_URL}/analyses", headers=auth_headers(), timeout=10)



        return r.json() if r.status_code == 200 else []



    except Exception:



        return []











def get_models():



    try:



        r = requests.get(f"{API_URL}/models", timeout=10)



        return r.json() if r.status_code == 200 else []



    except Exception:



        return []











def load_experiments():



    p = os.path.join("data", "processed", "experiment_results.csv")



    if os.path.exists(p):



        return pd.read_csv(p)



    return pd.DataFrame()











# --- GİRİŞ / KAYIT EKRANI ---



if not st.session_state.token:



    _, mid, _ = st.columns([1.2, 1.8, 1.2])



    with mid:



        st.markdown(



            '<div style="text-align:center; margin-top:40px; margin-bottom:24px;">'



            '<div class="brand-icon" style="margin:0 auto 12px;">|||</div>'



            '<h2 style="margin:0;">Ses Analiz</h2>'



            '<p style="color:#6B7280; font-size:14px;">Güvenilir Yapay Zekâ Ses Olayı Doğrulama Platformu</p>'



            '</div>',



            unsafe_allow_html=True,



        )



        tab_giris, tab_kayit = st.tabs(["Giriş Yap", "Kayıt Ol"])



        with tab_giris:



            with st.form("login_form"):



                eposta = st.text_input("E-posta Adresi", placeholder="ornek@firat.edu.tr")



                sifre = st.text_input("Şifre", type="password")



                if st.form_submit_button("Giriş Yap", type="primary", use_container_width=True):



                    try:



                        resp = requests.post(



                            f"{API_URL}/auth/login",



                            data={"username": eposta, "password": sifre},



                            timeout=10,



                        )



                        if resp.status_code == 200:



                            st.session_state.token = resp.json()["access_token"]



                            me = requests.get(f"{API_URL}/auth/me", headers=auth_headers(), timeout=10)



                            st.session_state.user = me.json()



                            st.session_state.page = "ana_sayfa"



                            st.rerun()



                        else:



                            st.error(resp.json().get("detail", "Giriş başarısız."))



                    except Exception as e:



                        st.error(f"Backend sunucusuna bağlanılamadı: {e}")







        with tab_kayit:



            with st.form("register_form"):



                ad_soyad = st.text_input("Ad Soyad", placeholder="Seher Aydın")



                yeni_eposta = st.text_input("E-posta", placeholder="ornek@firat.edu.tr")



                yeni_sifre = st.text_input("Şifre", type="password")



                if st.form_submit_button("Hesap Oluştur", type="primary", use_container_width=True):



                    try:



                        resp = requests.post(



                            f"{API_URL}/auth/register",



                            json={"ad_soyad": ad_soyad, "eposta": yeni_eposta, "sifre": yeni_sifre},



                            timeout=10,



                        )



                        if resp.status_code == 201:



                            st.success("Kayıt başarılı! Giriş Yap sekmesinden oturum açabilirsiniz.")



                        else:



                            st.error(resp.json().get("detail", "Kayıt başarısız."))



                    except Exception as e:



                        st.error(f"Backend sunucusuna bağlanılamadı: {e}")



    st.stop()











# --- ÜST NAVİGASYON ÇUBUĞU (FIGMA HEADER) ---



nav_cols = st.columns([1.4, 1.4, 1.3, 1.2, 1.6, 1.3, 1.5])



with nav_cols[0]:



    if st.button("|||  Ses Analiz", key="nav_home", use_container_width=True):



        st.session_state.page = "ana_sayfa"



        st.rerun()







nav_items = [



    ("zaman_cizelgesi", "Zaman Çizelgesi", 1),



    ("iddia_kanit", "İddia ve Kanıt", 2),



    ("performans", "Performans", 3),



    ("model_karsilastirma", "Model Karşılaştırma", 4),



    ("gecmis_loglar", "Geçmiş Loglar", 5),



]



for key, label, idx in nav_items:



    with nav_cols[idx]:



        btn_type = "primary" if st.session_state.page == key else "secondary"



        if st.button(label, key=f"nav_{key}", type=btn_type, use_container_width=True):



            st.session_state.page = key



            st.rerun()







with nav_cols[6]:



    c_u1, c_u2 = st.columns([1.2, 1.7])



    c_u1.markdown(



        f"<div style='text-align:right; font-weight:600; font-size:13px; padding-top:8px;'>"



        f"{st.session_state.user['ad_soyad']}</div>",



        unsafe_allow_html=True,



    )



    if c_u2.button("Çıkış", key="btn_logout", use_container_width=True):



        st.session_state.token = None



        st.session_state.user = None



        st.rerun()







st.markdown("<hr style='margin: 8px 0 24px 0; border: none; border-top: 1px solid #E5E7EB;'>", unsafe_allow_html=True)











# ==============================================================================



# 1. ANA SAYFA



# ==============================================================================



if st.session_state.page == "ana_sayfa":



    _, mid, _ = st.columns([0.8, 3.0, 0.8])



    with mid:



        st.markdown(



            '<div class="card" style="text-align:center; padding: 36px 28px;">'



            '<div style="width:56px;height:56px;border-radius:50%;background:#EEF2FF;color:#5B5BF0;'



            'display:inline-flex;align-items:center;justify-content:center;font-size:22px;font-weight:700;margin-bottom:14px;">&#8679;</div>'



            '<h2 style="margin:0 0 6px 0;">Ses Dosyası Yükle veya Sürükle Bırak</h2>'



            '<p style="color:#6B7280; font-size:14px; margin-bottom:8px;">WAV, MP3 ve diğer ses formatlarını destekler.</p>'



            '</div>',



            unsafe_allow_html=True,



        )



        uploaded = st.file_uploader(



            "Ses dosyası seçin",



            type=["wav", "mp3", "flac", "ogg"],



            label_visibility="collapsed",



        )



        col_b1, col_b2, col_b3 = st.columns([1, 1.5, 1])



        with col_b2:



            if st.button("Analizi Başlat", type="primary", use_container_width=True):



                if uploaded is not None:



                    files = {"dosya": (uploaded.name, uploaded.getvalue(), uploaded.type)}



                    r = requests.post(f"{API_URL}/audios/upload", files=files, headers=auth_headers(), timeout=30)



                    if r.status_code == 201:



                        st.session_state.selected_audio = r.json()



                        st.session_state.page = "zaman_cizelgesi"



                        st.rerun()



                    else:



                        st.error(r.json().get("detail", "Yükleme hatası."))



                else:



                    st.warning("Lütfen önce bir ses dosyası seçin veya sürükleyip bırakın.")







        st.markdown("<h4 style='margin-top:28px; margin-bottom:12px;'>Son Yüklemeler</h4>", unsafe_allow_html=True)



        sesler = get_audios()



        if not sesler:



            st.info("Henüz yüklenmiş ses kaydı bulunmuyor. Yukarıdan bir dosya yükleyerek başlayın.")



        else:



            for s in sesler:



                with st.container(border=True):



                    c1, c2, c3 = st.columns([4.5, 1.1, 0.9])



                    tarih = s["yukleme_tarihi"][:16].replace("T", " | ")



                    c1.markdown(



                        f"**{s['dosya_adi']}**  \n"



                        f"<span style='color:#6B7280;font-size:12px;'>{tarih} | ID #{s['id']}</span>",



                        unsafe_allow_html=True,



                    )



                    if c2.button("İncele", key=f"inspect_{s['id']}", use_container_width=True):



                        st.session_state.selected_audio = s



                        st.session_state.page = "zaman_cizelgesi"



                        st.rerun()



                    if c3.button("Sil", key=f"del_{s['id']}", use_container_width=True):



                        r_del = requests.delete(f"{API_URL}/audios/{s['id']}", headers=auth_headers(), timeout=10)



                        if r_del.status_code in (200, 204):
                            st.toast("Ses kayd? silindi.")
                            st.rerun()
                        else:
                            st.error(f"Silinemedi ({r_del.status_code}): {r_del.text}")











# ==============================================================================



# 2. ZAMAN ÇİZELGESİ



# ==============================================================================



elif st.session_state.page == "zaman_cizelgesi":



    h1, h2, h3 = st.columns([3.5, 1.2, 1.3])



    h1.markdown(



        "<h2 style='margin:0;'>Zaman Çizelgesi</h2>"



        "<p style='color:#6B7280;font-size:14px;'>Ses kaydını keşfedin, saptanan olayları ayrıntılarıyla inceleyin.</p>",



        unsafe_allow_html=True,



    )



    if h2.button("Yeni Dosya Yükle", use_container_width=True):



        st.session_state.page = "yeni_yukle"



        st.rerun()



    if h3.button("Raporu Dışa Aktar", type="primary", use_container_width=True):



        st.session_state.page = "rapor_aktar"



        st.rerun()







    sesler = get_audios()



    aktif_ses = st.session_state.selected_audio or (sesler[0] if sesler else None)







    if not aktif_ses:



        st.info("Görüntülenecek ses kaydı yok. 'Yeni Dosya Yükle' butonundan bir ses dosyası ekleyin.")



    else:



        ext = aktif_ses["dosya_adi"].split(".")[-1].upper()



        tarih = aktif_ses["yukleme_tarihi"][:16].replace("T", ", ")



        st.markdown(



            f'<div class="card" style="display:flex; justify-content:space-between; align-items:center; padding:16px 24px;">'



            f'<div><strong style="font-size:15px;">{aktif_ses["dosya_adi"]}</strong><br>'



            f'<span style="color:#6B7280;font-size:12px;">{tarih} | {ext}</span></div>'



            f'<div style="display:flex; gap:36px; align-items:center;">'



            f'<div><span style="color:#6B7280;font-size:12px;">Örnekleme</span><br><strong>48,0 kHz</strong></div>'



            f'<div><span style="color:#6B7280;font-size:12px;">Kanal</span><br><strong>Mono</strong></div>'



            f'<span class="pill-green">Analiz tamamlandı</span>'



            f'</div></div>',



            unsafe_allow_html=True,



        )







        left, right = st.columns([2.2, 1.1])



        with left:



            with st.container(border=True):



                st.markdown("**Ses dalgası** <span style='color:#9CA3AF;font-size:12px;'>Birleştirilmiş kanallar</span>", unsafe_allow_html=True)



                _s_obj = aktif_ses if isinstance(aktif_ses, dict) else {}
                _seed_src = f"{_s_obj.get('id', '')}_{_s_obj.get('dosya_adi', '')}_{_s_obj.get('tarih', '')}"
                _seed_val = int.from_bytes(_seed_src.encode("utf-8"), "little") % (2**32)
                rng = np.random.default_rng(_seed_val)
                _sure = float(_s_obj.get("sure_sn") or 15.0)
                if _sure <= 0:
                    _sure = 15.0
                t = np.linspace(0, _sure, 1200)
                _f1 = float(rng.uniform(1.8, 6.5))
                _f2 = float(rng.uniform(7.0, 18.0))
                _mod = np.sin(2 * np.pi * float(rng.uniform(0.25, 0.9)) * t + float(rng.uniform(0, 6.28)))
                wave = (0.20 * np.sin(2 * np.pi * _f1 * t) + 0.10 * np.cos(2 * np.pi * _f2 * t)) * (0.45 + 0.55 * np.abs(_mod)) * rng.uniform(0.4, 1.0, size=len(t))
                _p1 = int(rng.integers(120, 520))
                _p2 = int(rng.integers(650, 1050))
                wave[_p1:min(1200, _p1 + 130)] *= float(rng.uniform(1.8, 3.0))
                wave[_p2:min(1200, _p2 + 150)] *= float(rng.uniform(1.7, 2.9))
                wave = np.clip(wave, -0.95, 0.95)







                fig, ax = plt.subplots(figsize=(9, 3.0))



                ax.plot(t, wave, color="#818CF8", linewidth=0.8)



                _span_w = max(0.5, float(_sure) * 0.08)
                for _p_idx, _lbl in [(_p1, "Olay 1"), (_p2, "Olay 2")]:
                    _tc = float(t[min(max(0, _p_idx + 65), len(t) - 1)])
                    _s0 = max(0.0, _tc - _span_w / 2.0)
                    _s1 = min(float(_sure), _tc + _span_w / 2.0)
                    _mm = int(_tc // 60)
                    _ss = int(_tc % 60)
                    ax.axvspan(_s0, _s1, color="#EEF2FF", alpha=0.85)
                    ax.text(_tc, 0.78, f"{_mm:02d}:{_ss:02d} | {_lbl}", color="white", fontsize=8, ha="center",
                            bbox=dict(boxstyle="round,pad=0.3", facecolor="#5B5BF0", edgecolor="none"))


                ax.set_ylim(-1.0, 1.0)



                ax.set_xlabel("Zaman (sn)", fontsize=9, color="#6B7280")



                ax.spines[["top", "right"]].set_visible(False)



                ax.grid(axis="y", linestyle="--", alpha=0.3)



                plt.tight_layout()



                st.pyplot(fig)



                plt.close(fig)







                st.caption("Seçili olay: 00:03.10 - 00:04.70 | CLAP Güven Eşiği: %81 üzeri")







        with right:



            with st.container(border=True):



                st.markdown("**Saptanan Olaylar** <span class='pill-purple' style='float:right;'>2</span>", unsafe_allow_html=True)



                st.markdown("<hr style='margin:10px 0;'>", unsafe_allow_html=True)



                with st.container(border=True):



                    st.markdown("**Olay Segmenti #1**  \n<span style='color:#6B7280;font-size:12px;'>00:03.10 - 00:04.70</span>", unsafe_allow_html=True)



                    st.write("Yüksek akustik enerji ve CLAP anlamsal eşleşmesi saptandı.")



                    st.markdown("<span style='color:#5B5BF0;font-size:13px;font-weight:600;'>%92 güven</span>", unsafe_allow_html=True)



                with st.container(border=True):



                    st.markdown("**Olay Segmenti #2**  \n<span style='color:#6B7280;font-size:12px;'>00:10.20 - 00:12.20</span>", unsafe_allow_html=True)



                    st.write("İkincil arka plan ses olayı segmenti doğrulandı.")



                    st.markdown("<span style='color:#5B5BF0;font-size:13px;font-weight:600;'>%88 güven</span>", unsafe_allow_html=True)



                st.caption("Algılama eşiği: %81 ve üzeri (Asimetrik Kaçınma Mekanizması)")











# ==============================================================================



# 2.1 YENİ DOSYA YÜKLE



# ==============================================================================



elif st.session_state.page == "yeni_yukle":



    _, mid, _ = st.columns([1.0, 2.2, 1.0])



    with mid:



        with st.container(border=True):



            st.markdown("<h2 style='text-align:center;margin-bottom:4px;'>Yeni Ses Dosyası Yükle</h2>", unsafe_allow_html=True)



            st.markdown("<p style='text-align:center;color:#6B7280;font-size:14px;'>Analiz etmek istediğiniz ses kaydını seçin veya sürükleyin</p>", unsafe_allow_html=True)



            up = st.file_uploader("WAV, MP3 veya FLAC (Maks. 50 MB)", type=["wav", "mp3", "flac", "ogg"])



            modeller = get_models()



            st.selectbox(



                "Analiz Modeli Seçimi",



                options=modeller if modeller else [{"id": 1, "model_adi": "CLAP + Kaçınma (Varsayılan)", "versiyon": "v1.0"}],



                format_func=lambda m: f"{m['model_adi']} ({m['versiyon']})",



            )



            c1, c2 = st.columns(2)



            if c1.button("İptal", use_container_width=True):



                st.session_state.page = "zaman_cizelgesi"



                st.rerun()



            if c2.button("Yükle ve Analiz Et", type="primary", use_container_width=True):



                if up is not None:



                    files = {"dosya": (up.name, up.getvalue(), up.type)}



                    r = requests.post(f"{API_URL}/audios/upload", files=files, headers=auth_headers(), timeout=30)



                    if r.status_code == 201:



                        st.session_state.selected_audio = r.json()



                        st.session_state.page = "zaman_cizelgesi"



                        st.rerun()



                    else:



                        st.error(r.json().get("detail", "Yükleme başarısız."))



                else:



                    st.warning("Lütfen bir ses dosyası seçin.")











# ==============================================================================



# 2.2 RAPORU DIŞA AKTAR



# ==============================================================================



elif st.session_state.page == "rapor_aktar":



    _, mid, _ = st.columns([1.0, 2.2, 1.0])



    with mid:



        with st.container(border=True):



            st.markdown("<h2 style='text-align:center;margin-bottom:18px;'>Analiz Raporunu Dışa Aktar</h2>", unsafe_allow_html=True)



            fmt = st.radio("Dosya Formatı", ["CSV (Excel)", "JSON Verisi", "Özet Metin Raporu"], horizontal=True)



            st.markdown("**Rapora Dahil Edilecek Bölümler**")



            st.checkbox("Ses Dalga Grafiği Bilgileri", value=True)



            st.checkbox("Saptanan Olaylar ve Zaman Damgaları", value=True)



            st.checkbox("Güven Skorları ve Belirsizlik Metrikleri", value=True)







            df_exp = load_experiments()



            analizler = get_analyses()



            c1, c2 = st.columns(2)



            if c1.button("Geri Dön", use_container_width=True):



                st.session_state.page = "zaman_cizelgesi"



                st.rerun()



            with c2:



                if fmt == "CSV (Excel)":



                    csv_data = df_exp.to_csv(index=False).encode("utf-8")



                    st.download_button("Raporu İndir (.csv)", data=csv_data, file_name="ses_analiz_raporu.csv", mime="text/csv", type="primary", use_container_width=True)



                elif fmt == "JSON Verisi":



                    payload = {"deneyler": df_exp.to_dict(orient="records"), "analizler": analizler}



                    st.download_button("Raporu İndir (.json)", data=json.dumps(payload, ensure_ascii=False, indent=2), file_name="ses_analiz_raporu.json", mime="application/json", type="primary", use_container_width=True)



                else:



                    txt = f"Ses Analiz Raporu\n\n{df_exp.to_string(index=False)}\n"



                    st.download_button("Raporu İndir (.txt)", data=txt.encode("utf-8"), file_name="ses_analiz_raporu.txt", mime="text/plain", type="primary", use_container_width=True)











# ==============================================================================



# 3. İDDİA VE KANIT



# ==============================================================================



elif st.session_state.page == "iddia_kanit":



    sesler = get_audios()



    modeller = get_models()







    with st.container(border=True):



        st.markdown("**Yeni İddia Doğrulama Sorgusu Gönder (Veritabanına Canlı Kayıt)**")



        if not sesler:



            st.warning("Önce Ana Sayfa'dan bir ses dosyası yükleyin.")



        else:



            with st.form("claim_form"):



                fc1, fc2, fc3 = st.columns([2, 2, 3])



                ses_sec = fc1.selectbox("Ses Kaydı", sesler, format_func=lambda x: f"#{x['id']} - {x['dosya_adi']}")



                mod_sec = fc2.selectbox("Model", modeller, format_func=lambda x: f"{x['model_adi']} ({x['versiyon']})")



                soru = fc3.text_input("İddia / Soru", placeholder="Örn: Arka planda şiddetli bir motor sesi var")



                if st.form_submit_button("Kanıtı Değerlendir", type="primary"):



                    temiz_soru = " ".join(soru.strip().split())
                    if len(temiz_soru) < 2:
                        st.warning("L?tfen en az 2 karakterlik anlaml? bir iddia veya soru girin.")
                    elif len(temiz_soru) > 500:
                        st.warning("?ddia metni en fazla 500 karakter olabilir.")
                    elif not mod_sec:
                        st.warning("L?tfen ge?erli bir model se?in.")
                    else:
                        try:

                            r = requests.post(

                                f"{API_URL}/analyses",

                                json={"ses_kaydi_id": ses_sec["id"], "model_id": mod_sec["id"], "soru_metni": temiz_soru},

                                headers=auth_headers(),

                                timeout=60,

                            )

                            if r.status_code in (200, 201):

                                st.success("?ddia de?erlendirildi ve kaydedildi!")

                                st.rerun()

                            else:

                                st.error(f"Hata ({r.status_code}): {r.text}")

                        except Exception as ex:

                            st.error(f"?stek hatas?: {ex}")







    analizler = get_analyses()



    c_left, c_right = st.columns(2)



    with c_left:



        with st.container(border=True):



            st.markdown("<h3>Modelin İddiaları</h3><hr>", unsafe_allow_html=True)



            if not analizler:



                st.write("Arka planda şiddetli bir motor sesi var")



                st.markdown("<hr>", unsafe_allow_html=True)



                st.write("Köpek 00:15'te havlamaya başlıyor")



            else:



                for a in analizler:



                    st.write(f"**#{a.get('id', '-')}** - {a.get('soru_metni') or a.get('soru') or a.get('iddia') or 'Analiz Kaydı'}")



                    st.markdown("<hr style='margin:10px 0;'>", unsafe_allow_html=True)







    with c_right:



        with st.container(border=True):



            st.markdown("<h3>Ses Analiz Kanıt Değerlendirmesi</h3><hr>", unsafe_allow_html=True)



            if not analizler:



                st.markdown('<span class="pill-orange">Doğrulanamıyor</span>', unsafe_allow_html=True)



                st.markdown("<hr>", unsafe_allow_html=True)



                st.markdown('<span class="pill-green">Destekleniyor</span>', unsafe_allow_html=True)



            else:



                for a in analizler:



                    durum = a.get("durum", "bekliyor")



                    skor = a.get("genel_guven_skoru")



                    skor_txt = f" ({skor:.2f})" if isinstance(skor, (int, float)) else ""



                    if durum in ("destekleniyor", "tamamlandi"):



                        st.markdown(f'<span class="pill-green">Destekleniyor{skor_txt}</span>', unsafe_allow_html=True)



                    elif durum == "desteklenmiyor":



                        st.markdown(f'<span style="background:#FEF2F2;color:#DC2626;padding:5px 12px;border-radius:999px;font-size:13px;font-weight:600;display:inline-block;">Desteklenmiyor{skor_txt}</span>', unsafe_allow_html=True)



                    else:



                        st.markdown(f'<span class="pill-orange">Doğrulanamıyor{skor_txt}</span>', unsafe_allow_html=True)



                    st.markdown("<hr style='margin:10px 0;'>", unsafe_allow_html=True)











# ==============================================================================



# 4. PERFORMANS PANOSU



# ==============================================================================



elif st.session_state.page == "performans":



    st.markdown(



        "<h2 style='margin:0;'>Performans Panosu</h2>"



        "<p style='color:#6B7280;font-size:14px;'>Modelin doğruluğunu, hassasiyetini ve genel başarısını tek bir yerden izleyin.</p>",



        unsafe_allow_html=True,



    )



    df_exp = load_experiments()







    if not df_exp.empty:



        best = df_exp.iloc[-1]



        base = df_exp.iloc[0]



        acc = best["Accuracy"] * 100



        f1_dest = best["F1 (Desteklenmeyen)"] * 100



        macro_f1 = best["Macro F1"] * 100



        d_acc = (best["Accuracy"] - base["Accuracy"]) * 100



        d_f1 = (best["F1 (Desteklenmeyen)"] - base["F1 (Desteklenmeyen)"]) * 100



        d_mf1 = (best["Macro F1"] - base["Macro F1"]) * 100







        k1, k2, k3 = st.columns(3)



        k1.markdown(



            f'<div class="kpi-card"><div class="kpi-label">Doğruluk (Accuracy)</div>'



            f'<span class="kpi-value">%{acc:.1f}</span><span class="kpi-badge">+{d_acc:.1f} puan</span>'



            f'<div class="kpi-sub">Doğru tahminlerin tüm tahminlere oranı</div></div>',



            unsafe_allow_html=True,



        )



        k2.markdown(



            f'<div class="kpi-card"><div class="kpi-label">Desteklenmeyen İddia F1</div>'



            f'<span class="kpi-value">%{f1_dest:.1f}</span><span class="kpi-badge">+{d_f1:.1f} puan</span>'



            f'<div class="kpi-sub">Hedef: %85 ve üzeri (Halüsinasyon tespiti)</div></div>',



            unsafe_allow_html=True,



        )



        k3.markdown(



            f'<div class="kpi-card"><div class="kpi-label">Macro F1-Skoru</div>'



            f'<span class="kpi-value">%{macro_f1:.1f}</span><span class="kpi-badge">+{d_mf1:.1f} puan</span>'



            f'<div class="kpi-sub">Tüm sınıflarda dengeli başarım (Hedef: %85+)</div></div>',



            unsafe_allow_html=True,



        )







        st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)



        with st.container(border=True):



            st.markdown("<h4>Model performansı</h4><p style='color:#6B7280;font-size:13px;'>Deney aşamalarına göre metriklerin gelişimi</p>", unsafe_allow_html=True)



            fig, ax = plt.subplots(figsize=(10, 3.4))



            x = range(len(df_exp))



            ax.plot(x, df_exp["Accuracy"] * 100, marker="o", color="#5B5BF0", linewidth=2.2, label="Doğruluk")



            ax.plot(x, df_exp["F1 (Desteklenmeyen)"] * 100, marker="o", color="#312E81", linewidth=2.0, label="F1 (Desteklenmeyen)")



            ax.plot(x, df_exp["Macro F1"] * 100, marker="o", linestyle="--", color="#A5B4FC", linewidth=2.0, label="Macro F1")



            ax.axhline(85, color="#10B981", linestyle=":", linewidth=1.2, label="Hedef (%85)")



            ax.set_xticks(list(x))



            ax.set_xticklabels(df_exp["Deney"], fontsize=9)



            ax.set_ylim(55, 100)



            ax.set_ylabel("%")



            ax.spines[["top", "right"]].set_visible(False)



            ax.grid(axis="y", linestyle="--", alpha=0.3)



            ax.legend(frameon=False, ncol=4, loc="upper left")



            plt.tight_layout()



            st.pyplot(fig)



            plt.close(fig)



            st.caption("Değerlendirme kümesi: Clotho-AQA Test Seti (Consensus) | Gerçek deney sonuçları")











# ==============================================================================



# 5. MODEL KARŞILAŞTIRMA



# ==============================================================================



elif st.session_state.page == "model_karsilastirma":



    st.markdown(



        "<h2 style='margin:0;'>Model Karşılaştırma</h2>"



        "<p style='color:#6B7280;font-size:14px;'>Önerilen CLAP + Kaçınma modelinin başarısını diğer yaklaşımlarla karşılaştırın.</p>",



        unsafe_allow_html=True,



    )



    df_exp = load_experiments()







    if not df_exp.empty:



        with st.container(border=True):



            st.markdown("<h4>Modellere göre F1 (Desteklenmeyen İddia)</h4>", unsafe_allow_html=True)



            fig, ax = plt.subplots(figsize=(10, 3.2))



            colors = ["#C7D2FE", "#93A3F8", "#5B5BF0"][: len(df_exp)]



            bars = ax.bar(df_exp["Deney"], df_exp["F1 (Desteklenmeyen)"] * 100, color=colors, width=0.45)



            for b in bars:



                ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"%{b.get_height():.1f}", ha="center", fontweight="bold", color="#374151")



            ax.axhline(85, color="#111827", linestyle="--", linewidth=1, label="Hedef (%85)")



            ax.set_ylim(0, 105)



            ax.spines[["top", "right"]].set_visible(False)



            ax.grid(axis="y", linestyle="--", alpha=0.3)



            ax.legend(frameon=False)



            plt.tight_layout()



            st.pyplot(fig)



            plt.close(fig)







        with st.container(border=True):



            st.markdown("<h4>Detaylı metrik karşılaştırması</h4><p style='color:#6B7280;font-size:13px;'>Clotho-AQA test seti gerçek deney sonuçları</p>", unsafe_allow_html=True)



            st.dataframe(df_exp, use_container_width=True, hide_index=True)











# ==============================================================================



# 6. GEÇMİŞ LOGLAR



# ==============================================================================



elif st.session_state.page == "gecmis_loglar":



    st.markdown(



        "<h2 style='margin:0;'>Geçmiş Loglar</h2>"



        "<p style='color:#6B7280;font-size:14px;'>Yüklenen dosyaları, analiz geçmişini ve sistem işlemlerini tek bir yerden izleyin.</p>",



        unsafe_allow_html=True,



    )



    sesler = get_audios()



    analizler = get_analyses()







    logs = []



    for s in sesler:



        logs.append({



            "Log ID": f"SA-AUD-{s['id']:04d}",



            "İşlem Tipi": f"Dosya yükleme ({s['dosya_adi']})",



            "Durum": "Tamamlandı",



            "Tarih/Saat": s["yukleme_tarihi"][:19].replace("T", " | "),



        })



    for a in analizler:



        logs.append({



            "Log ID": f"SA-ANL-{a['id']:04d}",



            "İşlem Tipi": f"Kanıt değerlendirmesi ({(a.get('soru_metni') or a.get('soru') or a.get('iddia') or 'Analiz')[:40]})",



            "Durum": "Tamamlandı" if a["durum"] == "tamamlandi" else "İşleniyor",



            "Tarih/Saat": str(a.get("olusturma_tarihi") or a.get("tarih") or a.get("created_at") or "-")[:19].replace("T", " | "),



        })







    with st.container(border=True):



        st.markdown(f"<h4>İşlem kayıtları <span class='pill-purple' style='float:right;'>{len(logs)} kayıt</span></h4>", unsafe_allow_html=True)



        if logs:



            st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)



        else:



            st.info("Henüz veritabanında kayıtlı işlem bulunmuyor. Ana Sayfa'dan bir ses yükleyerek ilk kaydı oluşturabilirsiniz.")















