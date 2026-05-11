import streamlit as st
import httpx, json, base64
from pathlib import Path

API = 'http://localhost:8000/api/v1'

st.set_page_config(page_title='Urdu OCR', page_icon='📄', layout='wide')
st.title('🔤 Urdu OCR System — Phase 1 Prototype')

with st.sidebar:
    engine  = st.selectbox('OCR Engine', ['auto','paddle','google'])
    preproc = st.checkbox('Enable Preprocessing', value=True)
    export  = st.multiselect('Export Formats', ['json','csv','excel','pdf'],
                             default=['json'])

uploaded = st.file_uploader('Upload Urdu Document',
    type=['jpg','jpeg','png','pdf'])

if uploaded and st.button('Extract Text', type='primary'):
    with st.spinner('Processing...'):
        r = httpx.post(f'{API}/ocr/extract',
            files={'file': (uploaded.name, uploaded.getvalue())},
            data={'engine': engine, 'preprocess': str(preproc)},
            timeout=60)
    if r.status_code == 200:
        data = r.json()
        col1, col2, col3 = st.columns(3)
        col1.metric('Blocks Found', len(data['text_blocks']))
        col2.metric('Avg Confidence', f"{data['confidence_avg']:.1%}")
        col3.metric('Engine Used', data['engine_used'].upper())

        st.subheader('Extracted Text (RTL)')
        st.markdown(f"<div dir='rtl' style='font-size:18px;
            font-family:Noto Nastaliq Urdu;line-height:2;'>
            {data['full_text'].replace(chr(10),'<br>')}</div>",
            unsafe_allow_html=True)

        if data['tables']:
            st.subheader(f"Tables ({len(data['tables'])} found)")
            for i,t in enumerate(data['tables']):
                st.write(f'Table {i+1}')
                st.dataframe(t['cells'])

        st.download_button('Download JSON',
            json.dumps(data, ensure_ascii=False, indent=2),
            file_name='ocr_result.json', mime='application/json')
    else:
        st.error(f'Error {r.status_code}: {r.text}')
