"""Builds a resume in the required ATS-friendly format (DOCX + PDF).

A *profile* dict is the single source of truth:
    name, email, phone, location, linkedin, github, summary (str),
    skills {category: [items]}, experience / projects [{heading, date, sub, bullets}],
    education [{heading, date, sub, bullets}], certifications [str], achievements [str]
Anything that could not be found is filled with a clearly marked [placeholder]
(shown in red italics) - the builder never invents facts about the candidate.
"""
from __future__ import annotations

import io
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from fpdf import FPDF

from resume_parser import BULLET_RE, DATE_RANGE_RE, find_skills
from skills_db import SECTION_TITLES, SKILL_CATEGORY
try:
    from resume_templates import get_template, hex_to_rgb
except ImportError:
    def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
        hex_str = hex_str.lstrip("#")
        if len(hex_str) == 6:
            return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))
        return (31, 56, 100)

    def get_template(tid):
        _FALLBACK_TPLS = {
            "sidebar_modern": {"name": "Modern Two-Column Sidebar", "accent_hex": "#0284C7", "accent_rgb": (2, 132, 199), "font_family_docx": "Arial", "font_family_pdf": "Helvetica", "header_layout": "sidebar", "rule_style": "thick", "bullet_style": "disc"},
            "classic_serif": {"name": "Classic Centered Serif", "accent_hex": "#1F3864", "accent_rgb": (31, 56, 100), "font_family_docx": "Georgia", "font_family_pdf": "Times", "header_layout": "center", "rule_style": "solid", "bullet_style": "disc"},
            "top_banner": {"name": "Modern Top Accent Banner", "accent_hex": "#15803D", "accent_rgb": (21, 128, 61), "font_family_docx": "Calibri", "font_family_pdf": "Helvetica", "header_layout": "top_banner", "rule_style": "pill", "bullet_style": "disc"},
            "executive_header": {"name": "Executive Dark Banner", "accent_hex": "#1E293B", "accent_rgb": (30, 41, 59), "font_family_docx": "Georgia", "font_family_pdf": "Helvetica", "header_layout": "dark_header", "rule_style": "double", "bullet_style": "square"},
        }
        return _FALLBACK_TPLS.get(tid, _FALLBACK_TPLS["sidebar_modern"])

NAVY = (31, 56, 100)
PH_RED = (192, 57, 43)


def PH(text: str) -> str:
    return f"[{text}]"


def is_ph(text: str) -> bool:
    return isinstance(text, str) and text.startswith("[") and text.endswith("]")


# --------------------------------------------------------------------------- text -> structure
def _split_date(text: str):
    m = DATE_RANGE_RE.search(text)
    if not m:
        return text.strip(), ""
    rest = (text[:m.start()] + " " + text[m.end():]).strip(" |,-–—()\t")
    return re.sub(r"\s{2,}", " ", rest), m.group(0).strip()


def lines_to_entries(lines, flat: bool = False):
    """Turn raw section lines into [{heading, date, sub, bullets}] entries."""
    entries, cur = [], None

    def new(heading="", bullets=None):
        nonlocal cur
        h, d = _split_date(heading) if heading else ("", "")
        cur = {"heading": h, "date": d, "sub": "", "bullets": list(bullets or [])}
        entries.append(cur)

    for raw in lines:
        line = (raw or "").strip()
        text = BULLET_RE.sub("", line).strip()
        if not text:
            continue
        if BULLET_RE.match(line):
            if cur is None:
                new()
            cur["bullets"].append(text)
            continue
        has_date = bool(DATE_RANGE_RE.search(text))
        short = len(text) <= 110
        if flat:
            if cur and re.match(r"(cgpa|gpa|percentage|marks|grade|board|score)\b", text, re.I):
                cur["sub"] = f"{cur['sub']} | {text}" if cur["sub"] else text
            else:
                new(text)
        elif cur is None:
            new(text) if short else new("", [text])
        elif cur["bullets"]:
            if short and (has_date or (len(text.split()) <= 12 and not text.endswith("."))):
                new(text)
            else:
                cur["bullets"].append(text)
        else:
            if short and not cur["sub"]:
                h, d = _split_date(text)
                if d and not cur["date"]:
                    cur["date"] = d
                cur["sub"] = h
            else:
                cur["bullets"].append(text)
    return [e for e in entries if e["heading"] or e["bullets"]]


def lines_to_list(lines):
    return [BULLET_RE.sub("", l).strip() for l in lines if BULLET_RE.sub("", l).strip()]


def skills_from_lines(lines, extra_text: str = ""):
    """Keep explicit 'Category: a, b' groups; auto-group the rest by known category."""
    grouped, loose = {}, []
    for line in lines:
        line = BULLET_RE.sub("", line).strip()
        if not line:
            continue
        if ":" in line and len(line.split(":", 1)[0]) <= 30:
            cat, rest = line.split(":", 1)
            items = [i.strip(" .") for i in re.split(r"[,|;•●▪]+", rest) if i.strip(" .")]
            if items:
                grouped.setdefault(cat.strip().title(), []).extend(items)
            continue
        loose += [i.strip(" .-") for i in re.split(r"[,|;•●▪]+|\s{2,}", line) if 1 < len(i.strip(" .-")) <= 40]
    present = {i.lower() for v in grouped.values() for i in v}
    auto = {}

    def put(item):
        canon = list(find_skills(item, fuzzy=False))
        name = canon[0] if canon else item
        if name.lower() in present or item.lower() in present:
            return
        present.add(name.lower())
        auto.setdefault(SKILL_CATEGORY.get(name, "Other"), []).append(name)

    for it in loose:
        put(it)
    for s in find_skills(extra_text, fuzzy=False):  # skills actually used in projects/experience
        put(s)
    for cat, items in auto.items():
        grouped.setdefault(cat, []).extend(items)
    return grouped


# --------------------------------------------------------------------------- profile builders
DEGREE_RE = re.compile(r"\b(MCA|BCA|B\.?\s?Tech|M\.?\s?Tech|B\.?E\.?|B\.?Sc|M\.?Sc|MBA|BBA|B\.?Com|M\.?Com|Ph\.?D)\b", re.I)


def build_profile(parsed: dict) -> dict:
    sec = parsed["sections"]
    has_skill_section = bool(sec.get("skills"))
    # Skills section present -> trust it. Otherwise (unstructured resume) take every skill found in the text.
    extra = "" if has_skill_section else re.sub(r"\S*(?:github|linkedin)\.com\S*", " ", parsed["raw_text"])
    education = lines_to_entries(sec.get("education", []), flat=True)
    if not education:
        m = DEGREE_RE.search(parsed["raw_text"])
        if m:  # degree is known, the rest is left for the candidate to fill
            education = [{"heading": m.group(1).upper().replace(" ", ""), "date": PH("Year - Year"),
                          "sub": PH("College / University, CGPA"), "bullets": []}]
    return finalize_profile({
        "name": parsed["name"], "email": parsed["email"], "phone": parsed["phone"],
        "linkedin": parsed["linkedin"], "github": parsed["github"], "location": "",
        "summary": " ".join(sec.get("summary", [])).strip(),
        "skills": skills_from_lines(sec.get("skills", []), extra),
        "experience": lines_to_entries(sec.get("experience", [])),
        "projects": lines_to_entries(sec.get("projects", [])),
        "education": education,
        "certifications": lines_to_list(sec.get("certifications", [])),
        "achievements": lines_to_list(sec.get("achievements", [])),
    })


def build_tailored_profile(parsed: dict, jd_skills: list[str]) -> tuple[dict, list[str], list[str], list[str]]:
    """Build a profile from parsed resume, retaining ONLY skills that match the Job Description.

    Returns:
        (tailored_profile, matched_skills, removed_skills, missing_jd_skills)
    """
    base_prof = build_profile(parsed)
    jd_skill_set = set(jd_skills)
    resume_skills = parsed.get("skills", [])

    matched_skills = [s for s in jd_skills if s in resume_skills]
    missing_jd_skills = [s for s in jd_skills if s not in resume_skills]
    removed_skills = [s for s in resume_skills if s not in jd_skill_set]

    matched_lower = {s.lower() for s in matched_skills}
    filtered_grouped = {}
    skills_accounted_for = set()

    for cat, items in base_prof.get("skills", {}).items():
        kept = []
        for it in items:
            it_clean = it.strip()
            if is_ph(it_clean):
                continue
            it_skills = find_skills(it_clean, fuzzy=False)
            is_match = any(sc in jd_skill_set for sc in it_skills) or (it_clean.lower() in matched_lower)
            if is_match:
                kept.append(it_clean)
                for sc in it_skills:
                    skills_accounted_for.add(sc.lower())
                skills_accounted_for.add(it_clean.lower())
        if kept:
            filtered_grouped[cat] = kept

    for s in matched_skills:
        if s.lower() not in skills_accounted_for:
            cat = SKILL_CATEGORY.get(s, "Matched Skills")
            filtered_grouped.setdefault(cat, []).append(s)
            skills_accounted_for.add(s.lower())

    tailored_prof = dict(base_prof)
    if filtered_grouped:
        tailored_prof["skills"] = filtered_grouped
    else:
        tailored_prof["skills"] = {
            "Relevant Skills": [PH("No matching skills found with this job description")]
        }

    return tailored_prof, matched_skills, removed_skills, missing_jd_skills


build_tailored_resume = build_tailored_profile




def profile_from_fields(f: dict) -> dict:
    """Profile from plain-text form fields (used by the 'Build Resume' tab)."""
    def lines(key):
        return [l for l in (f.get(key) or "").split("\n") if l.strip()]
    body = "" if (f.get("skills") or "").strip() else \
        (f.get("experience") or "") + "\n" + (f.get("projects") or "")
    langs = [x.strip() for x in re.split(r"[,;\n•]+", f.get("languages") or "") if x.strip()]
    return finalize_profile({
        "name": (f.get("name") or "").strip(),
        "headline": (f.get("headline") or "").strip(),
        "email": (f.get("email") or "").strip(),
        "phone": (f.get("phone") or "").strip(), "location": (f.get("location") or "").strip(),
        "linkedin": (f.get("linkedin") or "").strip(), "github": (f.get("github") or "").strip(),
        "summary": (f.get("summary") or "").strip(),
        "skills": skills_from_lines(lines("skills"), body),
        "experience": lines_to_entries(lines("experience")),
        "projects": lines_to_entries(lines("projects")),
        "education": lines_to_entries(lines("education"), flat=True),
        "certifications": lines_to_list(lines("certifications")),
        "languages": langs,
        "achievements": lines_to_list(lines("achievements")),
    })


def finalize_profile(p: dict) -> dict:
    """Fill every missing mandatory part with a visible placeholder."""
    p = dict(p)
    p["name"] = p.get("name") or PH("Your Full Name")
    p["email"] = p.get("email") or PH("your.email@example.com")
    p["phone"] = p.get("phone") or PH("10-digit mobile number")
    p["summary"] = p.get("summary") or PH(
        "Write 2-3 lines: who you are, your top skills and the role you want")
    if not p.get("skills"):
        p["skills"] = {"Technical Skills": [PH("Add skills grouped as Languages, Frameworks, Databases, Tools")]}
    if not p.get("education"):
        p["education"] = [{"heading": PH("Degree, College / University"), "date": PH("Year - Year"),
                           "sub": PH("CGPA / Percentage"), "bullets": []}]
    return p


# --------------------------------------------------------------------------- shared layout
def profile_to_blocks(p: dict, template_id: str = "sidebar_modern", section_order: str | None = None):
    is_word = (template_id == "word_ats_pro")
    if is_word:
        primary_contact = [x for x in (p.get("location"), p.get("phone"), p.get("email")) if x]
        links = []
        if p.get("github"):
            links.append(f"GitHub: {p['github']}")
        if p.get("linkedin"):
            links.append(f"LinkedIn: {p['linkedin']}")
        blocks = [("name", p["name"])]
        if p.get("headline"):
            blocks.append(("headline", p["headline"]))
        blocks.append(("contact", primary_contact))
        if links:
            blocks.append(("links", links))
    else:
        contact = [p["email"], p["phone"]] + [p.get(k) for k in ("location", "linkedin", "github") if p.get(k)]
        blocks = [("name", p["name"])]
        if p.get("headline"):
            blocks.append(("headline", p["headline"]))
        blocks.append(("contact", contact))

    blocks.extend([
        ("section", SECTION_TITLES["summary"]),
        ("para", p["summary"]),
        ("section", SECTION_TITLES["skills"]),
    ])
    for cat, items in p["skills"].items():
        blocks.append(("skill", cat, ", ".join(items)))

    if is_word or section_order == "skills_first":
        mid_order = ("projects", "experience", "education")
    else:
        mid_order = ("experience", "projects", "education")

    for key in mid_order:
        if p.get(key):
            title = "Projects" if (is_word and key == "projects") else ("Experience" if (is_word and key == "experience") else SECTION_TITLES[key])
            blocks.append(("section", title))
            for e in p[key]:
                blocks.append(("entry", e["heading"], e["date"], e["sub"]))
                blocks += [("bullet", b) for b in e["bullets"]]

    if p.get("languages"):
        if p.get("certifications") or p.get("languages"):
            blocks.append(("section", "Certifications & Languages"))
            if p.get("certifications"):
                blocks.append(("skill", "Certifications", "  •  ".join(p["certifications"])))
            if p.get("languages"):
                blocks.append(("skill", "Languages", "  •  ".join(p["languages"])))
    else:
        if p.get("certifications"):
            blocks.append(("section", SECTION_TITLES["certifications"]))
            blocks += [("bullet", t) for t in p["certifications"]]

    if p.get("achievements"):
        blocks.append(("section", SECTION_TITLES["achievements"]))
        blocks += [("bullet", t) for t in p["achievements"]]
    return blocks


def _resolve_design(tpl: dict, custom_color: str | None, design_opts: dict | None):
    """Merge template defaults with optional user design overrides."""
    opts = design_opts or {}
    accent_rgb = hex_to_rgb(custom_color) if custom_color and custom_color.startswith("#") else tpl.get("accent_rgb", NAVY)
    accent_hex = (custom_color if custom_color and custom_color.startswith("#") else tpl.get("accent_hex", "#1F3864")).replace("#", "")

    font_docx = tpl.get("font_family_docx", "Calibri")
    font_pdf = tpl.get("font_family_pdf", "Helvetica")
    ff_opt = (opts.get("font_family") or "").lower()
    if "times" in ff_opt:
        font_docx, font_pdf = "Times New Roman", "Times"
    elif "georgia" in ff_opt:
        font_docx, font_pdf = "Georgia", "Times"
    elif "calibri" in ff_opt:
        font_docx, font_pdf = "Calibri", "Helvetica"
    elif "arial" in ff_opt or "inter" in ff_opt:
        font_docx, font_pdf = "Arial", "Helvetica"
    elif "consolas" in ff_opt:
        font_docx, font_pdf = "Consolas", "Courier"

    scale_opt = (opts.get("font_scale") or "").lower()
    base_pt = 9.5 if ("compact" in scale_opt or tpl.get("id") in ("faang_minimal", "compact_fresher")) else (11.0 if "large" in scale_opt else 10.5)

    rule_style = tpl.get("rule_style", "solid")
    rule_opt = (opts.get("rule_style") or "").lower()
    if "double" in rule_opt:
        rule_style = "double"
    elif "thick" in rule_opt:
        rule_style = "thick"
    elif "pill" in rule_opt:
        rule_style = "pill"
    elif "minimal" in rule_opt:
        rule_style = "minimal"
    elif "solid" in rule_opt:
        rule_style = "solid"

    margin_opt = (opts.get("margin_scale") or "").lower()
    margin_mm = 12 if ("tight" in margin_opt or tpl.get("id") in ("faang_minimal", "compact_fresher")) else (20 if "spacious" in margin_opt else 16)
    return accent_rgb, accent_hex, font_docx, font_pdf, base_pt, rule_style, margin_mm


# --------------------------------------------------------------------------- DOCX
def _docx_run(par, text, bold=False, italic=False, size=None, color=None):
    r = par.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    if is_ph(text):
        r.italic, color = True, PH_RED
    if color:
        r.font.color.rgb = RGBColor(*color)
    return r


def _docx_rule(par, color_hex: str = "1F3864", sz: str = "8", val: str = "single"):
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    for k, v in (("val", val), ("sz", sz), ("space", "1"), ("color", color_hex)):
        bottom.set(qn(f"w:{k}"), v)
    pbdr.append(bottom)
    par._p.get_or_add_pPr().append(pbdr)


def build_resume_docx(profile: dict, path: str | None = None, template_id: str = "sidebar_modern",
                      custom_color: str | None = None, design_opts: dict | None = None) -> bytes:
    tpl = get_template(template_id)
    accent_rgb, accent_hex, font_name, _, base_pt, rule_style, margin_mm = _resolve_design(tpl, custom_color, design_opts)
    header_align = tpl.get("header_layout", "center")
    is_word = (template_id == "word_ats_pro")
    is_compact = template_id in ("faang_minimal", "compact_fresher")

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(margin_mm)
    sec.top_margin = sec.bottom_margin = Mm(max(11, margin_mm - 2))
    usable = Mm(210 - 2 * margin_mm)
    for style_name in ("Normal", "List Bullet"):
        st = doc.styles[style_name]
        st.font.name, st.font.size = font_name, Pt(base_pt)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), font_name)

    align_left = header_align in ("left", "sidebar", "top_banner", "dark_header", "soft_sidebar", "split")
    sep_token = "  •  " if is_word else "  |  "
    rule_sz = "12" if rule_style == "thick" else ("4" if rule_style in ("thin", "minimal") else "8")
    rule_val = "double" if rule_style == "double" else "single"

    blocks = profile_to_blocks(profile, template_id=template_id, section_order=tpl.get("section_order"))
    for idx, block in enumerate(blocks):
        kind = block[0]
        if kind == "name":
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT if align_left else WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_after = Pt(1)
            display_name = block[1].upper() if (is_word and not is_ph(block[1])) else block[1]
            _docx_run(par, display_name, bold=True, size=20 if not is_compact else 18, color=(15, 23, 42) if is_word else accent_rgb)
        elif kind == "headline":
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT if align_left else WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_after = Pt(2)
            _docx_run(par, block[1], bold=True, size=base_pt + 0.5, color=accent_rgb)
        elif kind in ("contact", "links"):
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT if align_left else WD_ALIGN_PARAGRAPH.CENTER
            has_more_header = (idx + 1 < len(blocks) and blocks[idx + 1][0] == "links")
            par.paragraph_format.space_after = Pt(1 if has_more_header else 4)
            for i, item in enumerate(block[1]):
                if i:
                    _docx_run(par, sep_token, size=base_pt - 0.5)
                _docx_run(par, item, size=base_pt - 0.5, color=(51, 65, 85) if is_word else None)
            if is_word and not has_more_header:
                _docx_rule(par, color_hex=accent_hex, sz="10")
        elif kind == "section":
            par = doc.add_paragraph()
            par.paragraph_format.space_before = Pt(5 if is_compact else 8)
            par.paragraph_format.space_after = Pt(2 if is_compact else 3)
            par.paragraph_format.keep_with_next = True
            _docx_run(par, block[1].upper(), bold=True, size=base_pt + 0.5, color=accent_rgb)
            if rule_style != "minimal":
                _docx_rule(par, color_hex=accent_hex, sz=rule_sz, val=rule_val)
        elif kind == "para":
            par = doc.add_paragraph()
            par.paragraph_format.space_after = Pt(2)
            _docx_run(par, block[1], size=base_pt)
        elif kind == "skill":
            par = doc.add_paragraph()
            par.paragraph_format.space_after = Pt(1)
            _docx_run(par, block[1] + ": ", bold=True, size=base_pt)
            _docx_run(par, block[2], size=base_pt)
        elif kind == "entry":
            par = doc.add_paragraph()
            par.paragraph_format.space_before, par.paragraph_format.space_after = Pt(3 if is_compact else 4), Pt(0)
            par.paragraph_format.keep_with_next = True
            par.paragraph_format.tab_stops.add_tab_stop(usable, WD_TAB_ALIGNMENT.RIGHT)
            _docx_run(par, block[1], bold=True, size=base_pt)
            if block[2]:
                _docx_run(par, "\t")
                _docx_run(par, block[2], italic=True, size=base_pt - 0.5, color=accent_rgb if "Live:" in block[2] else (75, 85, 99))
            if block[3]:
                sub = doc.add_paragraph()
                sub.paragraph_format.space_after = Pt(1)
                _docx_run(sub, block[3], italic=True, size=base_pt - 0.5, color=(80, 80, 80))
        elif kind == "bullet":
            par = doc.add_paragraph(style="List Bullet")
            par.paragraph_format.space_after = Pt(1)
            _docx_run(par, block[1], size=base_pt)
    buf = io.BytesIO()
    doc.save(buf)
    data = buf.getvalue()
    if path:
        with open(path, "wb") as fh:
            fh.write(data)
    return data


# --------------------------------------------------------------------------- PDF
_LATIN = {"–": "-", "—": "-", "•": "-", "’": "'", "‘": "'", "“": '"', "”": '"',
          "…": "...", " ": " ", "₹": "Rs.", "→": "->", "✓": "-", "▸": ">", "▪": "-", "●": "-"}


def _latin(s: str) -> str:
    for k, v in _LATIN.items():
        s = s.replace(k, v)
    return s.encode("latin-1", "replace").decode("latin-1")


def build_resume_pdf(profile: dict, path: str | None = None, template_id: str = "sidebar_modern",
                     custom_color: str | None = None, design_opts: dict | None = None) -> bytes:
    tpl = get_template(template_id)
    accent_rgb, _, _, font_fam, base_pt, rule_style, margin_mm = _resolve_design(tpl, custom_color, design_opts)
    header_layout = tpl.get("header_layout", "center")
    bullet_style = tpl.get("bullet_style", "disc")
    is_word = (template_id == "word_ats_pro")
    is_compact = template_id in ("faang_minimal", "compact_fresher")
    scale = base_pt / 10.5

    pdf = FPDF(unit="mm", format="A4")
    pdf.set_margins(margin_mm, max(10, margin_mm - 3), margin_mm)
    pdf.set_auto_page_break(True, max(10, margin_mm - 3))
    pdf.add_page()
    W = pdf.w - 2 * margin_mm

    def color_for(text, default=(0, 0, 0)):
        pdf.set_text_color(*(PH_RED if is_ph(text) else default))

    def font(style="", size=10, text=""):
        pdf.set_font(font_fam, ("I" if is_ph(text) and "I" not in style else "") + style, round(size * scale, 1))

    # 1. TWO-COLUMN SIDEBAR PDF LAYOUTS (dark sidebar_modern + light hybrid_slate)
    if template_id in ("sidebar_modern", "hybrid_slate"):
        is_soft = (template_id == "hybrid_slate")
        sidebar_w = 64
        if is_soft:
            tint = (
                min(255, int(accent_rgb[0] * 0.10 + 235)),
                min(255, int(accent_rgb[1] * 0.10 + 240)),
                min(255, int(accent_rgb[2] * 0.10 + 244)),
            )
            pdf.set_fill_color(*tint)
            pdf.rect(0, 0, sidebar_w, pdf.h, style="F")
            pdf.set_draw_color(*accent_rgb); pdf.set_line_width(0.6)
            pdf.line(sidebar_w, 0, sidebar_w, pdf.h)
            side_head_rgb = accent_rgb
            side_text_rgb = (30, 41, 59)
            side_muted_rgb = (71, 85, 105)
            side_rule_rgb = accent_rgb
        else:
            pdf.set_fill_color(*accent_rgb)
            pdf.rect(0, 0, sidebar_w, pdf.h, style="F")
            side_head_rgb = (255, 255, 255)
            side_text_rgb = (240, 245, 255)
            side_muted_rgb = (230, 240, 255)
            side_rule_rgb = (255, 255, 255)

        raw_name = profile.get("name", "Candidate")
        initials = "".join(w[0] for w in raw_name.split() if w and w[0].isalpha())[:2].upper() or "CV"
        if not is_soft:
            pdf.set_fill_color(255, 255, 255)
            pdf.ellipse(sidebar_w / 2 - 12, 13, 24, 24, style="F")
            pdf.set_fill_color(*accent_rgb)
            pdf.ellipse(sidebar_w / 2 - 11, 14, 22, 22, style="F")
            pdf.set_font(font_fam, "B", 12); pdf.set_text_color(255, 255, 255)
            pdf.set_xy(sidebar_w / 2 - 11, 21)
            pdf.cell(22, 8, initials, align="C")
            pdf.set_xy(6, 41)
        else:
            pdf.set_xy(6, 14)

        pdf.set_font(font_fam, "B", 13.5); pdf.set_text_color(*(side_head_rgb if is_soft else (255, 255, 255)))
        pdf.multi_cell(sidebar_w - 12, 5.5, _latin(raw_name), align="L" if is_soft else "C")

        sub_label = profile.get("headline") or "Professional Resume"
        pdf.set_font(font_fam, "I", 8.2); pdf.set_text_color(*side_muted_rgb)
        pdf.set_x(6)
        pdf.multi_cell(sidebar_w - 12, 4.2, _latin(sub_label), align="L" if is_soft else "C")
        pdf.ln(3)

        pdf.set_x(6)
        pdf.set_font(font_fam, "B", 9.5); pdf.set_text_color(*side_head_rgb)
        pdf.cell(sidebar_w - 12, 5, "CONTACT", new_x="LMARGIN", new_y="NEXT", align="L")
        pdf.set_draw_color(*side_rule_rgb); pdf.set_line_width(0.3)
        pdf.line(6, pdf.get_y(), sidebar_w - 6, pdf.get_y())
        pdf.ln(2)

        contacts = [profile.get("email"), profile.get("phone"), profile.get("location")]
        contacts += [profile.get(k) for k in ("linkedin", "github") if profile.get(k)]
        pdf.set_font(font_fam, "", 7.5); pdf.set_text_color(*side_text_rgb)
        for c in [i for i in contacts if i]:
            pdf.set_x(6)
            pdf.multi_cell(sidebar_w - 12, 4, f"- {_latin(c)}", align="L")
        pdf.ln(3)

        if profile.get("skills"):
            pdf.set_x(6)
            pdf.set_font(font_fam, "B", 9.5); pdf.set_text_color(*side_head_rgb)
            pdf.cell(sidebar_w - 12, 5, "SKILLS", new_x="LMARGIN", new_y="NEXT", align="L")
            pdf.line(6, pdf.get_y(), sidebar_w - 6, pdf.get_y())
            pdf.ln(2)

            for cat, items in profile["skills"].items():
                pdf.set_x(6)
                pdf.set_font(font_fam, "B", 8); pdf.set_text_color(*side_head_rgb)
                pdf.multi_cell(sidebar_w - 12, 4, _latin(cat), align="L")
                pdf.set_font(font_fam, "", 7.5); pdf.set_text_color(*side_text_rgb)
                for it in items[:8]:
                    pdf.set_x(8)
                    pdf.multi_cell(sidebar_w - 14, 3.8, _latin(f"- {it}"), align="L")
                pdf.ln(1)

        if profile.get("languages"):
            pdf.set_x(6)
            pdf.set_font(font_fam, "B", 9.5); pdf.set_text_color(*side_head_rgb)
            pdf.cell(sidebar_w - 12, 5, "LANGUAGES", new_x="LMARGIN", new_y="NEXT", align="L")
            pdf.line(6, pdf.get_y(), sidebar_w - 6, pdf.get_y())
            pdf.ln(2)
            pdf.set_font(font_fam, "", 7.5); pdf.set_text_color(*side_text_rgb)
            for lg in profile["languages"]:
                pdf.set_x(8)
                pdf.multi_cell(sidebar_w - 14, 3.8, _latin(f"- {lg}"), align="L")

        body_x = 72
        body_w = pdf.w - body_x - 14
        pdf.set_xy(body_x, 14)

        def _body_sec(title):
            pdf.set_x(body_x)
            pdf.set_font(font_fam, "B", 10.5); pdf.set_text_color(*accent_rgb)
            pdf.cell(body_w, 5.5, title, new_x="LMARGIN", new_y="NEXT")
            pdf.set_draw_color(*accent_rgb); pdf.set_line_width(0.4)
            pdf.line(body_x, pdf.get_y(), body_x + body_w, pdf.get_y())
            pdf.ln(1.8)

        def _body_entries(entries):
            for e in entries:
                pdf.set_x(body_x)
                pdf.set_font(font_fam, "B", 9.5); pdf.set_text_color(15, 23, 42)
                h_text = _latin(e.get("heading", ""))
                d_text = _latin(e.get("date", ""))
                date_w = min(36, pdf.get_string_width(d_text) + 3) if d_text else 0
                if pdf.get_string_width(h_text) <= body_w - date_w - 2:
                    pdf.cell(body_w - date_w, 4.5, h_text)
                    if d_text:
                        pdf.set_font(font_fam, "I", 8.5); pdf.set_text_color(100, 116, 139)
                        pdf.cell(date_w, 4.5, d_text, align="R", new_x="LMARGIN", new_y="NEXT")
                    else:
                        pdf.ln(4.5)
                else:
                    pdf.multi_cell(body_w, 4.5, h_text)
                    if d_text:
                        pdf.set_x(body_x)
                        pdf.set_font(font_fam, "I", 8.5); pdf.set_text_color(100, 116, 139)
                        pdf.cell(body_w, 4, d_text, new_x="LMARGIN", new_y="NEXT")
                if e.get("sub"):
                    pdf.set_x(body_x)
                    pdf.set_font(font_fam, "I", 8.5); pdf.set_text_color(71, 85, 105)
                    pdf.multi_cell(body_w, 4, _latin(e["sub"]))
                pdf.set_font(font_fam, "", 8.8); pdf.set_text_color(40, 40, 40)
                for b in e.get("bullets", []):
                    pdf.set_x(body_x + 3)
                    pdf.multi_cell(body_w - 3, 4, _latin(f"- {b}"))
                pdf.ln(1.8)

        if profile.get("summary"):
            _body_sec("PROFESSIONAL SUMMARY")
            pdf.set_x(body_x)
            pdf.set_font(font_fam, "", 9); pdf.set_text_color(40, 40, 40)
            pdf.multi_cell(body_w, 4.4, _latin(profile["summary"]))
            pdf.ln(2.5)
        if profile.get("experience"):
            _body_sec("WORK HISTORY")
            _body_entries(profile["experience"])
        if profile.get("projects"):
            _body_sec("PROJECTS")
            _body_entries(profile["projects"])
        if profile.get("education"):
            _body_sec("EDUCATION")
            _body_entries(profile["education"])
        for list_key, list_title in (("certifications", "CERTIFICATIONS"), ("achievements", "ACHIEVEMENTS")):
            if profile.get(list_key):
                _body_sec(list_title)
                pdf.set_font(font_fam, "", 8.8); pdf.set_text_color(40, 40, 40)
                for item in profile[list_key]:
                    pdf.set_x(body_x + 3)
                    pdf.multi_cell(body_w - 3, 4, _latin(f"- {item}"))
                pdf.ln(1.5)

        data = bytes(pdf.output())
        if path:
            with open(path, "wb") as fh:
                fh.write(data)
        return data

    # 2. TOP BANNER / EXECUTIVE HEADER / WORD ATS / STANDARD / SERIF TEMPLATES
    has_banner = template_id in ("top_banner", "executive_header")
    if template_id == "top_banner":
        pdf.set_fill_color(*accent_rgb)
        pdf.rect(0, 0, pdf.w, 36, style="F")
        pdf.set_xy(margin_mm, 7)
        pdf.set_font(font_fam, "B", 18); pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 7, _latin(profile.get("name", "Candidate")), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font_fam, "I", 9); pdf.set_text_color(240, 248, 255)
        pdf.cell(0, 5, _latin(profile.get("headline") or "Professional Resume"), new_x="LMARGIN", new_y="NEXT")
        contacts = [profile.get("email"), profile.get("phone"), profile.get("location")]
        contacts += [profile.get(k) for k in ("linkedin", "github") if profile.get(k)]
        contact_line = "   |   ".join([_latin(c) for c in contacts if c])
        pdf.set_font(font_fam, "", 8.5); pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 5, contact_line, new_x="LMARGIN", new_y="NEXT")
        pdf.set_xy(margin_mm, 40)
    elif template_id == "executive_header":
        pdf.set_fill_color(30, 41, 59)
        pdf.rect(0, 0, pdf.w, 36, style="F")
        pdf.set_xy(margin_mm, 7)
        pdf.set_font(font_fam, "B", 18); pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 7, _latin(profile.get("name", "Candidate")), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font_fam, "I", 9); pdf.set_text_color(203, 213, 225)
        pdf.cell(0, 5, _latin(profile.get("headline") or "Executive Profile"), new_x="LMARGIN", new_y="NEXT")
        contacts = [profile.get("email"), profile.get("phone"), profile.get("location")]
        contacts += [profile.get(k) for k in ("linkedin", "github") if profile.get(k)]
        contact_line = "   |   ".join([_latin(c) for c in contacts if c])
        pdf.set_font(font_fam, "", 8.5); pdf.set_text_color(241, 245, 249)
        pdf.cell(0, 5, contact_line, new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(*accent_rgb); pdf.set_line_width(0.8)
        pdf.line(0, 36, pdf.w, 36)
        pdf.set_xy(margin_mm, 40)

    align_left = header_layout in ("left", "dark_header", "split")
    sep = "  -  " if is_word else "   |   "
    blocks = profile_to_blocks(profile, template_id=template_id, section_order=tpl.get("section_order"))

    for idx, block in enumerate(blocks):
        kind = block[0]
        if kind == "name":
            if has_banner:
                continue
            display_name = block[1].upper() if (is_word and not is_ph(block[1])) else block[1]
            font("B", 18 if is_compact else 20, block[1])
            color_for(block[1], (15, 23, 42) if is_word else accent_rgb)
            pdf.cell(0, 8.5, _latin(display_name), align="L" if align_left else "C", new_x="LMARGIN", new_y="NEXT")
        elif kind == "headline":
            if has_banner:
                continue
            font("B", 10.5, block[1]); color_for(block[1], accent_rgb)
            pdf.cell(0, 5, _latin(block[1]), align="L" if align_left else "C", new_x="LMARGIN", new_y="NEXT")
        elif kind in ("contact", "links"):
            if has_banner:
                continue
            items = [_latin(i) for i in block[1]]
            font("", 9.2)
            has_more_header = (idx + 1 < len(blocks) and blocks[idx + 1][0] == "links")
            if align_left:
                pdf.set_x(pdf.l_margin)
            else:
                total = sum(pdf.get_string_width(i) for i in items) + pdf.get_string_width(sep) * max(0, len(items) - 1)
                pdf.set_x(max(pdf.l_margin, (pdf.w - total) / 2))
            for n, item in enumerate(items):
                if n:
                    pdf.set_text_color(90, 90, 90); font("", 9.2); pdf.write(4.5, sep)
                font("", 9.2, item); color_for(item, accent_rgb if kind == "links" else (40, 40, 40)); pdf.write(4.5, item)
            pdf.ln(4.8 if has_more_header else 5.5)
            if is_word and not has_more_header:
                y = pdf.get_y()
                pdf.set_draw_color(*accent_rgb); pdf.set_line_width(0.55)
                pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
                pdf.ln(1.5)
        elif kind == "section":
            pdf.ln(1.8 if is_compact else 2.5)
            font("B", 10.5 if is_compact else 11); pdf.set_text_color(*accent_rgb)
            pdf.cell(0, 5.5, _latin(block[1].upper()), new_x="LMARGIN", new_y="NEXT")
            y = pdf.get_y()
            pdf.set_draw_color(*accent_rgb)
            if rule_style == "thick":
                pdf.set_line_width(0.7)
                pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
            elif rule_style in ("thin", "minimal"):
                if rule_style == "minimal":
                    pdf.set_draw_color(220, 226, 235)
                pdf.set_line_width(0.22)
                pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
            elif rule_style == "double":
                pdf.set_line_width(0.3)
                pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
                pdf.line(pdf.l_margin, y + 0.7, pdf.w - pdf.r_margin, y + 0.7)
                pdf.ln(0.8)
            else:
                pdf.set_line_width(0.35)
                pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
            pdf.ln(1.2 if is_compact else 1.5)
        elif kind == "para":
            font("", 9.8, block[1]); color_for(block[1])
            pdf.multi_cell(0, 4.6 if is_compact else 5, _latin(block[1]), new_x="LMARGIN", new_y="NEXT")
        elif kind == "skill":
            font("B", 9.8); pdf.set_text_color(0, 0, 0)
            label = _latin(block[1]) + ": "
            lw = pdf.get_string_width(label) + 0.5
            y0 = pdf.get_y()
            pdf.cell(lw, 4.8, label)
            font("", 9.8, block[2]); color_for(block[2])
            pdf.multi_cell(W - lw, 4.8, _latin(block[2]), new_x="LMARGIN", new_y="NEXT")
            if pdf.get_y() == y0:
                pdf.ln(4.8)
        elif kind == "entry":
            _, heading, date, sub = block
            pdf.ln(0.8 if is_compact else 1.2)
            font("B", 10.2, heading); color_for(heading)
            date_w = 0
            if date:
                font("I", 9.2, date); date_w = pdf.get_string_width(_latin(date)) + 2
            font("B", 10.2, heading)
            if pdf.get_string_width(_latin(heading)) <= W - date_w - 2:
                pdf.cell(W - date_w, 5.2, _latin(heading), new_x="RIGHT", new_y="TOP")
                if date:
                    font("I", 9.2, date); color_for(date, accent_rgb if "Live:" in date else (60, 60, 60))
                    pdf.cell(date_w, 5.2, _latin(date), align="R", new_x="LMARGIN", new_y="NEXT")
                else:
                    pdf.ln(5.2)
            else:
                pdf.multi_cell(0, 5.2, _latin(heading), new_x="LMARGIN", new_y="NEXT")
                if date:
                    font("I", 9.2, date); color_for(date, accent_rgb if "Live:" in date else (60, 60, 60))
                    pdf.cell(0, 4.8, _latin(date), new_x="LMARGIN", new_y="NEXT")
            if sub:
                font("I", 9.2, sub); color_for(sub, (80, 80, 80))
                pdf.multi_cell(0, 4.5, _latin(sub), new_x="LMARGIN", new_y="NEXT")
        elif kind == "bullet":
            font("", 9.8, block[1]); color_for(block[1])
            if pdf.get_y() > pdf.h - 20:
                pdf.add_page()
            x0, y0 = pdf.l_margin, pdf.get_y()
            bullet_fill = PH_RED if is_ph(block[1]) else (40, 40, 40)
            pdf.set_fill_color(*bullet_fill)
            if bullet_style == "square":
                pdf.rect(x0 + 2.2, y0 + 1.9, 1.2, 1.2, style="F")
            elif bullet_style == "dash":
                pdf.set_text_color(*bullet_fill)
                font("B", 9.5)
                pdf.text(x0 + 2, y0 + 3.8, "-")
            else:
                pdf.ellipse(x0 + 2.2, y0 + 1.9, 1.2, 1.2, style="F")
            pdf.set_x(x0 + 6)
            font("", 9.8, block[1]); color_for(block[1])
            pdf.multi_cell(W - 6, 4.5 if is_compact else 4.8, _latin(block[1]), new_x="LMARGIN", new_y="NEXT")

    data = bytes(pdf.output())
    if path:
        with open(path, "wb") as fh:
            fh.write(data)
    return data
