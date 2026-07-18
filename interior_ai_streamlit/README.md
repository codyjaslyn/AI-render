# StudioRender AI — Python Streamlit Photo Renderer

Upload an interior photograph, choose a design theme, and generate a photorealistic redesign while preserving the original room geometry and camera perspective.

## Render-standard upgrades

- Uses `gpt-image-2` by default
- 1536 × 1024 landscape output
- High-quality image-edit mode
- Strict wall, door, window, opening, camera and perspective constraints
- Professional material, lighting, scale and artifact-control prompt
- Concept, Professional and Portfolio render standards
- Controls for items to retain, remove or replace
- Server-side API key instead of asking customers for a key
- Persistent render and download after Streamlit reruns

## Run with Python on Windows

```cmd
cd interior_ai_streamlit
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
mkdir .streamlit
copy .streamlit\secrets.toml.example .streamlit\secrets.toml
notepad .streamlit\secrets.toml
python -m streamlit run app.py
```

Place your private API key in `.streamlit/secrets.toml`:

```toml
OPENAI_API_KEY = "sk-proj-your-private-key"
```

Do not distribute or commit the real secrets file.

## macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p .streamlit
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
python -m streamlit run app.py
```

## Important

The result is a design visualization, not a measured BIM model or construction drawing. Confirm geometry, dimensions, materials and buildability before construction.
