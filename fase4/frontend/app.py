import streamlit as st
import requests
import pandas as pd
import time
import os
import json

st.set_page_config(page_title="BIO Compliance Scanner", layout="wide")

# Modern theme and hiding Streamlit elements
st.markdown("""
    <style>
    @import url('https://rsms.me/inter/inter.css');
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    .stTextInput > div > div > input {
        border-radius: 10px;
        padding: 12px;
    }
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        padding: 12px 24px;
        transition: all 0.2s;
    }
    .stMetric {
        background-color: #f1f5f9;
        padding: 20px;
        border-radius: 16px;
        border: 1px solid #e2e8f0;
    }
    div[data-testid="stDataFrame"] {
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
    </style>
    """, unsafe_allow_html=True)
>>>>>>>

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8001")

if "scan_results" not in st.session_state:
    st.session_state.scan_results = []
if "is_scanning" not in st.session_state:
    st.session_state.is_scanning = False

st.title("🛡️ BIO Normen Compliance Scanner")
st.caption("Fase 4: Geautomatiseerde toetsing aan de Baseline Informatiebeveiliging Overheid")

url = st.text_input("Voer de URL van de soevereine aanbieder in:", placeholder="https://cloud.provider.nl")

if st.button("Start BIO Scan", type="primary", disabled=st.session_state.is_scanning):
    if not url:
        st.error("Voer eerst een URL in.")
    else:
        st.session_state.is_scanning = True
        st.session_state.scan_results = []
        
        try:
            # 1. Get Norms
            norms = requests.get(f"{BACKEND_URL}/norms").json()
            
            progress_bar = st.progress(0, text="Initialiseren van scan...")
            
            # 2. Scan each norm
            for i, norm in enumerate(norms):
                norm_name = norm['name']
                progress_text = f"Bezig met toetsen van: {norm['id']} - {norm_name}"
                progress_bar.progress((i + 1) / len(norms), text=progress_text)
                
                res = requests.post(f"{BACKEND_URL}/scan-norm", json={
                    "url": url,
                    "norm_id": norm['id'],
                    "norm_name": norm_name
                }).json()
                
                st.session_state.scan_results.append(res)
                # Small delay for visual effect
                time.sleep(0.1)
            
            progress_bar.empty()
            st.success("BIO Scan voltooid!")
            
        except Exception as e:
            st.error(f"Fout bij verbinding met backend: {e}")
        finally:
            st.session_state.is_scanning = False

# Display Results
if st.session_state.scan_results:
    df = pd.DataFrame(st.session_state.scan_results)
    
    st.divider()
    st.header("Scan Resultaten")
    
    # Summary Metrics
    col1, col2, col3 = st.columns(3)
    avg_score = df['score'].mean()
    compliant_count = len(df[df['status'] == 'Compliant'])
    
    col1.metric("Gemiddelde Score", f"{avg_score:.1f}%")
    col2.metric("Compliant Normen", f"{compliant_count}/{len(df)}")
    col3.metric("Risico Profiel", "Laag" if avg_score > 80 else "Medium")

    # Interactive Table
    st.subheader("Gedetailleerde Bevindingen")
    
    def color_status(val):
        color = '#238636' if val == 'Compliant' else '#9e6a03'
        return f'background-color: {color}'

    st.dataframe(
        df[['norm_id', 'status', 'score', 'finding']],
        column_config={
            "norm_id": "Norm ID",
            "status": "Status",
            "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100),
            "finding": "AI Bevinding"
        },
        use_container_width=True,
        hide_index=True
    )

    # Download Report
    st.divider()
    report_text = f"BIO COMPLIANCE RAPPORT\n"
    report_text += f"Aanbieder: {url}\n"
    report_text += f"Datum: {time.strftime('%Y-%m-%d %H:%M')}\n"
    report_text += f"Gemiddelde Score: {avg_score:.1f}%\n"
    report_text += "="*50 + "\n\n"
    for res in st.session_state.scan_results:
        report_text += f"[{res['norm_id']}] Score: {res['score']}% - Status: {res['status']}\n"
        report_text += f"Bevinding: {res['finding']}\n"
        report_text += "-"*30 + "\n"

    st.download_button(
        label="📥 Download Compliance Rapport (TXT)",
        data=report_text,
        file_name=f"BIO_Rapport_{url.replace('https://', '').replace('/', '_')}.txt",
        mime="text/plain"
    )
elif not st.session_state.is_scanning:
    st.info("Voer een URL in en druk op 'Start BIO Scan' om de toetsing te beginnen.")
