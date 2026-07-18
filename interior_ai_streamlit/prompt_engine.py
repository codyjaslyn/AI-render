from __future__ import annotations

THEMES = {
    "Modern Luxury": "refined contemporary luxury, tailored furniture, book-matched stone, warm timber veneer, subtle brushed metal, integrated joinery and layered architectural lighting",
    "Japandi": "Japanese and Scandinavian calm, pale oak, limewash plaster, natural linen, low-profile furniture, restrained decoration and warm minimalism",
    "Scandinavian": "bright Nordic interior, light oak, soft wool and linen textiles, simple functional furniture, airy neutral palette and natural daylight",
    "Minimalist": "quiet high-end minimalism, uncluttered surfaces, crisp shadow gaps, hidden storage, carefully spaced furniture and a restrained material palette",
    "Contemporary": "current premium residential design, clean forms, layered tactile textures, sculptural furniture and balanced neutral colours",
    "Industrial": "refined industrial interior, concrete or brick accents, blackened metal, aged timber, practical detailing and statement lighting",
    "Mid-Century Modern": "authentic mid-century forms, warm walnut, tapered legs, sculptural vintage-inspired lighting and controlled graphic accents",
    "Wabi-Sabi": "earthy wabi-sabi atmosphere, imperfect natural plaster, aged timber, handmade ceramics, muted organic colours and quiet simplicity",
    "Coastal": "sophisticated coastal interior, sun-washed neutrals, light timber, linen, woven texture, subtle blue accents and relaxed airy styling",
    "Art Deco": "elegant art deco influence, geometric detailing, rich upholstery, polished metals, dark timber and glamorous but controlled composition",
    "Bohemian": "curated sophisticated bohemian interior, layered textiles, natural fibres, artisan objects, plants and warm earthy colour",
    "Classic Contemporary": "timeless contemporary classic, elegant wall mouldings, refined proportions, modern upholstery, soft neutrals and understated luxury",
}

QUALITY_LEVELS = {
    "Concept": "fast concept-quality visualization with convincing materials and lighting",
    "Professional": "professional architectural visualization with refined materials, styling and photographic realism",
    "Portfolio": "portfolio-grade luxury interior photography with meticulous material detail, lighting, styling and post-production restraint",
}


def build_render_prompt(
    theme: str,
    room_type: str,
    strength: int,
    lighting: str,
    palette: str,
    custom_notes: str,
    preserve_layout: bool,
    quality_level: str = "Professional",
    camera_notes: str = "",
    keep_items: str = "",
    remove_items: str = "",
) -> str:
    strength_text = (
        "Make subtle finish, lighting and styling updates. Retain most existing furniture and recognizable details."
        if strength < 40
        else "Redesign finishes, lighting, joinery and key furniture while keeping the room clearly recognizable."
        if strength < 75
        else "Perform a comprehensive interior redesign while respecting every photographed architectural boundary."
    )

    preservation = (
        "Treat the source photograph as a strict geometry and camera constraint. Preserve the exact camera position, lens perspective, vanishing points, room proportions, floor level, ceiling profile, walls, columns, beams, doors, windows, openings and all fixed architectural boundaries. Do not add, remove, widen, narrow or relocate any opening. A closed wall must remain closed."
        if preserve_layout
        else "Keep the room spatially believable and preserve the main perspective, while allowing minor architectural refinement."
    )

    room_instruction = "Infer the room type only from visible evidence." if room_type == "Auto-detect" else f"Treat the space as a {room_type.lower()}."
    palette_instruction = "Use the theme's natural coordinated colour palette." if palette == "Theme default" else f"Use a sophisticated {palette.lower()} colour palette."
    notes = custom_notes.strip() or "No additional client requirements."
    camera = camera_notes.strip() or "Preserve the uploaded photograph's exact viewpoint and framing."
    retained = keep_items.strip() or "Retain all fixed architectural elements; other retained items are not specified."
    removed = remove_items.strip() or "No specific removal request."

    return f"""
Edit the uploaded room photograph into ONE finished, highly photorealistic interior-design visualization.

DESIGN BRIEF
- Theme: {theme} — {THEMES[theme]}.
- Room: {room_instruction}
- Redesign intensity: {strength}%.
- Scope: {strength_text}
- Colour direction: {palette_instruction}
- Lighting direction: {lighting.lower()}.
- Output standard: {QUALITY_LEVELS[quality_level]}.
- Camera instruction: {camera}
- Items that must remain: {retained}
- Items to remove or replace: {removed}
- Additional requirements: {notes}

NON-NEGOTIABLE ARCHITECTURAL RULES
- {preservation}
- Preserve the original crop, viewpoint, horizon, vertical alignment and perspective distortion.
- Keep the same visible room volume and circulation paths.
- Never invent extra rooms, corridors, doorways, arches, niches, windows, balconies or structural elements.
- Do not change the position or proportions of visible fixed services unless explicitly requested.
- Adapt furniture and styling to the architecture; never alter the architecture to improve composition.

PHOTOREALISM STANDARD
- Make the result look like a real completed interior photographed by a professional architectural photographer.
- Use physically plausible daylight and artificial light sources, realistic global illumination, soft contact shadows, natural exposure and controlled highlights.
- Materials must have believable scale, seams, joints, edge details, grain direction, roughness, reflectivity, thickness and construction logic.
- Furniture must have correct anatomy, scale and clearances. Keep legs, cushions, handles and edges coherent and undistorted.
- Maintain realistic reflections in glass, polished stone and metal without mirror-like artifacts.
- Use refined styling with a few purposeful accessories; avoid clutter and random decorative objects.
- Preserve crisp architectural verticals and natural photographic depth. Avoid an exaggerated wide-angle or miniature look.
- No people, text, logos, labels, watermarks, duplicated objects, floating furniture, warped geometry, melted details, surreal forms or impossible lighting.

FINAL SELF-CHECK BEFORE OUTPUT
1. Compare every visible wall, door, window and opening against the source photo.
2. Remove any architectural element not proven by the source.
3. Confirm furniture scale, circulation, material realism and shadow contact.
4. Confirm the image reads as a photograph, not a collage, sketch, mood board or unfinished CGI.

Return only the final photorealistic interior image from the same viewpoint.
""".strip()
