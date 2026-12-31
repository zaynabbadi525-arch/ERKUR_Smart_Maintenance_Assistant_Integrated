"""ERKUR Smart Maintenance Assistant | redesigned Task 4 interface.
Run from this folder: streamlit run app.py
Place the verified Task 2 pipeline at models/t2_best_model_pipeline.pkl to enable ML prediction.
"""
import os, csv, datetime, pickle, html, io
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from assistant import MaintenanceAssistant
from entities import extract_entities

HERE=os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE=os.path.join(HERE,'ERKUR_ER90-4_Expanded_Operation_Maintenance_RAG_Chunks.txt')
TELEMETRY=os.path.join(HERE,'ERKUR_ER904__Synthetic_Telemetry.csv')
EVENTS=os.path.join(HERE,'ERKUR_ER904_Synthetic_Fault_Maintenance_Events.csv')
GUIDE=os.path.join(HERE,'ERKUR_ER90-4_Machine_Specifications_and_Data_Guide.xlsx')
MODEL_PATH=os.environ.get('TASK2_MODEL_PATH',os.path.join(HERE,'models','t2_best_model_pipeline.pkl'))
LOG=os.path.join(HERE,'interaction_log.csv')
CLASS_LABELS={'NORMAL':'Normal','AIR_SUPPLY_DROP':'Air supply drop','COOLING_PERFORMANCE_LOSS':'Cooling performance loss','FORM_HEATING_INSTABILITY':'Forming heating instability','PUNCH_CUT_MISALIGNMENT':'Punch/cut misalignment','STACKING_FEED_JAM':'Stacking/feed jam','VACUUM_PERFORMANCE_LOSS':'Vacuum performance loss'}
FEATURES=['shift','product_recipe_id','sheet_thickness_mm','sheet_width_mm','forming_temp_setpoint_c','forming_zone_temp_c','forming_temp_deviation_c','cycles_per_min','air_supply_pressure_bar','vacuum_system_load_pct','vacuum_pump_current_a','chiller_outlet_temp_c','chiller_return_temp_c','forming_motor_current_a','punch_cut_vibration_rms_mm_s','sheet_feed_position_error_mm','stacking_delay_ms','reject_rate_pct']
DISCLAIMER='Academic decision-support prototype. The telemetry and event history are synthetic educational data, not real factory records. This application is not an OEM service manual. Do not use it to operate, adjust, reset, isolate, or repair machinery. Safety-critical work must be handled by authorised personnel using serial-specific approved documentation.'

st.set_page_config(page_title='ERKUR Smart Maintenance Assistant',page_icon='⚙️',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container{padding-top:1.6rem;padding-bottom:2.5rem;max-width:1400px}
.hero{padding:2rem 2.2rem;border-radius:18px;background:linear-gradient(115deg,#10243b,#1b5870);color:white;margin-bottom:1.2rem}
.hero h1{font-size:2.15rem;margin:0 0 .45rem 0}.hero p{font-size:1rem;opacity:.9;margin:0}
.kpi{padding:1rem;border:1px solid #dce5ec;border-radius:13px;background:rgba(245,248,251,.7)}
.section-note{padding:.8rem 1rem;border-left:4px solid #2586a6;background:#f1f7fa;border-radius:6px;margin:.6rem 0 1rem}
div[data-testid="stMetric"]{border:1px solid #e1e8ee;padding:12px;border-radius:12px}
</style>''',unsafe_allow_html=True)

@st.cache_data
def load_data():
    t=pd.read_csv(TELEMETRY,parse_dates=['timestamp']); e=pd.read_csv(EVENTS,parse_dates=['start_timestamp','end_timestamp']); s=pd.read_excel(GUIDE,sheet_name='OEM_Specs'); readme=pd.read_excel(GUIDE,sheet_name='README',header=None)
    return t,e,s,readme
@st.cache_resource
def get_assistant(): return MaintenanceAssistant(KNOWLEDGE,k=5,min_score=2)
@st.cache_resource
def load_model():
    if not os.path.isfile(MODEL_PATH): return None,'Task 2 pipeline file is missing. Add the verified t2_best_model_pipeline.pkl to the models folder.'
    try:
        with open(MODEL_PATH,'rb') as f: return pickle.load(f),None
    except Exception as ex: return None,f'Pipeline load error: {ex}'
def log_event(payload):
    exists=os.path.exists(LOG)
    with open(LOG,'a',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(payload));
        if not exists:w.writeheader()
        w.writerow(payload)
def pretty(x): return CLASS_LABELS.get(str(x),str(x).replace('_',' ').title())

try: telemetry,events,specs,readme=load_data()
except Exception as ex: st.error(f'Project data could not be loaded: {ex}'); st.stop()
model,model_error=load_model()

with st.sidebar:
    st.markdown('## ⚙️ ERKUR Assistant')
    st.caption('ER 90-4 · Predictive maintenance prototype')
    page=st.radio('WORKSPACE',['Overview','1 · Machine specifications','2 · AI knowledge assistant','3 · Prediction','4 · Fault & maintenance','5 · Telemetry analytics'],index=0)
    st.divider(); st.markdown('**Project status**')
    st.success(f'{len(telemetry):,} synthetic telemetry rows')
    st.success(f'{len(events)} simulated fault events')
    st.success(f'{len(get_assistant().ret.chunks)} knowledge chunks')
    st.success('Task 2 model loaded') if model is not None else st.warning('Prediction model not connected')
    st.caption('Data provenance is shown throughout the workspace.')

st.markdown('<div class="hero"><h1>ERKUR Smart Maintenance Assistant</h1><p>Machine context → condition prediction → evidence-based fault and maintenance support</p></div>',unsafe_allow_html=True)
st.warning(DISCLAIMER)

if page=='Overview':
    st.subheader('Welcome to the maintenance workspace')
    st.markdown('<div class="section-note">Start with the machine specifications, then use the AI Knowledge Assistant to explore the available maintenance evidence. Continue to Prediction and Fault & Maintenance to connect model outputs with relevant evidence.</div>',unsafe_allow_html=True)
    a,b,c=st.columns(3)
    a.metric('Machine','ERKUR ER 90-4'); b.metric('Telemetry records',f'{len(telemetry):,}'); c.metric('Knowledge chunks',len(get_assistant().ret.chunks))
    st.markdown('### Recommended workflow')
    cols=st.columns(3)
    for col,num,title,desc in zip(cols,['01','02','03'],['Machine specifications','AI knowledge assistant','Prediction'],['Understand verified machine-family limits and caveats.','Ask questions and inspect source-attributed maintenance evidence using NLP retrieval.','Select a synthetic sensor record and run the saved Task 2 model; then review fault-specific evidence.']):
        with col:
            st.markdown(f'<div class="kpi"><h2>{num}</h2><h4>{title}</h4><p>{desc}</p></div>',unsafe_allow_html=True)
    st.markdown('### Data and evidence boundaries')
    st.write('- **Machine references:** public ERKUR product information plus clearly labelled educational synthesis; not a serial-specific OEM manual.')
    st.write('- **Telemetry and event records:** synthetic educational data; not factory observations or real maintenance history.')
    st.write('- **Prediction:** enabled only when the verified Task 2 pipeline is present and its input schema matches.')
    st.write('- **Retrieval:** Bag-of-Words frequency vectors with raw dot-product ranking; source, chunk and provenance are displayed.')

elif page=='1 · Machine specifications':
    st.subheader('Machine specifications & operating context')
    st.caption('Values below are taken from the project workbook. Source and interpretation/caveat are shown for every item.')
    key=specs[specs['Parameter'].astype(str).str.contains('Machine model|Operating cycles|Max dry cycles|Sheet thickness|Sheet width|Maximum mould|Forming/cutting area|Operation pressure',case=False,regex=True)]
    for _,r in key.iterrows():
        with st.container(border=True):
            x,y=st.columns([1,2]); x.markdown(f'**{r["Parameter"]}**\n\n### {r["OEM value"]}')
            y.write(f'**Source:** {r["Source"]}'); y.write(f'**Interpretation:** {r["Interpretation / caveat"]}')
    with st.expander('Full specifications reference table'):
        st.dataframe(specs,use_container_width=True,hide_index=True)
    st.info('Important: catalogue/design limits are not confirmed site settings. Actual fitted options, commissioned setpoints and serial-specific limits must be verified with authorised factory/OEM documentation.')

elif page=='3 · Prediction':
    st.subheader('Machine condition prediction')
    st.caption('Choose a row from the synthetic ERKUR telemetry dataset. Only the documented predictor columns are passed to the saved pipeline; target and leakage fields are excluded.')
    if model is None: st.error(model_error); st.info('The interface is prepared, but a genuine ML prediction cannot be displayed until the actual Task 2 pipeline file is supplied. No event label or manual selection is substituted for a model output.')
    idx=st.number_input('Telemetry row index',min_value=0,max_value=len(telemetry)-1,value=0,step=1)
    row=telemetry.iloc[[int(idx)]]
    st.write(f"**Timestamp:** {row.iloc[0]['timestamp']}  ·  **Machine ID:** {row.iloc[0].get('machine_id','—')}  ·  **Origin:** {row.iloc[0].get('record_origin','Synthetic simulation')}")
    st.dataframe(row[[c for c in FEATURES if c in row.columns]],use_container_width=True,hide_index=True)
    if st.button('Run condition prediction',type='primary',disabled=model is None):
        try:
            X=row[FEATURES].copy(); expected=list(getattr(model,'feature_names_in_',[]))
            if expected:
                missing=[c for c in expected if c not in X.columns]
                if missing: raise ValueError(f'Model expects missing features: {missing}')
                X=X[expected]
            pred=str(model.predict(X)[0]); st.session_state['last_prediction']=pred
            st.session_state['last_confidence']=None
            st.success(f'Predicted condition: **{pretty(pred)}**')
            if hasattr(model,'predict_proba'):
                probs=model.predict_proba(X)[0]; classes=list(getattr(model,'classes_',range(len(probs))))
                ranked=sorted(zip(classes,probs),key=lambda z:z[1],reverse=True)
                st.session_state['last_confidence']=float(ranked[0][1])
                st.metric('Top-class probability',f'{ranked[0][1]:.1%}')
                st.dataframe(pd.DataFrame({'Class':[pretty(c) for c,p in ranked],'Probability':[f'{p:.1%}' for c,p in ranked]}),hide_index=True,use_container_width=True)
            st.caption('Model output from the saved Task 2 pipeline; input record is synthetic educational telemetry.')
            st.markdown('#### Prediction-led maintenance evidence')
            result=get_assistant().answer(f'What maintenance information and evidence is available for {pretty(pred)}?',predicted_class=pred,confidence=st.session_state['last_confidence'])
            st.info(result['message'])
            for hit in result['evidence']:
                with st.expander(f"{hit['title'] or hit['id']} · dot product {hit['score']} · {hit['source']}"):
                    st.write(hit['snippet']); st.caption(f"Chunk {hit['id']} | Topic {hit['section']} | {hit.get('provenance','')} | {hit.get('status','')}")
        except Exception as ex: st.error(f'Prediction failed validation: {ex}')
    elif st.session_state.get('last_prediction'):
        st.info(f"Last prediction in this session: {pretty(st.session_state['last_prediction'])}")

elif page=='4 · Fault & maintenance':
    st.subheader('Fault & maintenance event explorer')
    st.caption('All listed events are simulated examples. Notes are not instructions or verified factory interventions.')
    opts=['All']+sorted(events.fault_type.dropna().unique().tolist()); selected=st.selectbox('Fault category',opts)
    view=events if selected=='All' else events[events.fault_type==selected]
    x,y,z=st.columns(3); x.metric('Events',len(view)); y.metric('Total simulated downtime',f"{int(view.downtime_minutes.sum())} min"); z.metric('Mean downtime',f"{view.downtime_minutes.mean():.1f} min" if len(view) else '—')
    st.dataframe(view[['event_id','start_timestamp','fault_type','alarm_code','downtime_minutes','event_class','maintenance_action_note','data_provenance']],use_container_width=True,hide_index=True)
    if selected!='All':
        st.markdown('### Related knowledge-base evidence')
        res=get_assistant().answer(f'Explain available evidence and maintenance information for {pretty(selected)}',predicted_class=selected)
        if res['evidence']:
            for h in res['evidence']:
                with st.expander(f"{h['title'] or h['id']} · score {h['score']}"):
                    st.write(h['snippet']); st.caption(f"{h['source']} · {h['section']} · {h.get('provenance','')}")
        else: st.info(res['message'])
    st.bar_chart(events.groupby('fault_type').size().sort_values(ascending=False))

elif page=='2 · AI knowledge assistant':
    st.subheader('Ask the ERKUR knowledge assistant')
    st.caption('Searches the ERKUR reference chunks using frequency Bag-of-Words and raw dot-product similarity. It does not invent missing OEM procedures.')
    with st.expander('How the NLP retrieval works — BoW and Embeddings'):
        st.markdown('''**Bag-of-Words (implemented):** each chunk and technician query is tokenised; a vocabulary is built; each text is represented by word-frequency counts; the query vector is compared with each chunk vector using a raw dot product. A larger score means more shared term frequency, not a probability or proof of correctness. The UI displays the chunk, source, section, provenance and score.

**Strengths of BoW:** simple, transparent, fast, easy to reproduce and suitable for exact technical terms such as component names or fault identifiers. **Limitations:** it does not understand meaning or synonyms, word order or context; spelling variants and abbreviations can reduce matching quality; common repeated words may dominate.

**Embeddings (explained, not claimed as implemented):** an embedding model maps text into dense numeric vectors so semantically related phrases can be close even when they do not share exact words. This can improve synonym and paraphrase retrieval, but requires a suitable model, more compute, evaluation on domain-specific maintenance queries and careful source grounding. This version retains the required BoW/dot-product baseline rather than pretending embeddings are active.''')
    predicted=st.session_state.get('last_prediction')
    if predicted: st.info(f'Current session prediction context: {pretty(predicted)}')
    q=st.text_area('Ask a machine or maintenance question',placeholder='Example: What evidence is available about vacuum performance loss on the ER 90-4?',height=110)
    st.markdown('**Voice input (optional)**')
    audio=st.audio_input('Record your question')
    if audio is not None and st.button('Transcribe recording'):
        try:
            import speech_recognition as sr
            recognizer=sr.Recognizer()
            with sr.AudioFile(io.BytesIO(audio.getvalue())) as source:
                recorded=recognizer.record(source)
            transcript=recognizer.recognize_google(recorded)
            st.session_state['voice_transcript']=transcript
            st.success('Transcription completed. Review the text below before retrieval.')
            st.code(transcript)
        except ImportError:
            st.error('Speech-to-text package is not installed. Install SpeechRecognition from requirements.txt, then restart the app.')
        except Exception as ex:
            st.error(f'Could not transcribe this recording: {ex}. You can still use typed input.')
    if st.session_state.get('voice_transcript'):
        if st.button('Use transcribed question'):
            q=st.session_state['voice_transcript']
            st.session_state['assistant_query']=q
    use_context=st.checkbox('Use the latest model prediction as retrieval context',value=bool(predicted),disabled=not bool(predicted))
    if st.button('Retrieve evidence',type='primary'):
        q=st.session_state.get('assistant_query',q)
        result=get_assistant().answer(q,predicted_class=predicted if use_context else None,confidence=st.session_state.get('last_confidence') if use_context else None)
        st.info(result['message'])
        if result.get('entities'): st.write('**Detected entities (Regex):**',result['entities'])
        if result['evidence']:
            st.markdown('### Retrieved evidence')
            for h in result['evidence']:
                with st.expander(f"{h['title'] or h['id']}  |  Dot product: {h['score']}  |  Cosine diagnostic: {h['cosine_score']}",expanded=True):
                    st.write(h['snippet']); st.caption(f"Chunk ID: {h['id']} · Source: {h['source']} · Section: {h['section']} · Provenance: {h.get('provenance','')} · Status: {h.get('status','')}")
        log_event({'time':datetime.datetime.now().isoformat(timespec='seconds'),'query':q,'status':result['status'],'prediction_context':predicted if use_context else '', 'top_chunk':result.get('evidence',[{}])[0].get('id','')})
        st.caption('No sufficiently relevant passage means no recommendation is generated. Educational synthesis is not an OEM procedure.')
    st.divider(); st.markdown('#### Read response aloud')
    speech=st.text_area('Text-to-speech text',value='Retrieved evidence is shown above. Verify the source and consult authorised personnel for safety-critical work.',height=70,key='tts_text')
    safe=html.escape(speech).replace('\\n',' ')
    components.html(f'''<button onclick="let u=new SpeechSynthesisUtterance('{safe}'); speechSynthesis.cancel(); speechSynthesis.speak(u);" style="padding:10px 18px;border-radius:8px;border:0;background:#1b5870;color:white;cursor:pointer">🔊 Speak text</button>''',height=55)
    st.caption('Browser speech synthesis is used where supported. Typed input remains available as fallback; microphone speech-to-text can be added after confirming the deployment environment and browser permissions.')

elif page=='5 · Telemetry analytics':
    st.subheader('Synthetic telemetry analytics')
    st.caption('This is simulated teaching data, not live machine monitoring.')
    d0,d1=st.columns(2); start=d0.date_input('Start date',telemetry.timestamp.min().date()); end=d1.date_input('End date',telemetry.timestamp.max().date())
    d=telemetry[(telemetry.timestamp.dt.date>=start)&(telemetry.timestamp.dt.date<=end)]
    if start>end: st.error('Start date must be on or before end date.')
    else:
        a,b,c=st.columns(3); a.metric('Records',f'{len(d):,}'); b.metric('Average reject rate',f"{d.reject_rate_pct.mean():.2f}%" if len(d) else '—'); c.metric('Average cycles/min',f"{d.cycles_per_min.mean():.2f}" if len(d) else '—')
        metrics=['forming_zone_temp_c','air_supply_pressure_bar','vacuum_system_load_pct','vacuum_pump_current_a','chiller_outlet_temp_c','forming_motor_current_a','punch_cut_vibration_rms_mm_s','sheet_feed_position_error_mm','stacking_delay_ms','reject_rate_pct']
        metric=st.selectbox('Parameter trend',metrics)
        if len(d): st.line_chart(d.set_index('timestamp')[[metric]].resample('1h').mean().dropna()); st.dataframe(d[['timestamp',metric,'operating_state','record_origin']].tail(25),use_container_width=True,hide_index=True)
        else: st.info('No rows in this date range.')

st.divider(); st.caption('ERKUR Smart Maintenance Assistant · Educational prototype · Verify all machine-specific facts against approved serial-specific documentation.')
