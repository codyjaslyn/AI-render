from __future__ import annotations

import base64
import io
import os
from dataclasses import dataclass
from typing import Optional

import streamlit as st
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from prompt_engine import QUALITY_LEVELS, THEMES, build_render_prompt


@dataclass
class RenderSettings:
    theme: str
    room_type: str
    strength: int
    lighting: str
    palette: str
    custom_notes: str
    preserve_layout: bool
    quality_level: str
    camera_notes: str
    keep_items: str
    remove_items: str


st.set_page_config(page_title="StudioRender AI", page_icon="🏠", layout="wide", initial_sidebar_state="expanded")

st.markdown(
    """
    <style>
      .block-container {max-width: 1500px; padding-top: 1.4rem;}
      .hero {padding: 1.35rem 1.5rem; border-radius: 20px; background:linear-gradient(135deg,#111,#34302b);color:white;margin-bottom:1rem;}
      .hero h1 {margin:0;font-size:2.25rem}.hero p{margin:.4rem 0 0;opacity:.84}
      div[data-testid="stImage"] img {border-radius:14px;}
      .small-note{font-size:.88rem;opacity:.72}
    </style>
    <div class="hero"><h1>StudioRender AI</h1><p>Portfolio-standard interior re-rendering from a room photograph, with strict geometry preservation.</p></div>
    """,
    unsafe_allow_html=True,
)

for key, default in {
    "render_bytes": None,
    "saved_prompt": "",
    "saved_theme": "",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def get_server_api_key() -> str:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if key:
        return key
    try:
        return str(st.secrets.get("OPENAI_API_KEY", "")).strip()
    except Exception:
        return ""


def normalize_image(uploaded_file) -> Image.Image:
    image = ImageOps.exif_transpose(Image.open(uploaded_file)).convert("RGB")
    image.thumbnail((2048, 2048), Image.Resampling.LANCZOS)
    return image


def image_to_png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def demo_render(image: Image.Image, lighting: str) -> Image.Image:
    rendered = image.copy()
    if lighting == "Warm ambient":
        rendered = ImageEnhance.Color(rendered).enhance(1.12)
        rendered = ImageEnhance.Brightness(rendered).enhance(1.04)
    elif lighting == "Bright daylight":
        rendered = ImageEnhance.Brightness(rendered).enhance(1.10)
        rendered = ImageEnhance.Contrast(rendered).enhance(1.04)
    elif lighting == "Moody evening":
        rendered = ImageEnhance.Brightness(rendered).enhance(0.86)
        rendered = ImageEnhance.Contrast(rendered).enhance(1.14)
    return ImageEnhance.Sharpness(rendered).enhance(1.2).filter(ImageFilter.UnsharpMask(1.4, 100, 3))


def openai_render(image: Image.Image, prompt: str) -> Image.Image:
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("The openai package is not installed. Run: python -m pip install -r requirements.txt") from exc

    api_key = get_server_api_key()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing from the server environment or .streamlit/secrets.toml.")

    image_file = io.BytesIO(image_to_png_bytes(image))
    image_file.name = "room-reference.png"
    client = OpenAI(api_key=api_key)
    result = client.images.edit(
        model=os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-2"),
        image=image_file,
        prompt=prompt,
        size="1536x1024",
        quality=os.getenv("OPENAI_IMAGE_QUALITY", "high"),
        output_format="png",
    )
    encoded = result.data[0].b64_json
    if not encoded:
        raise RuntimeError("The image service returned no image data.")
    return Image.open(io.BytesIO(base64.b64decode(encoded))).convert("RGB")


with st.sidebar:
    st.header("Design brief")
    theme = st.selectbox("Interior theme", list(THEMES.keys()))
    room_type = st.selectbox("Room type", ["Auto-detect", "Living room", "Bedroom", "Kitchen", "Dining room", "Home office", "Bathroom", "Retail / hospitality"])
    quality_level = st.selectbox("Render standard", list(QUALITY_LEVELS.keys()), index=1)
    strength = st.slider("Redesign strength", 10, 100, 70, 5)
    lighting = st.selectbox("Lighting", ["Natural balanced", "Bright daylight", "Warm ambient", "Moody evening"])
    palette = st.selectbox("Colour palette", ["Theme default", "Warm neutrals", "Cool neutrals", "Earth tones", "Monochrome", "Soft pastels", "Bold accents"])
    preserve_layout = st.checkbox("Strictly preserve room geometry", value=True)

    st.subheader("Accuracy controls")
    camera_notes = st.text_area("Camera / perspective notes", placeholder="Keep the same camera angle and crop; correct verticals only.", height=75)
    keep_items = st.text_area("Items that must remain", placeholder="Existing sofa, window, ceiling fan, flooring...", height=80)
    remove_items = st.text_area("Items to remove or replace", placeholder="Remove clutter; replace TV console and curtains...", height=80)
    custom_notes = st.text_area("Additional design instructions", placeholder="Add fluted timber panels, avoid marble, use child-safe rounded furniture...", height=100)

    st.divider()
    engine = st.radio("Rendering engine", ["AI photorealistic render", "Demo preview"], help="Demo preview only enhances the uploaded photo and does not redesign it.")

left, right = st.columns([1, 1], gap="large")

with left:
    st.subheader("1. Upload room photograph")
    uploaded = st.file_uploader("JPG, JPEG, PNG or WEBP", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
    source_image: Optional[Image.Image] = None
    if uploaded:
        try:
            source_image = normalize_image(uploaded)
            st.image(source_image, caption="Original photograph", use_container_width=True)
        except Exception as exc:
            st.error(f"Could not read the uploaded image: {exc}")
    else:
        st.info("Use a clear image with visible walls, floor and ceiling. Straight-on photographs usually preserve geometry best.")

with right:
    st.subheader("2. Generate photorealistic concept")
    if source_image is not None:
        settings = RenderSettings(theme, room_type, strength, lighting, palette, custom_notes, preserve_layout, quality_level, camera_notes, keep_items, remove_items)
        prompt = build_render_prompt(**settings.__dict__)
        with st.expander("Review render brief"):
            st.code(prompt)

        if st.button("Render interior concept", type="primary", use_container_width=True):
            try:
                with st.spinner("Generating the photorealistic interior concept..."):
                    result = demo_render(source_image, lighting) if engine == "Demo preview" else openai_render(source_image, prompt)
                st.session_state.render_bytes = image_to_png_bytes(result)
                st.session_state.saved_prompt = prompt
                st.session_state.saved_theme = theme
            except Exception as exc:
                st.error(f"Rendering failed: {exc}")
    else:
        st.info("Upload a photograph to activate rendering.")

    if st.session_state.render_bytes:
        st.success(f"{st.session_state.saved_theme} concept generated.")
        st.image(st.session_state.render_bytes, caption="Photorealistic design concept", use_container_width=True)
        st.download_button("Download full render", data=st.session_state.render_bytes, file_name="studio_render_ai.png", mime="image/png", use_container_width=True)

st.divider()
st.markdown("<p class='small-note'>AI output is a design concept. Verify dimensions, materials, structure, services, regulations and buildability before client approval or construction.</p>", unsafe_allow_html=True)
