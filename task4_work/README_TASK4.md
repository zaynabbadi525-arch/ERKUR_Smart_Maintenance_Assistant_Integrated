# ERKUR Smart Maintenance Assistant — redesigned Task 4

## Run locally
```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

## Workspace flow
1. Overview
2. Machine specifications
3. Prediction (requires the real Task 2 model pipeline)
4. Fault & maintenance event explorer
5. AI knowledge assistant (BoW + raw dot product, provenance, Regex entities, typed and optional recorded voice input, browser text-to-speech)
6. Synthetic telemetry analytics

## Required model artifact
Put the genuine Task 2 pipeline at:
`models/t2_best_model_pipeline.pkl`

The project ZIP available for this revision did **not** contain this model. Until it is supplied, the prediction interface intentionally stays disabled; it never substitutes a simulated event label or hand-picked class for a model prediction. Once supplied, the app checks the expected feature schema and passes only the 18 listed predictor columns.

## Evidence and limitations
- Telemetry and fault-event CSVs are synthetic educational records, not real factory data.
- Public product-page/brochure facts are machine-family references, not serial-specific site settings.
- The knowledge-base file contains mixed provenance; inspect each chunk's source/provenance/status. Educational synthesis is not an OEM procedure.
- Retrieval uses frequency Bag-of-Words and raw dot-product ranking; cosine is shown only as a diagnostic.
- Voice input uses the browser recording widget plus optional SpeechRecognition transcription; typed input remains available. Text-to-speech uses browser speech synthesis.
- This is not an operating or repair instruction system. Safety-critical work requires authorised personnel and approved serial-specific documentation.

## Main modules
- `app.py`: redesigned Streamlit user interface and workflow.
- `assistant.py`: response handling, empty/ambiguous/no-evidence fallback, prediction context.
- `rag.py`: chunk loading and BoW/dot-product retrieval.
- `entities.py`: regular-expression entity extraction.
- `voice.py`: legacy console voice prototype; the current UI voice controls are integrated in `app.py`.
- `source_permission_record.csv`: source/provenance notes.
- `retrieval_test_log.csv`: previous retrieval test evidence.
