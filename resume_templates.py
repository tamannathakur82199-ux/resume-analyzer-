"""Resume Templates Engine for Parakh AI.

Provides professional, ATS-optimized resume templates with:
- Visual styling rules (colors, fonts, header layouts, borders, bullet styles)
- Full realistic dummy profiles for each persona (including Saanvi Patel from the Studio preview)
- Helpers to convert profiles to form fields and render live interactive HTML previews
- Thumbnail card generator matching the modern Studio design
"""
from __future__ import annotations

import re

# ---------------------------------------------------------------------------
# COLOR PALETTE (MATCHING SCREENSHOT COLOR SWATCH BAR)
# ---------------------------------------------------------------------------
COLOR_PALETTE = [
    {"id": "rainbow", "name": "Default Theme", "hex": "#0284C7", "is_rainbow": True, "title": "Rainbow Palette"},
    {"id": "charcoal", "name": "Charcoal Slate", "hex": "#52525B", "rgb": (82, 82, 91), "title": "Charcoal"},
    {"id": "navy", "name": "Deep Royal Navy", "hex": "#1E3A8A", "rgb": (30, 58, 138), "title": "Royal Navy"},
    {"id": "purple", "name": "Royal Violet", "hex": "#7C3AED", "rgb": (124, 58, 237), "title": "Purple"},
    {"id": "blue", "name": "Cerulean Blue", "hex": "#0284C7", "rgb": (2, 132, 199), "title": "Cerulean Blue"},
    {"id": "teal", "name": "Emerald Teal", "hex": "#0D9488", "rgb": (13, 148, 136), "title": "Teal"},
    {"id": "green", "name": "Forest Green", "hex": "#15803D", "rgb": (21, 128, 61), "title": "Forest Green"},
    {"id": "rust", "name": "Brick Crimson", "hex": "#991B1B", "rgb": (153, 27, 27), "title": "Rust / Red"},
    {"id": "coral", "name": "Sunset Coral", "hex": "#FB923C", "rgb": (251, 146, 60), "title": "Coral / Peach"},
    {"id": "yellow", "name": "Amber Gold", "hex": "#F59E0B", "rgb": (245, 158, 11), "title": "Golden Yellow"},
    {"id": "monochrome", "name": "Minimalist Black", "hex": "#18181B", "rgb": (24, 24, 27), "is_mono": True, "title": "No Color / Monochrome"},
]


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    """Convert hex string (e.g. #0284C7) to RGB tuple."""
    hex_str = hex_str.lstrip("#")
    if len(hex_str) == 6:
        return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))
    return (31, 56, 100)


# ---------------------------------------------------------------------------
# TEMPLATE DEFINITIONS & METADATA
# ---------------------------------------------------------------------------
RESUME_TEMPLATES = {
    # 1. TOP-LEFT FROM USER SCREENSHOT
    "sidebar_modern": {
        "id": "sidebar_modern",
        "name": "Modern Two-Column Sidebar",
        "badge": "Studio Favorite",
        "category": "Modern / Two-Column",
        "icon": "📄",
        "accent_hex": "#0284C7",
        "secondary_hex": "#1E3A8A",
        "accent_rgb": (2, 132, 199),
        "secondary_rgb": (30, 58, 138),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Arial",
        "font_family_css": "'Inter', 'Segoe UI', sans-serif",
        "header_layout": "sidebar",
        "rule_style": "thick",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "Two-column design featuring a prominent left-hand sidebar with photo silhouette, contact info, and skills, paired with clean timeline content on the right.",
    },
    # 2. TOP-RIGHT FROM USER SCREENSHOT
    "classic_serif": {
        "id": "classic_serif",
        "name": "Classic Centered Serif",
        "badge": "100% ATS Scannable",
        "category": "Traditional / ATS",
        "icon": "🏛️",
        "accent_hex": "#1F3864",
        "secondary_hex": "#334155",
        "accent_rgb": (31, 56, 100),
        "secondary_rgb": (51, 65, 85),
        "font_family_pdf": "Times",
        "font_family_docx": "Georgia",
        "font_family_css": "'Times New Roman', 'Georgia', serif",
        "header_layout": "center",
        "rule_style": "solid",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "Timeless centered serif header with crisp horizontal rules, dual-column skill bullets, and structured career timeline. Highest scannability across enterprise ATS.",
    },
    # 3. BOTTOM-LEFT FROM USER SCREENSHOT
    "top_banner": {
        "id": "top_banner",
        "name": "Modern Top Accent Banner",
        "badge": "Visual Impact",
        "category": "Contemporary / Banner",
        "icon": "🎨",
        "accent_hex": "#15803D",
        "secondary_hex": "#14532D",
        "accent_rgb": (21, 128, 61),
        "secondary_rgb": (20, 83, 45),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Calibri",
        "font_family_css": "'Inter', 'Calibri', sans-serif",
        "header_layout": "top_banner",
        "rule_style": "pill",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "Full-width colored banner across the top highlighting candidate name and profile photo, with dual-subcolumn layout below for contact, education, and career history.",
    },
    # 4. BOTTOM-RIGHT FROM USER SCREENSHOT
    "executive_header": {
        "id": "executive_header",
        "name": "Executive Dark Banner",
        "badge": "Executive Suite",
        "category": "Management / Executive",
        "icon": "👑",
        "accent_hex": "#1E293B",
        "secondary_hex": "#F59E0B",
        "accent_rgb": (30, 41, 59),
        "secondary_rgb": (245, 158, 11),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Georgia",
        "font_family_css": "'Georgia', 'Inter', sans-serif",
        "header_layout": "dark_header",
        "rule_style": "double",
        "bullet_style": "square",
        "bullet_char": "▪",
        "description": "Distinguished dark charcoal header with gold accent divider line, prominent candidate credentials, and diamond-bulleted achievement sections.",
    },
    # 5. MODERN TECH & CLOUD
    "modern_tech": {
        "id": "modern_tech",
        "name": "Modern Tech & Cloud",
        "badge": "Devs & Cloud",
        "category": "Engineering & IT",
        "icon": "⚡",
        "accent_hex": "#0284C7",
        "secondary_hex": "#334155",
        "accent_rgb": (2, 132, 199),
        "secondary_rgb": (51, 65, 85),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Arial",
        "font_family_css": "'Arial', 'Inter', sans-serif",
        "header_layout": "left",
        "rule_style": "thick",
        "bullet_style": "arrow",
        "bullet_char": "▸",
        "description": "Engineered for Software, DevOps, and Cloud specialists. High-density technical skill grouping, GitHub links, and scalable impact bullets.",
    },
    # 6. CREATIVE DESIGNER
    "creative_designer": {
        "id": "creative_designer",
        "name": "Creative Studio & UI/UX",
        "badge": "Designers & Portfolio",
        "category": "Design & Creative",
        "icon": "🖌️",
        "accent_hex": "#7C3AED",
        "secondary_hex": "#4C1D95",
        "accent_rgb": (124, 58, 237),
        "secondary_rgb": (76, 29, 149),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Calibri",
        "font_family_css": "'Inter', 'Segoe UI', sans-serif",
        "header_layout": "left",
        "rule_style": "pill",
        "bullet_style": "circle",
        "bullet_char": "●",
        "description": "Vibrant violet and creative aesthetic crafted for UI/UX Designers, Product Thinkers, and Brand Marketers with problem-solution narratives.",
    },
    # 7. IVY ACADEMIC & RESEARCH
    "ivy_academic": {
        "id": "ivy_academic",
        "name": "Ivy Academic & Research",
        "badge": "PhD, Papers & Grants",
        "category": "Academia & Research",
        "icon": "🎓",
        "accent_hex": "#881337",
        "secondary_hex": "#4C0519",
        "accent_rgb": (136, 19, 55),
        "secondary_rgb": (76, 5, 25),
        "font_family_pdf": "Times",
        "font_family_docx": "Georgia",
        "font_family_css": "'Times New Roman', 'Georgia', serif",
        "header_layout": "center",
        "rule_style": "solid",
        "bullet_style": "dash",
        "bullet_char": "-",
        "description": "Collegiate serif typography prioritizing Education, Peer-reviewed Publications, Research Fellowships, and Grant awards.",
    },
    # 8. EMERALD FINANCE & CONSULTING
    "emerald_finance": {
        "id": "emerald_finance",
        "name": "Emerald Professional (Finance)",
        "badge": "Banking & Advisory",
        "category": "Finance & Consulting",
        "icon": "📈",
        "accent_hex": "#065F46",
        "secondary_hex": "#047857",
        "accent_rgb": (6, 95, 70),
        "secondary_rgb": (4, 120, 87),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Calibri",
        "font_family_css": "'Calibri', sans-serif",
        "header_layout": "center",
        "rule_style": "solid",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "High-rigor structure for Investment Banking, Management Consulting, Big 4 auditing, and Quantitative Risk Analytics.",
    },
    # 9. COMPACT FRESHER (1-PAGE)
    "compact_fresher": {
        "id": "compact_fresher",
        "name": "Compact 1-Page (Fresher)",
        "badge": "Guaranteed 1-Page",
        "category": "Students & Entry-Level",
        "icon": "🌱",
        "accent_hex": "#0D9488",
        "secondary_hex": "#115E59",
        "accent_rgb": (13, 148, 136),
        "secondary_rgb": (17, 94, 89),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Arial",
        "font_family_css": "'Arial', sans-serif",
        "header_layout": "center",
        "rule_style": "minimal",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "Space-optimized layout with tight vertical rhythm, zero wasted margin, and high visibility for Academic Projects, Degrees & Coursework.",
    },
    # 10. DATA SCIENCE & AI
    "data_science_ai": {
        "id": "data_science_ai",
        "name": "Data Science & AI Specialist",
        "badge": "ML, LLMs & Analytics",
        "category": "AI, ML & Big Data",
        "icon": "🤖",
        "accent_hex": "#2563EB",
        "secondary_hex": "#1E1B4B",
        "accent_rgb": (37, 99, 235),
        "secondary_rgb": (30, 27, 75),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Consolas",
        "font_family_css": "'Inter', 'Consolas', monospace",
        "header_layout": "left",
        "rule_style": "thick",
        "bullet_style": "arrow",
        "bullet_char": "▸",
        "description": "Tech-forward format with dedicated sections for Frameworks, LLM/ML Models Deployed, Kaggle achievements, and Benchmark Scores.",
    },
    # 11. STARTUP PRODUCT & GROWTH
    "startup_growth": {
        "id": "startup_growth",
        "name": "Startup Product & Growth",
        "badge": "0-to-1 & Scale",
        "category": "Product & Growth",
        "icon": "🚀",
        "accent_hex": "#EA580C",
        "secondary_hex": "#9A3412",
        "accent_rgb": (234, 88, 12),
        "secondary_rgb": (154, 52, 18),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Calibri",
        "font_family_css": "'Inter', sans-serif",
        "header_layout": "left",
        "rule_style": "pill",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "Action-oriented layout highlighting KPI growth, conversion percentage increases, agile sprints, and 0-to-1 product launches.",
    },
    # 12. EUROPASS INTERNATIONAL
    "euro_international": {
        "id": "euro_international",
        "name": "Europass Modern International",
        "badge": "Global Standards",
        "category": "International Careers",
        "icon": "🌍",
        "accent_hex": "#1D4ED8",
        "secondary_hex": "#1E3A8A",
        "accent_rgb": (29, 78, 216),
        "secondary_rgb": (30, 58, 138),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Arial",
        "font_family_css": "'Arial', 'Segoe UI', sans-serif",
        "header_layout": "split",
        "rule_style": "solid",
        "bullet_style": "dash",
        "bullet_char": "-",
        "description": "Standardized international layout compatible with UK, European, Middle East, and APAC recruitment expectations.",
    },
    # 13. MODERN WORD ATS PRO (MATCHING CLEAN WORD RESUME FORMAT)
    "word_ats_pro": {
        "id": "word_ats_pro",
        "name": "Modern Word ATS Pro",
        "badge": "Word / Campus & Tech",
        "category": "ATS / Word Clean",
        "icon": "📝",
        "accent_hex": "#1E3A8A",
        "secondary_hex": "#334155",
        "accent_rgb": (30, 58, 138),
        "secondary_rgb": (51, 65, 85),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Calibri",
        "font_family_css": "'Calibri', 'Segoe UI', sans-serif",
        "header_layout": "word_center",
        "rule_style": "solid",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "Clean single-column Word ATS format with bold uppercase name, role headline, 2-line contact & GitHub/LinkedIn links, grouped technical skills, projects, experience, education, and languages.",
    },
    # 14. FAANG / OVERLEAF MINIMAL ATS
    "faang_minimal": {
        "id": "faang_minimal",
        "name": "FAANG / Overleaf Minimal ATS",
        "badge": "Top Tech Standard",
        "category": "Engineering & Internships",
        "icon": "💻",
        "accent_hex": "#111827",
        "secondary_hex": "#374151",
        "accent_rgb": (17, 24, 39),
        "secondary_rgb": (55, 65, 81),
        "font_family_pdf": "Times",
        "font_family_docx": "Georgia",
        "font_family_css": "'Times New Roman', 'Georgia', serif",
        "header_layout": "center",
        "rule_style": "thin",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "High-density LaTeX/Overleaf-inspired single-column format favored by Big Tech, SWE internships, and strict enterprise ATS parsers.",
    },
    # 15. MODERN HYBRID SOFT-SIDEBAR
    "hybrid_slate": {
        "id": "hybrid_slate",
        "name": "Modern Hybrid Soft-Sidebar",
        "badge": "2026 ATS-Safe Split",
        "category": "Modern / Hybrid",
        "icon": "🧩",
        "accent_hex": "#0F766E",
        "secondary_hex": "#334155",
        "accent_rgb": (15, 118, 110),
        "secondary_rgb": (51, 65, 85),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Calibri",
        "font_family_css": "'Inter', 'Segoe UI', sans-serif",
        "header_layout": "soft_sidebar",
        "rule_style": "thick",
        "bullet_style": "disc",
        "bullet_char": "•",
        "description": "Contemporary light-tinted sidebar with high-contrast dark text, print-friendly clean layout, and crisp timeline structure for Product, Data, and Hybrid roles.",
    },
    # 16. SKILLS-FIRST CAREER PIVOT & REMOTE
    "skills_first_modern": {
        "id": "skills_first_modern",
        "name": "Skills-First Career Pivot",
        "badge": "Remote & Portfolio",
        "category": "Career Switch / Freelance",
        "icon": "🎯",
        "accent_hex": "#4338CA",
        "secondary_hex": "#1E1B4B",
        "accent_rgb": (67, 56, 202),
        "secondary_rgb": (30, 27, 75),
        "font_family_pdf": "Helvetica",
        "font_family_docx": "Calibri",
        "font_family_css": "'Inter', 'Segoe UI', sans-serif",
        "header_layout": "left",
        "rule_style": "thick",
        "bullet_style": "arrow",
        "bullet_char": "▸",
        "section_order": "skills_first",
        "description": "Modern functional-hybrid layout spotlighting Core Skills and Portfolio Projects first—ideal for career switchers, freshers, and remote/freelance roles.",
    },
}

# ---------------------------------------------------------------------------
# REALISTIC DUMMY PROFILES
# ---------------------------------------------------------------------------
DUMMY_PROFILES = {
    # SAANVI PATEL (EXACT PROFILE FROM SCREENSHOT)
    "sidebar_modern": {
        "name": "Saanvi Patel",
        "email": "saanvipatel@sample.in",
        "phone": "+91 97170 54977",
        "location": "New Delhi, India 110014",
        "linkedin": "linkedin.com/in/saanvi-patel-sales",
        "github": "",
        "summary": "Motivated Retail Sales Associate with 5 years of experience boosting sales and customer loyalty through individualized service. Resourceful expert at training customer needs, directing to desirable merchandise and upselling to meet sales quotas. Committed to strengthening customer experience with positivity and professionalism when answering inquiries and processing sales.",
        "skills": {
            "Core Skills": ["Stock opening and closing", "Sales expertise", "Accurate Money Handling", "Store Merchandising", "Loss prevention", "Product promotions"],
            "Customer Operations": ["POS Terminal Operation", "Inventory Audits", "Customer Retention", "Conflict Resolution", "Merchandising Displays"],
        },
        "education": [
            {
                "heading": "Diploma: Financial Accounting — Oxford Software Institute & Oxford School of English",
                "date": "June 2016",
                "sub": "New Delhi, Delhi, India",
                "bullets": [],
            }
        ],
        "experience": [
            {
                "heading": "Retail Sales Associate — ABC Retail Store",
                "date": "07/2016 - Current",
                "sub": "New Delhi, Delhi",
                "bullets": [
                    "Proactively upsold products by introducing accessories and other add-ons, adding ₹8,000 to average monthly sales.",
                    "Maintained positive customer satisfaction scores exceeding 94% across quarterly mystery shopper audits.",
                    "Controlled inventory movement and accurately processed high-volume point-of-sale transactions during peak festival seasons.",
                ],
            },
            {
                "heading": "Cashier — Starbucks",
                "date": "2015-01 - 2016-05",
                "sub": "New Delhi, India",
                "bullets": [
                    "Greeted customers warmly and maintained high customer satisfaction scores.",
                    "Learned every drink preparation and memorized all label details to answer all customer needs.",
                    "Upsold baked goods and extra shots with beverages, increasing daily unit sales.",
                ],
            },
        ],
        "projects": [],
        "certifications": [
            "Customer Service Excellence Certificate (Retailers Association of India, 2018)",
            "Diploma in Computer Financial Accounting (Tally ERP 9)",
        ],
        "achievements": [
            "Awarded 'Employee of the Month' twice for outstanding quarterly upselling performance",
            "Achieved zero cash drawer discrepancy record across 18 consecutive months",
        ],
    },
    # CLASSIC SERIF (SAANVI PATEL SERIF EDITION)
    "classic_serif": {
        "name": "Saanvi Patel",
        "email": "saanvipatel@sample.in",
        "phone": "+91 97170 54977",
        "location": "New Delhi, India 110014",
        "linkedin": "linkedin.com/in/saanvi-patel-sales",
        "github": "",
        "summary": "Motivated Sales Associate with 5 years of experience boosting sales and customer loyalty through individualized service. Resourceful expert at identifying customer needs, directing to desirable merchandise, and upselling to meet sales quotas. Committed to strengthening customer experience with positivity and professionalism.",
        "skills": {
            "Sales & Operations": ["Stock opening and closing", "Sales expertise", "Accurate Money Handling", "Store Merchandising"],
            "Customer Service": ["Loss prevention", "Product promotions", "POS Systems", "Conflict Resolution"],
        },
        "education": [
            {
                "heading": "Diploma: Financial Accounting — Oxford Software Institute",
                "date": "June 2016",
                "sub": "Oxford School of English, New Delhi, India",
                "bullets": [],
            }
        ],
        "experience": [
            {
                "heading": "Retail Sales Associate — ABC Store",
                "date": "07/2016 - Current",
                "sub": "New Delhi, Delhi",
                "bullets": [
                    "Proactively upsold products by introducing accessories, adding ₹8,000 to average monthly sales.",
                    "Consistently scored 95%+ in quarterly customer satisfaction reviews.",
                    "Maintained safe money handling and zero drawer discrepancies.",
                ],
            },
            {
                "heading": "Cashier — Starbucks Coffee",
                "date": "2015-01 - 2016-05",
                "sub": "New Delhi, India",
                "bullets": [
                    "Greeted over 60 clients per hour with consistently positive feedback.",
                    "Promoted high-margin combo items, increasing store add-on sales by ₹3,000 per month.",
                ],
            },
        ],
        "projects": [],
        "certifications": [
            "Customer Service Excellence Award (2018)",
        ],
        "achievements": [
            "Ranked top sales associate for North Zone retail stores in 2021",
        ],
    },
    # TOP BANNER
    "top_banner": {
        "name": "Saanvi Patel",
        "email": "saanvipatel@sample.in",
        "phone": "+91 97170 54977",
        "location": "New Delhi, India 110014",
        "linkedin": "linkedin.com/in/saanvi-patel-sales",
        "github": "",
        "summary": "Motivated Sales Associate with 5 years of experience boosting sales and customer loyalty through individualized service. Resourceful expert at training customer needs, directing to desirable merchandise and upselling.",
        "skills": {
            "Core Competencies": ["Stock opening and closing", "Sales expertise", "Accurate Money Handling", "Store Merchandising"],
            "Retail Systems": ["Loss prevention", "Product promotions", "Inventory Tracking", "POS Software"],
        },
        "education": [
            {
                "heading": "Diploma: Financial Accounting — Oxford Software Institute",
                "date": "June 2016",
                "sub": "New Delhi, India",
                "bullets": [],
            }
        ],
        "experience": [
            {
                "heading": "Retail Sales Associate — ABC Store",
                "date": "07/2016 - Current",
                "sub": "New Delhi, Delhi",
                "bullets": [
                    "Proactively upsold products by introducing accessories, adding ₹8,000 to average monthly sales.",
                    "Trained 4 new retail team members on visual merchandising and customer service.",
                ],
            }
        ],
        "projects": [],
        "certifications": ["Certified Retail Professional (RAI)"],
        "achievements": ["Zero cash discrepancy award across 18 months"],
    },
    # EXECUTIVE HEADER
    "executive_header": {
        "name": "Saanvi Patel",
        "email": "saanvipatel@sample.in",
        "phone": "+91 97170 54977",
        "location": "New Delhi, India 110014",
        "linkedin": "linkedin.com/in/saanvi-patel-sales",
        "github": "",
        "summary": "Accomplished Retail Sales Lead with 5+ years of customer service, sales growth, and floor inventory management. Proven success driving unit volume and client retention.",
        "skills": {
            "Leadership & Sales": ["Sales Floor Management", "Customer Retention", "Merchandising", "Staff Onboarding"],
            "Financial Control": ["POS Systems", "Cash Reconciliation", "Loss Prevention", "Margin Control"],
        },
        "education": [
            {
                "heading": "Diploma: Financial Accounting — Oxford Software Institute",
                "date": "June 2016",
                "sub": "New Delhi, India",
                "bullets": [],
            }
        ],
        "experience": [
            {
                "heading": "Retail Sales Associate — ABC Store",
                "date": "07/2016 - Current",
                "sub": "New Delhi, Delhi",
                "bullets": [
                    "Maintained top sales volume in regional cluster, boosting basket size by 18%.",
                    "Audited physical inventory logs with zero shrinkage over 4 consecutive quarters.",
                ],
            }
        ],
        "projects": [],
        "certifications": ["Executive Retail Leadership Certificate"],
        "achievements": ["Best Customer Satisfaction Award (North Zone)"],
    },
    # MODERN TECH
    "modern_tech": {
        "name": "Aarav Patel",
        "email": "aarav.patel@devmail.io",
        "phone": "+91 98234 56789",
        "location": "Pune, India",
        "linkedin": "linkedin.com/in/aarav-dev",
        "github": "github.com/aarav-cloud",
        "summary": "Full-Stack Software Engineer with 4+ years of expertise in distributed microservices, TypeScript/React, Golang, and AWS cloud architectures. Track record of serving 2M+ daily active requests at 99.98% uptime.",
        "skills": {
            "Languages": ["TypeScript", "JavaScript (ES6+)", "Python", "Go (Golang)", "SQL"],
            "Frontend": ["React.js", "Next.js", "Redux Toolkit", "Tailwind CSS", "GraphQL"],
            "Backend & DB": ["Node.js", "FastAPI", "PostgreSQL", "Redis", "Apache Kafka"],
            "Cloud & DevOps": ["AWS (ECS, Lambda, S3)", "Docker", "Kubernetes", "Terraform", "CI/CD (GitHub Actions)"],
        },
        "experience": [
            {
                "heading": "Senior Software Engineer — CloudScale Technologies",
                "date": "Oct 2022 - Present",
                "sub": "Pune, India (Remote)",
                "bullets": [
                    "Architected high-throughput payment webhook microservice processing 800+ transactions/sec.",
                    "Refactored legacy monolith into event-driven Go services, dropping p99 server response time from 420ms to 65ms.",
                    "Mentored 6 junior engineers on unit testing (Jest/PyTest) and clean architecture design patterns.",
                ],
            },
            {
                "heading": "Software Engineer — Horizon Digital Labs",
                "date": "Jul 2020 - Sep 2022",
                "sub": "Mumbai, India",
                "bullets": [
                    "Engineered real-time collaboration canvas in React & WebSockets with sub-50ms sync latency.",
                    "Introduced Redis multi-tier caching layer that slashed database connection spikes by 60%.",
                ],
            },
        ],
        "projects": [
            {
                "heading": "DevPulse — Distributed Serverless Uptime Monitor",
                "date": "2023",
                "sub": "Go, AWS Lambda, DynamoDB, React",
                "bullets": [
                    "Open-source monitoring tool utilized by 3,500+ developers worldwide with multi-region health checks.",
                ],
            }
        ],
        "education": [
            {
                "heading": "B.E. in Computer Science & Engineering — Pune University",
                "date": "2016 - 2020",
                "sub": "First Class with Distinction (8.8 CGPA)",
                "bullets": [],
            }
        ],
        "certifications": [
            "AWS Certified Solutions Architect – Associate (SAA-C03)",
            "Certified Kubernetes Administrator (CKA)",
        ],
        "achievements": [
            "Won 1st Prize at HackIndia 2022 (Built automated API vulnerability scanner)",
        ],
    },
    # CREATIVE DESIGNER
    "creative_designer": {
        "name": "Priya Sundaram",
        "email": "priya.design@createbox.co",
        "phone": "+91 97654 32190",
        "location": "Bengaluru, India",
        "linkedin": "linkedin.com/in/priya-design",
        "github": "dribbble.com/priyaux",
        "summary": "Product & UX Designer with 5 years crafting human-centered mobile and web applications. Passionate about design systems, micro-interactions, and translating complex user flows into intuitive interfaces.",
        "skills": {
            "Product Design": ["User Experience (UX)", "Interface Design (UI)", "Design Systems", "Wireframing & Prototyping"],
            "Research & Validation": ["Usability Testing", "User Journey Mapping", "A/B Testing", "Heuristic Evaluation"],
            "Tools": ["Figma (Auto-layout, Components)", "Adobe Creative Suite", "Framer", "Miro"],
        },
        "experience": [
            {
                "heading": "Lead Product Designer — UrbanCart Digital",
                "date": "Jul 2022 - Present",
                "sub": "Bengaluru, India",
                "bullets": [
                    "Redesigned mobile checkout journey, resulting in a 24% uplift in cart conversion across 1.4M users.",
                    "Architected unified cross-platform design system 'Prism' utilized across iOS, Android, and web products.",
                ],
            }
        ],
        "projects": [
            {
                "heading": "ZenHealth — Holistic Wellness & Telehealth App",
                "date": "2023",
                "sub": "Figma, Framer, User Testing",
                "bullets": ["Designed accessible healthcare onboarding flow scoring 86 SUS (System Usability Scale)."],
            }
        ],
        "education": [
            {
                "heading": "Bachelor of Design (B.Des) — National Institute of Design (NID)",
                "date": "2015 - 2019",
                "sub": "Specialization in Interaction Design",
                "bullets": [],
            }
        ],
        "certifications": ["Nielsen Norman Group (NN/g) UX Certified"],
        "achievements": ["Featured Speaker at DesignUp Conference 2023"],
    },
    # IVY ACADEMIC
    "ivy_academic": {
        "name": "Dr. Ananya Sen",
        "email": "ananya.sen@univ-research.edu",
        "phone": "+91 94321 87654",
        "location": "New Delhi, India",
        "linkedin": "linkedin.com/in/dr-ananya-sen",
        "github": "scholar.google.com/citations?user=ananya-sen",
        "summary": "Postdoctoral Research Fellow and Computer Scientist specializing in Explainable AI and Deep Graph Networks. Author of 12 peer-reviewed IEEE/ACM papers with 420+ citations.",
        "skills": {
            "Research Domains": ["Deep Learning", "Graph Neural Networks (GNN)", "Explainable AI (XAI)", "Medical Imaging"],
            "Technical Stack": ["PyTorch", "CUDA / C++", "Python (NumPy, SciPy)", "LaTeX", "OpenCV"],
        },
        "education": [
            {
                "heading": "Ph.D. in Computer Science — Indian Institute of Technology (IIT) Kharagpur",
                "date": "2018 - 2023",
                "sub": "Thesis: Interpretable Graph Representations for Biomedical Segmentation",
                "bullets": [],
            }
        ],
        "experience": [
            {
                "heading": "Postdoctoral Research Fellow — Institute of AI & Medical Sciences",
                "date": "May 2023 - Present",
                "sub": "New Delhi, India",
                "bullets": ["Principal investigator on DST-funded grant developing low-latency diagnostic screening models."],
            }
        ],
        "projects": [],
        "certifications": ["CSIR-UGC NET Junior Research Fellowship (AIR 14)"],
        "achievements": ["Published 12 papers indexed in Scopus / Web of Science with h-index 9"],
    },
    # EMERALD FINANCE
    "emerald_finance": {
        "name": "Rohan Kapoor",
        "email": "rohan.kapoor@finadvisory.in",
        "phone": "+91 98111 22334",
        "location": "Mumbai, India",
        "linkedin": "linkedin.com/in/rohan-kapoor-cfa",
        "github": "",
        "summary": "Chartered Financial Analyst (CFA) and Strategy Consultant with 6 years advising Fortune 500 leadership on M&A due diligence, financial modeling, capital allocation, and debt restructuring valued over $400M.",
        "skills": {
            "Financial Modeling": ["DCF & LBO Modeling", "Mergers & Acquisitions (M&A)", "Three-Statement Modeling"],
            "Tools & Systems": ["Bloomberg Terminal", "Capital IQ", "PitchBook", "Excel (VBA / Macros)"],
        },
        "experience": [
            {
                "heading": "Manager, Corporate Finance & Advisory — Apex Capital Partners",
                "date": "Aug 2021 - Present",
                "sub": "Mumbai, Maharashtra",
                "bullets": ["Advised on 7 completed sell-side and buy-side M&A transactions totaling $320M in aggregate value."],
            }
        ],
        "projects": [],
        "education": [
            {
                "heading": "MBA in Finance & Strategy — SPJIMR, Mumbai",
                "date": "2016 - 2018",
                "sub": "Dean's Honor List (Top 5% of cohort)",
                "bullets": [],
            }
        ],
        "certifications": ["CFA Charterholder — CFA Institute, USA"],
        "achievements": ["National Finalist in CFA Institute Research Challenge (2018)"],
    },
    # COMPACT FRESHER
    "compact_fresher": {
        "name": "Neha Verma",
        "email": "neha.verma.cs24@gmail.com",
        "phone": "+91 98987 65432",
        "location": "Jaipur, India",
        "linkedin": "linkedin.com/in/neha-verma-tech",
        "github": "github.com/neha-verma24",
        "summary": "Recent Computer Science graduate (2024) with solid foundations in Data Structures, Algorithms, Python, and React.js. Completed 2 software internships.",
        "skills": {
            "Programming": ["Python", "Java", "C++", "JavaScript", "SQL"],
            "Web Stack": ["React.js", "Node.js (Express)", "HTML5/CSS3", "REST APIs"],
        },
        "education": [
            {
                "heading": "B.Tech in Computer Science & Engineering — MNIT Jaipur",
                "date": "2020 - 2024",
                "sub": "CGPA: 8.7 / 10 | Relevant Coursework: OS, DBMS, Computer Networks",
                "bullets": [],
            }
        ],
        "experience": [
            {
                "heading": "Software Development Intern — QuickByte Technologies",
                "date": "Jan 2024 - Jun 2024",
                "sub": "Bengaluru (Hybrid)",
                "bullets": ["Developed 5 responsive customer portal pages in React.js, lowering page load time by 30%."],
            }
        ],
        "projects": [
            {
                "heading": "Smart Campus Lost & Found System",
                "date": "2023",
                "sub": "React.js, Node.js, MongoDB",
                "bullets": ["College portal serving 3,000+ active students with automated notifications."],
            }
        ],
        "certifications": ["Meta Front-End Developer Certificate"],
        "achievements": ["Solved 450+ coding problems across LeetCode and GeeksforGeeks"],
    },
    # DATA SCIENCE & AI
    "data_science_ai": {
        "name": "Arjun Nair",
        "email": "arjun.nair@datasci.ai",
        "phone": "+91 97401 23456",
        "location": "Bengaluru, India",
        "linkedin": "linkedin.com/in/arjun-nair-ai",
        "github": "github.com/arjun-nair-ml",
        "summary": "Lead Machine Learning Engineer with 6+ years deploying scalable LLM pipelines, RAG systems, and computer vision models. Master's in CS from IISc.",
        "skills": {
            "AI / ML Modeling": ["Large Language Models (LLMs)", "RAG Systems", "PyTorch", "Hugging Face", "LangChain"],
            "MLOps": ["Triton Inference Server", "MLflow", "Docker", "AWS SageMaker"],
        },
        "experience": [
            {
                "heading": "Lead Machine Learning Engineer — CognitiveScale AI",
                "date": "Aug 2021 - Present",
                "sub": "Bengaluru, India",
                "bullets": ["Designed enterprise generative AI assistant with RAG, answering 120,000 queries/month with 94% accuracy."],
            }
        ],
        "projects": [],
        "education": [
            {
                "heading": "M.Tech in Computational Science — IISc Bangalore",
                "date": "2016 - 2018",
                "sub": "GPA: 9.1 / 10",
                "bullets": [],
            }
        ],
        "certifications": ["TensorFlow Certified Developer (Google)"],
        "achievements": ["Kaggle Competitions Master (Top 1% global ranking)"],
    },
    # STARTUP GROWTH
    "startup_growth": {
        "name": "Karan Mehra",
        "email": "karan@productscale.co",
        "phone": "+91 98123 45678",
        "location": "Bengaluru, India",
        "linkedin": "linkedin.com/in/karan-product",
        "github": "",
        "summary": "Product Management & Growth Leader with 6 years taking B2B SaaS and consumer products from 0 to 1. Managed $8M ARR portfolios and driven 42% retention uplift.",
        "skills": {
            "Product Leadership": ["0-to-1 Product Discovery", "PLG (Product-Led Growth)", "Pricing & Packaging"],
            "Analytics & Tools": ["Amplitude", "Mixpanel", "SQL", "Jira", "Linear"],
        },
        "experience": [
            {
                "heading": "Principal Product Manager — ZapFlow Technologies",
                "date": "Apr 2022 - Present",
                "sub": "Bengaluru, India",
                "bullets": ["Led automated workflow builder strategy, accelerating PQLs by 58% in 6 months."],
            }
        ],
        "projects": [],
        "education": [
            {
                "heading": "MBA — IIM Lucknow",
                "date": "2016 - 2018",
                "sub": "Major in Marketing & Strategy",
                "bullets": [],
            }
        ],
        "certifications": ["Reforge Growth Series Certified"],
        "achievements": ["Top 25 Rising Product Leaders in India"],
    },
    # EURO INTERNATIONAL
    "euro_international": {
        "name": "Siddharth Roy",
        "email": "s.roy@globalcloud.eu",
        "phone": "+44 7700 900123",
        "location": "London, UK / Bengaluru, India",
        "linkedin": "linkedin.com/in/siddharth-roy-architect",
        "github": "github.com/siddharth-cloud-intl",
        "summary": "Enterprise Solutions Architect with 11+ years leading multi-national cloud infrastructure projects across Europe and Asia. Specialized in TOGAF and GDPR compliance.",
        "skills": {
            "Enterprise Architecture": ["TOGAF 9.2", "Cloud Migration", "Multi-Region DR", "Zero Trust"],
            "Cloud Stack": ["AWS", "Azure", "Terraform", "Kubernetes"],
        },
        "experience": [
            {
                "heading": "Lead Enterprise Cloud Architect — Continental Cloud",
                "date": "Jan 2021 - Present",
                "sub": "London, UK & Frankfurt, Germany",
                "bullets": ["Direct cloud transformation roadmap for 4 tier-1 European financial conglomerates."],
            }
        ],
        "projects": [],
        "education": [
            {
                "heading": "M.Sc in Information Systems — King's College London",
                "date": "2013 - 2014",
                "sub": "Graduated with Distinction",
                "bullets": [],
            }
        ],
        "certifications": ["AWS Certified Solutions Architect – Professional", "TOGAF 9 Certified"],
        "achievements": ["Co-authored whitepaper on European Hybrid Clouds"],
    },
    # MODERN WORD ATS PRO (MATCHING SHARED WORD RESUME STRUCTURE)
    "word_ats_pro": {
        "name": "Tamanna Thakur",
        "headline": "MCA Candidate  |  Python & AI/ML Developer",
        "email": "tamannathakur82199@gmail.com",
        "phone": "+91 9015306291",
        "location": "Ghumarwin, Himachal Pradesh 174029",
        "linkedin": "linkedin.com/in/tamanna-thakur-41b11844b",
        "github": "https://github.com/tamannathakur82199-ux",
        "summary": "MCA candidate (Class of 2027) with hands-on experience building and deploying Python, Natural Language Processing (NLP), and Machine Learning applications using Streamlit, Scikit-learn, Pandas, and SQLite. Backed by two years of experience as an IT Instructor translating technical concepts into practical workflows. Seeking a Python & AI/ML Internship to contribute to real-world model development, data pipelines, and intelligent software products.",
        "skills": {
            "Programming Languages": ["Python", "Java", "SQL", "JavaScript", "HTML5", "CSS3"],
            "AI / ML & Data Science": ["Natural Language Processing (NLP)", "Scikit-learn", "Pandas", "NumPy", "Text Classification", "Resume Parsing", "Similarity & Urgency Scoring"],
            "Frameworks, Databases & Tools": ["Streamlit", "MySQL", "SQLite", "Java Swing/AWT", "Git & GitHub"],
            "Additional Domain Knowledge": ["Tally Prime", "Computerized Accounting & Inventory Systems (CFA Certified)"],
        },
        "projects": [
            {
                "heading": "Parakh AI — AI Resume Analyzer & Resume Builder | Python, NLP, Streamlit",
                "date": "Live: https://parakhai.streamlit.app/",
                "sub": "",
                "bullets": [
                    "Engineered an NLP-driven resume parsing and job-description matching tool that evaluates candidate resumes against target role requirements.",
                    "Built an interactive Streamlit web interface enabling automated skill-gap feedback and structured resume generation, deployed live on Streamlit Cloud.",
                ],
            },
            {
                "heading": "CampusPulse — AI-Based Complaint Management System | Python, Scikit-learn, Pandas, NumPy, Streamlit, SQLite",
                "date": "",
                "sub": "",
                "bullets": [
                    "Developed an automated campus grievance platform utilizing Scikit-learn for multi-category ticket classification, duplicate submission detection, and urgency prioritization.",
                    "Designed an administrative analytics dashboard using Pandas, NumPy, and SQLite to visualize complaint trends and resolution bottlenecks.",
                ],
            },
            {
                "heading": "Library Management System | Java, Swing, AWT",
                "date": "",
                "sub": "",
                "bullets": [
                    "Built a desktop application implementing object-oriented catalog indexing, book search, and automated issue/return tracking.",
                ],
            },
        ],
        "experience": [
            {
                "heading": "IT Instructor | SS Education Branch, Berthin, Himachal Pradesh",
                "date": "Jul 2023 – Jul 2025",
                "sub": "",
                "bullets": [
                    "Delivered structured theory instruction and hands-on lab sessions in programming fundamentals, database concepts, and core IT applications for vocational students.",
                    "Mentored learners through practical coding and troubleshooting exercises, breaking down technical workflows into step-by-step problem-solving modules.",
                ],
            }
        ],
        "education": [
            {
                "heading": "Master of Computer Applications (MCA) — Himachal Pradesh Technical University (HPTU)",
                "date": "Expected May 2027",
                "sub": "",
                "bullets": [],
            },
            {
                "heading": "B.Sc. in Physics, Computer Science & Mathematics — Swami Vivekanand Govt. Degree College, Ghumarwin",
                "date": "Apr 2024",
                "sub": "CGPA: 6.79 / 10",
                "bullets": [],
            },
            {
                "heading": "Senior Secondary (Class XII) & Matriculation (Class X) — HPBOSE (Govt. Sr. Sec. School Berthin & Baloh)",
                "date": "2020 & 2018",
                "sub": "",
                "bullets": [],
            },
        ],
        "certifications": [
            "NIELIT 'O' Level (2022–2023)",
            "Certificate in Financial Accounting (CFA), E-Max (2025)",
        ],
        "languages": ["English (Intermediate – B1)", "Hindi (Advanced – C1)"],
        "achievements": [],
    },
    # FAANG / OVERLEAF MINIMAL ATS
    "faang_minimal": {
        "name": "Kabir Sharma",
        "headline": "Software Development Engineer  |  Backend & Distributed Systems",
        "email": "kabir.sharma@swe-mail.dev",
        "phone": "+91 98100 44210",
        "location": "Bengaluru, India",
        "linkedin": "linkedin.com/in/kabir-sharma-swe",
        "github": "github.com/kabirsharma-dev",
        "summary": "Backend-focused Software Engineer with 3+ years building low-latency microservices in Python, Go, and PostgreSQL handling 15K+ RPS.",
        "skills": {
            "Languages": ["Python", "Go", "C++", "SQL", "TypeScript"],
            "Systems & Cloud": ["FastAPI", "gRPC", "Kafka", "Redis", "PostgreSQL", "Docker", "Kubernetes", "AWS"],
        },
        "experience": [
            {
                "heading": "Software Engineer II — FinStack Payments",
                "date": "Jul 2023 – Present",
                "sub": "Bengaluru, India",
                "bullets": [
                    "Reduced checkout settlement p99 latency by 44% (310ms to 174ms) by moving reconciliation workers to async Go pipelines.",
                    "Designed idempotent webhook retry queue with Redis Streams processing 1.2M daily payment events at 99.99% reliability.",
                ],
            }
        ],
        "projects": [
            {
                "heading": "VectorCache — Semantic LLM Response Cache | Python, FAISS, FastAPI",
                "date": "2025",
                "sub": "",
                "bullets": [
                    "Cut LLM inference API costs by 38% across benchmark workloads using cosine-similarity embedding lookup under 12ms.",
                ],
            }
        ],
        "education": [
            {
                "heading": "B.Tech in Computer Science — NIT Kurukshetra",
                "date": "2019 – 2023",
                "sub": "CGPA: 8.92 / 10",
                "bullets": [],
            }
        ],
        "certifications": ["AWS Certified Developer – Associate"],
        "achievements": ["ICPC Asia Regionalist (Top 4%)"],
    },
    # MODERN HYBRID SOFT-SIDEBAR
    "hybrid_slate": {
        "name": "Meera Nair",
        "headline": "Senior Business & Product Analyst",
        "email": "meera.nair@analytics.co",
        "phone": "+91 98450 77812",
        "location": "Hyderabad, India",
        "linkedin": "linkedin.com/in/meera-nair-analyst",
        "github": "",
        "summary": "Product & Data Analyst with 4+ years transforming product telemetry and SQL funnels into measurable retention and revenue gains across B2C SaaS.",
        "skills": {
            "Analytics & BI": ["SQL", "Python (Pandas)", "Power BI", "Tableau", "Looker"],
            "Product Strategy": ["A/B Experimentation", "Cohort Retention", "Funnel Diagnostics", "Stakeholder Reporting"],
        },
        "experience": [
            {
                "heading": "Senior Product Analyst — SwiftPay Consumer",
                "date": "May 2022 – Present",
                "sub": "Hyderabad, India",
                "bullets": [
                    "Led activation funnel overhaul using SQL cohort models, lifting Day-30 user retention by 19%.",
                    "Automated weekly executive KPI scorecards in Power BI, saving 14 analyst hours per week.",
                ],
            }
        ],
        "projects": [],
        "education": [
            {
                "heading": "B.Tech in Information Technology — VIT Vellore",
                "date": "2017 – 2021",
                "sub": "CGPA: 8.6 / 10",
                "bullets": [],
            }
        ],
        "certifications": ["Microsoft Certified: Power BI Data Analyst Associate"],
        "languages": ["English (Fluent)", "Malayalam (Native)", "Hindi (Conversational)"],
        "achievements": ["Spot Award for Q4 Retention Experimentation"],
    },
    # SKILLS-FIRST CAREER PIVOT & REMOTE
    "skills_first_modern": {
        "name": "Riya Verma",
        "headline": "Full-Stack Developer & AI Automation Builder (Remote)",
        "email": "riya.verma.dev@proton.me",
        "phone": "+91 97112 33450",
        "location": "Remote (Chandigarh, India)",
        "linkedin": "linkedin.com/in/riya-verma-builds",
        "github": "github.com/riyaverma-ai",
        "summary": "Full-Stack & AI Workflow Developer transitioning from 3 years in technical operations into production web apps, Python APIs, and LLM-powered internal tools.",
        "skills": {
            "Core Stack": ["Python", "FastAPI", "React", "Next.js", "Tailwind CSS", "PostgreSQL"],
            "AI & Automation": ["LangChain", "OpenAI / Gemini APIs", "Streamlit", "RAG Pipelines", "n8n / Webhooks"],
        },
        "projects": [
            {
                "heading": "DocuFlow AI — Automated Invoice & Contract Extractor | Python, FastAPI, React",
                "date": "2025",
                "sub": "",
                "bullets": [
                    "Built end-to-end document ingestion pipeline cutting manual invoice data entry time by 75% for 3 SMB clients.",
                ],
            },
            {
                "heading": "PulseBoard — Async Remote Team Standup Tracker | Next.js, Supabase",
                "date": "2024",
                "sub": "",
                "bullets": [
                    "Shipped Slack-integrated async standup web app adopted by 120+ distributed contributors.",
                ],
            },
        ],
        "experience": [
            {
                "heading": "Technical Operations Specialist — CloudServe Global",
                "date": "Jun 2021 – Aug 2024",
                "sub": "Remote",
                "bullets": [
                    "Wrote Python automation scripts to audit SLA tickets and reduce manual triage backlog by 40%.",
                ],
            }
        ],
        "education": [
            {
                "heading": "B.Sc. in Computer Science — Panjab University",
                "date": "2018 – 2021",
                "sub": "First Division",
                "bullets": [],
            }
        ],
        "certifications": ["CS50's Web Programming with Python and JavaScript"],
        "achievements": ["Top 5 Finalist — Global Async Hackathon 2025"],
    },
}


# ---------------------------------------------------------------------------
# CONVERSION HELPERS: PROFILE <-> FORM FIELDS
# ---------------------------------------------------------------------------
def profile_to_form_text(profile: dict) -> dict[str, str]:
    """Convert a structured profile dict into plain text strings for the Streamlit form."""
    skills_lines = []
    for cat, items in profile.get("skills", {}).items():
        skills_lines.append(f"{cat}: {', '.join(items)}")
    skills_text = "\n".join(skills_lines)

    def entries_to_text(entries):
        chunks = []
        for e in entries:
            line1 = e.get("heading", "")
            if e.get("date"):
                line1 += f" | {e['date']}"
            parts = [line1]
            if e.get("sub"):
                parts.append(e["sub"])
            for b in e.get("bullets", []):
                parts.append(f"• {b}")
            chunks.append("\n".join(parts))
        return "\n\n".join(chunks)

    def edu_to_text(entries):
        chunks = []
        for e in entries:
            line1 = e.get("heading", "")
            if e.get("date"):
                line1 += f" | {e['date']}"
            if e.get("sub"):
                line1 += f"\n{e['sub']}"
            for b in e.get("bullets", []):
                line1 += f"\n• {b}"
            chunks.append(line1)
        return "\n\n".join(chunks)

    certs_text = "\n".join(profile.get("certifications", []))
    achieve_text = "\n".join(profile.get("achievements", []))
    langs_text = ", ".join(profile.get("languages", []))

    return {
        "name": profile.get("name", ""),
        "headline": profile.get("headline", ""),
        "email": profile.get("email", ""),
        "phone": profile.get("phone", ""),
        "location": profile.get("location", ""),
        "linkedin": profile.get("linkedin", ""),
        "github": profile.get("github", ""),
        "summary": profile.get("summary", ""),
        "skills": skills_text,
        "experience": entries_to_text(profile.get("experience", [])),
        "projects": entries_to_text(profile.get("projects", [])),
        "education": edu_to_text(profile.get("education", [])),
        "certifications": certs_text,
        "languages": langs_text,
        "achievements": achieve_text,
    }


def get_template(template_id: str) -> dict:
    """Return template dict or fallback to sidebar_modern."""
    if template_id == "classic_ats":
        template_id = "classic_serif"
    return RESUME_TEMPLATES.get(template_id, RESUME_TEMPLATES["sidebar_modern"])


def get_dummy_profile(template_id: str) -> dict:
    """Return realistic dummy candidate profile for the specified template."""
    if template_id == "classic_ats":
        template_id = "classic_serif"
    return DUMMY_PROFILES.get(template_id, DUMMY_PROFILES["sidebar_modern"])


# ---------------------------------------------------------------------------
# FEMALE SILHOUETTE AVATAR SVG (MATCHING USER SCREENSHOT)
# ---------------------------------------------------------------------------
WOMAN_AVATAR_SVG = """<svg viewBox="0 0 80 90" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg" style="display:block;">
  <rect width="80" height="90" fill="#E2E8F0" rx="3"/>
  <!-- Hair back -->
  <path d="M22 34 C22 14, 58 14, 58 34 C58 52, 54 62, 53 66 C49 66, 47 54, 46 48 C34 48, 32 66, 27 66 C26 62, 22 52, 22 34 Z" fill="#475569"/>
  <!-- Neck -->
  <path d="M35 44 L45 44 L47 56 L33 56 Z" fill="#CBD5E1"/>
  <!-- Face -->
  <path d="M28 32 C28 22, 52 22, 52 32 C52 42, 47 48, 40 48 C33 48, 28 42, 28 32 Z" fill="#F8FAFC"/>
  <!-- Hair front style with parting -->
  <path d="M24 32 C26 20, 39 20, 40 26 C41 20, 54 20, 56 32 C58 42, 54 50, 52 54 C50 44, 48 30, 40 30 C32 30, 30 44, 28 54 C26 50, 22 42, 24 32 Z" fill="#334155"/>
  <!-- Shoulders -->
  <path d="M16 82 C18 64, 28 56, 40 56 C52 56, 62 64, 64 82 Z" fill="#64748B"/>
</svg>"""

WOMAN_AVATAR_CIRCLE_SVG = """<svg viewBox="0 0 80 80" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg" style="display:block;">
  <circle cx="40" cy="40" r="39" fill="#E2E8F0"/>
  <!-- Hair back -->
  <path d="M22 30 C22 14, 58 14, 58 30 C58 48, 54 58, 53 62 C49 62, 47 50, 46 44 C34 44, 32 62, 27 62 C26 58, 22 48, 22 30 Z" fill="#475569"/>
  <!-- Neck -->
  <path d="M35 40 L45 40 L47 52 L33 52 Z" fill="#CBD5E1"/>
  <!-- Face -->
  <path d="M28 28 C28 18, 52 18, 52 28 C52 38, 47 44, 40 44 C33 44, 28 38, 28 28 Z" fill="#F8FAFC"/>
  <!-- Hair front style with parting -->
  <path d="M24 28 C26 16, 39 16, 40 22 C41 16, 54 16, 56 28 C58 38, 54 46, 52 50 C50 40, 48 26, 40 26 C32 26, 30 40, 28 50 C26 46, 22 38, 24 28 Z" fill="#334155"/>
  <!-- Shoulders -->
  <path d="M16 78 C18 60, 28 52, 40 52 C52 52, 62 60, 64 78 Z" fill="#64748B"/>
</svg>"""


# ---------------------------------------------------------------------------
# MINIATURE THUMBNAIL CARD GENERATOR (EXACTLY MATCHING SCREENSHOT)
# ---------------------------------------------------------------------------
def render_template_thumbnail(template_id: str, accent_hex: str = "", is_selected: bool = False) -> str:
    """Generate miniature visual resume thumbnail HTML matching the user screenshot layout."""
    tpl = get_template(template_id)
    color = accent_hex if accent_hex and accent_hex != "#0284C7_rainbow" else tpl["accent_hex"]
    name = "Saanvi Patel"

    selected_border = "border: 2px solid #0284c7; box-shadow: 0 4px 14px rgba(2, 132, 199, 0.28);" if is_selected else "border: 1px solid #cbd5e1; box-shadow: 0 2px 6px rgba(0,0,0,0.05);"
    selected_badge = '<div style="position:absolute; top:8px; right:8px; background:#0284c7; color:#fff; font-size:10px; font-weight:700; padding:2px 7px; border-radius:12px; z-index:10; box-shadow:0 1px 4px rgba(0,0,0,0.2);">✓ Selected</div>' if is_selected else ''

    # 1. SIDEBAR MODERN THUMBNAIL (TOP-LEFT OF SCREENSHOT)
    if template_id == "sidebar_modern":
        # Default dark teal/navy sidebar as shown in screenshot
        sidebar_bg = color if color and color != "#0284C7" else "#1b4d6b"
        inner_html = f"""
        <div style="display:flex; height:100%; width:100%; font-family:'Segoe UI', Inter, sans-serif; font-size:7px; background:#ffffff;">
          <!-- Left Column (Accent Sidebar) -->
          <div style="width:33%; background:{sidebar_bg}; color:#ffffff; padding:10px 8px; box-sizing:border-box; display:flex; flex-direction:column; align-items:center;">
            <div style="width:38px; height:38px; border-radius:50%; overflow:hidden; margin-bottom:6px; border:1.5px solid rgba(255,255,255,0.4); box-shadow:0 2px 4px rgba(0,0,0,0.15);">
              {WOMAN_AVATAR_CIRCLE_SVG}
            </div>
            <div style="font-size:10.5px; font-weight:800; text-align:center; line-height:1.15; color:#ffffff; margin-bottom:2px;">{name}</div>
            <div style="font-size:7px; opacity:0.85; text-align:center; margin-bottom:8px;">Profession</div>

            <div style="width:100%; font-size:7.5px; font-weight:700; border-bottom:1px solid rgba(255,255,255,0.3); padding-bottom:1px; margin-bottom:3px; text-transform:uppercase; letter-spacing:0.03em;">Contact</div>
            <div style="width:100%; font-size:6px; opacity:0.92; margin-bottom:8px; line-height:1.25;">
              <div style="font-weight:600;">Address</div>
              <div style="opacity:0.85; margin-bottom:2px;">New Delhi, India, 110014</div>
              <div style="font-weight:600;">Phone</div>
              <div style="opacity:0.85; margin-bottom:2px;">+91 97170 54977</div>
              <div style="font-weight:600;">Email</div>
              <div style="opacity:0.85;">saanvipatel@sample.in</div>
            </div>

            <div style="width:100%; font-size:7.5px; font-weight:700; border-bottom:1px solid rgba(255,255,255,0.3); padding-bottom:1px; margin-bottom:3px; text-transform:uppercase; letter-spacing:0.03em;">Skills</div>
            <div style="width:100%; font-size:6px; opacity:0.92; line-height:1.3;">
              <div>• Stock opening and closing</div>
              <div>• Sales expertise</div>
              <div>• Accurate Money Handling</div>
              <div>• Store Merchandising</div>
              <div>• Loss prevention</div>
              <div>• Product promotions</div>
            </div>
          </div>
          <!-- Right Column (White Body) -->
          <div style="width:67%; background:#ffffff; padding:10px 10px; box-sizing:border-box; overflow:hidden;">
            <div style="font-size:8.5px; font-weight:800; color:{sidebar_bg}; text-transform:capitalize; margin-bottom:2px;">Education</div>
            <div style="font-size:6px; color:#64748b; margin-bottom:1px;">June 2016 <strong style="color:#0f172a; margin-left:3px; font-size:6.8px;">Diploma: Financial Accounting</strong></div>
            <div style="font-size:5.8px; color:#475569; margin-bottom:5px;">Oxford Business Institute & Oxford School of English, New Delhi, India</div>

            <div style="font-size:5.8px; color:#475569; line-height:1.25; margin-bottom:6px; text-align:justify; border-left:2px solid {sidebar_bg}30; padding-left:4px;">
              Motivated Sales Associate with 5 years of experience boosting sales and customer loyalty through individualized service. Resourceful expert at training customer needs, directing to desirable merchandise and upselling to meet sales quotas.
            </div>

            <div style="font-size:8.5px; font-weight:800; color:{sidebar_bg}; text-transform:capitalize; margin-bottom:2px;">Work History</div>
            <div style="font-size:6px; color:#64748b;">2016-07 - Current <strong style="color:#0f172a; margin-left:3px; font-size:6.8px;">Retail Sales Associate</strong></div>
            <div style="font-size:5.8px; color:#64748b; margin-bottom:2px;">ABC Store, New Delhi</div>
            <div style="font-size:5.8px; color:#334155; line-height:1.25; margin-bottom:5px; padding-left:2px;">
              <div>• Effectively upsold products by introducing accessories and other add-ons, adding ₹8000 to average monthly sales.</div>
              <div>• Maintained top positive customer reviews.</div>
              <div>• Used consultant sales approach to understand customer needs.</div>
            </div>

            <div style="font-size:6px; color:#64748b;">2015-01 - 2016-06 <strong style="color:#0f172a; margin-left:3px; font-size:6.8px;">Barista</strong></div>
            <div style="font-size:5.8px; color:#64748b; margin-bottom:2px;">Starbucks - New Delhi</div>
            <div style="font-size:5.8px; color:#334155; line-height:1.25; padding-left:2px;">
              <div>• Created over 60 drinks per hour with consistently positive satisfaction.</div>
              <div>• Greeted customers, took orders and prepared drinks.</div>
            </div>
          </div>
        </div>
        """

    # 2. CLASSIC SERIF THUMBNAIL (TOP-RIGHT OF SCREENSHOT)
    elif template_id in ("classic_serif", "classic_ats"):
        inner_html = f"""
        <div style="height:100%; width:100%; background:#ffffff; padding:12px 14px; box-sizing:border-box; font-family:'Times New Roman', Georgia, serif; text-align:center; overflow:hidden;">
          <div style="font-size:13px; font-weight:800; letter-spacing:0.06em; color:#0f172a; text-transform:uppercase;">SAANVI PATEL</div>
          <div style="font-size:7px; color:#475569; font-style:italic; letter-spacing:0.04em; margin-top:1px;">PROFESSION</div>
          <div style="font-size:6px; color:#64748b; margin-top:2px;">New Delhi, India 110014 | +91 97170 54977 | saanvipatel@sample.in</div>
          <div style="border-top:1.5px solid #0f172a; border-bottom:0.5px solid #0f172a; height:2px; margin:4px 0 6px 0;"></div>

          <div style="font-size:7.5px; font-weight:800; color:#0f172a; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:2px;">EDUCATION</div>
          <div style="font-size:6.8px; font-weight:700; color:#1e293b;">Diploma: Financial Accounting, June 2016</div>
          <div style="font-size:5.8px; color:#64748b; margin-bottom:5px;">Oxford Business Institute & Oxford School of English, New Delhi, India</div>

          <div style="font-size:7.5px; font-weight:800; color:#0f172a; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:2px;">PROFESSIONAL SUMMARY</div>
          <div style="font-size:5.8px; color:#475569; text-align:justify; line-height:1.25; margin-bottom:5px; padding:0 4px;">
            Motivated Sales Associate with 5 years of experience boosting sales and customer loyalty through individualized service. Resourceful expert at training customer needs, directing to desirable merchandise and upselling to meet sales quotas.
          </div>

          <div style="font-size:7.5px; font-weight:800; color:#0f172a; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:2px;">SKILLS</div>
          <div style="display:flex; justify-content:space-between; font-size:5.8px; color:#334155; text-align:left; margin-bottom:5px; padding:0 12px; line-height:1.3;">
            <div>• Stock opening and closing<br>• Accurate Money Handling<br>• Loss prevention</div>
            <div>• Sales expertise<br>• Store Merchandising<br>• Product promotions</div>
          </div>

          <div style="font-size:7.5px; font-weight:800; color:#0f172a; letter-spacing:0.05em; text-transform:uppercase; margin-bottom:2px;">WORK HISTORY</div>
          <div style="font-size:6.8px; font-weight:700; color:#1e293b; text-align:left;">Retail Sales Associate (07/2016 - Current)</div>
          <div style="font-size:5.8px; color:#64748b; text-align:left;">ABC Store - New Delhi</div>
          <div style="font-size:5.8px; color:#475569; text-align:left; line-height:1.25; margin-bottom:3px; padding-left:2px;">
            <div>• Effectively upsold products by introducing accessories, adding ₹8000 to average monthly sales.</div>
            <div>• Maintained top positive customer reviews.</div>
          </div>

          <div style="font-size:6.8px; font-weight:700; color:#1e293b; text-align:left;">Barista (01/2015 - 06/2016)</div>
          <div style="font-size:5.8px; color:#64748b; text-align:left;">Starbucks - New Delhi</div>
          <div style="font-size:5.8px; color:#475569; text-align:left; line-height:1.25; padding-left:2px;">
            <div>• Created over 60 drinks per hour with consistently positive satisfaction scores.</div>
          </div>
        </div>
        """

    # 3. TOP BANNER THUMBNAIL (BOTTOM-LEFT OF SCREENSHOT)
    elif template_id == "top_banner":
        banner_green = color if color and color != "#0284C7" else "#65a30d"
        inner_html = f"""
        <div style="height:100%; width:100%; background:#ffffff; box-sizing:border-box; display:flex; flex-direction:column; font-family:'Segoe UI', Inter, sans-serif; overflow:hidden;">
          <!-- Top Accent Banner -->
          <div style="background:{banner_green}; color:#ffffff; padding:10px 12px; display:flex; justify-content:space-between; align-items:center;">
            <div>
              <div style="font-size:13px; font-weight:800; color:#ffffff; line-height:1.1;">{name}</div>
              <div style="font-size:7px; color:rgba(255,255,255,0.9); margin-top:2px; margin-bottom:5px;">Profession</div>
              <div style="font-size:5.8px; color:rgba(255,255,255,0.95); line-height:1.35;">
                <div>📍 New Delhi, India 110014</div>
                <div>📞 +91 97170 54977</div>
                <div>✉️ saanvipatel@sample.in</div>
              </div>
            </div>
            <div style="width:40px; height:46px; border-radius:3px; overflow:hidden; border:1.5px solid rgba(255,255,255,0.6); box-shadow:0 2px 5px rgba(0,0,0,0.2);">
              {WOMAN_AVATAR_SVG}
            </div>
          </div>
          <!-- Body Content -->
          <div style="padding:8px 12px; flex:1; background:#ffffff;">
            <div style="display:flex; align-items:center; gap:4px; font-size:7.5px; font-weight:800; color:{banner_green}; text-transform:uppercase; margin-bottom:2px;">
              <span style="font-size:9px; color:{banner_green};">●</span> Education
            </div>
            <div style="font-size:6.8px; font-weight:700; color:#1e293b;">Diploma: Financial Accounting</div>
            <div style="font-size:5.8px; color:#64748b; margin-bottom:5px;">Oxford Business Institute & Oxford School of English, New Delhi, India (June 2016)</div>

            <div style="display:flex; align-items:center; gap:4px; font-size:7.5px; font-weight:800; color:{banner_green}; text-transform:uppercase; margin-bottom:2px;">
              <span style="font-size:9px; color:{banner_green};">●</span> Work History
            </div>
            <div style="font-size:6.8px; font-weight:700; color:#1e293b;">Retail Sales Associate (07/2016 - Current)</div>
            <div style="font-size:5.8px; color:#64748b;">ABC Store, New Delhi</div>
            <div style="font-size:5.8px; color:#475569; line-height:1.25; margin-bottom:4px; padding-left:2px;">
              <div>• Boosted monthly sales volume by ₹8,000 via add-ons.</div>
              <div>• Controlled inventory and customer relations.</div>
            </div>

            <div style="font-size:6.8px; font-weight:700; color:#1e293b;">Barista (01/2015 - 06/2016)</div>
            <div style="font-size:5.8px; color:#64748b;">Starbucks - New Delhi</div>
            <div style="font-size:5.8px; color:#475569; line-height:1.25; padding-left:2px;">
              <div>• Handled high-traffic drink counter with zero errors.</div>
            </div>
          </div>
        </div>
        """

    # 4. EXECUTIVE HEADER THUMBNAIL (BOTTOM-RIGHT OF SCREENSHOT)
    elif template_id in ("executive_header", "executive_suite"):
        header_dark = "#262b30"
        inner_html = f"""
        <div style="height:100%; width:100%; background:#ffffff; box-sizing:border-box; display:flex; flex-direction:column; font-family:'Segoe UI', Inter, sans-serif; overflow:hidden;">
          <!-- Dark Executive Header -->
          <div style="background:{header_dark}; color:#ffffff; padding:10px 12px; display:flex; justify-content:space-between; align-items:center;">
            <div>
              <div style="font-size:13px; font-weight:800; color:#ffffff; line-height:1.1;">{name}</div>
              <div style="font-size:7px; color:rgba(255,255,255,0.7); margin-top:2px; margin-bottom:5px;">Profession</div>
              <div style="font-size:5.8px; color:rgba(255,255,255,0.85); line-height:1.35;">
                <div>Address: New Delhi, India 110014</div>
                <div>Phone: +91 97170 54977</div>
                <div>Email: saanvipatel@sample.in</div>
              </div>
            </div>
            <div style="width:40px; height:46px; border-radius:3px; overflow:hidden; border:1px solid rgba(255,255,255,0.3); box-shadow:0 2px 5px rgba(0,0,0,0.3);">
              {WOMAN_AVATAR_SVG}
            </div>
          </div>
          <!-- Body Content -->
          <div style="padding:8px 12px; flex:1; background:#ffffff;">
            <div style="display:flex; align-items:center; gap:4px; font-size:7.5px; font-weight:800; color:#1e293b; text-transform:uppercase; margin-bottom:2px;">
              <span style="font-size:8px; color:{color};">◆</span> Education
            </div>
            <div style="font-size:6.8px; font-weight:700; color:#1e293b;">Diploma: Financial Accounting, June 2016</div>
            <div style="font-size:5.8px; color:#64748b; margin-bottom:5px;">Oxford Business Institute & Oxford School of English, New Delhi, India</div>

            <div style="display:flex; align-items:center; gap:4px; font-size:7.5px; font-weight:800; color:#1e293b; text-transform:uppercase; margin-bottom:2px;">
              <span style="font-size:8px; color:{color};">◆</span> Work History
            </div>
            <div style="font-size:6.8px; font-weight:700; color:#1e293b;">Retail Sales Associate (07/2016 - Current)</div>
            <div style="font-size:5.8px; color:#64748b;">ABC Store, New Delhi</div>
            <div style="font-size:5.8px; color:#475569; line-height:1.25; margin-bottom:4px; padding-left:2px;">
              <div>• Controlled merchandising and boosted add-on revenue by ₹8,000/mo.</div>
              <div>• Promoted high customer satisfaction and store loyalty.</div>
            </div>

            <div style="font-size:6.8px; font-weight:700; color:#1e293b;">Barista (01/2015 - 06/2016)</div>
            <div style="font-size:5.8px; color:#64748b;">Starbucks - New Delhi</div>
            <div style="font-size:5.8px; color:#475569; line-height:1.25; padding-left:2px;">
              <div>• Created over 60 drinks per hour with zero transaction errors.</div>
            </div>
          </div>
        </div>
        """

    # 5. GENERIC MODERN FORMAT FOR ALL OTHER TEMPLATES
    else:
        inner_html = f"""
        <div style="height:100%; width:100%; background:#ffffff; padding:12px; box-sizing:border-box;">
          <div style="display:flex; justify-content:space-between; align-items:baseline; border-bottom:2px solid {color}; padding-bottom:4px; margin-bottom:6px;">
            <span style="font-size:11px; font-weight:800; color:{color};">{tpl['name']}</span>
            <span style="font-size:6px; color:#64748b;">[{tpl['badge']}]</span>
          </div>
          <div style="font-size:7px; font-weight:700; color:#1e293b; margin-bottom:2px;">{name} — {tpl['category']}</div>
          <div style="font-size:6px; color:#64748b; margin-bottom:6px;">New Delhi, India | +91 97170 54977 | candidate@sample.com</div>

          <div style="font-size:7.5px; font-weight:800; color:{color}; text-transform:uppercase; margin-bottom:2px;">Summary</div>
          <div style="font-size:6.5px; color:#475569; line-height:1.2; margin-bottom:6px;">{tpl['description'][:95]}...</div>

          <div style="font-size:7.5px; font-weight:800; color:{color}; text-transform:uppercase; margin-bottom:2px;">Core Experience</div>
          <div style="font-size:6.5px; color:#334155; line-height:1.25;">
            <div>• Led cross-functional initiatives delivering high performance.</div>
            <div>• Engineered scalable frameworks with verified industry metrics.</div>
          </div>
        </div>
        """

    return f"""
    <div style="position:relative; width:100%; height:320px; border-radius:6px; overflow:hidden; {selected_border} transition:all 0.2s ease-in-out; margin-bottom:6px; background:#ffffff;">
      {selected_badge}
      {inner_html}
    </div>
    """


# ---------------------------------------------------------------------------
# FULL-SIZE INTERACTIVE LIVE HTML PREVIEW BUILDER
# ---------------------------------------------------------------------------
def render_template_html(profile: dict, template_id: str = "sidebar_modern", custom_accent_hex: str = "") -> str:
    """Render a full-size formatted resume preview card matching the selected format."""
    tpl = get_template(template_id)
    accent = custom_accent_hex if custom_accent_hex and custom_accent_hex != "#0284C7_rainbow" else tpl["accent_hex"]
    font_fam = tpl.get("font_family_css", "'Inter', sans-serif")
    name = profile.get("name", "Candidate Name")

    contacts = [profile.get("email"), profile.get("phone"), profile.get("location")]
    contacts += [profile.get(k) for k in ("linkedin", "github") if profile.get(k)]
    contacts = [c for c in contacts if c]

    # A. TWO-COLUMN SIDEBAR LAYOUT
    if template_id == "sidebar_modern":
        skills_html = ""
        for cat, items in profile.get("skills", {}).items():
            skills_html += f"""<div style="font-size:0.8rem; font-weight:700; margin-top:8px; opacity:0.95;">{cat}</div>"""
            skills_html += "".join(f"""<div style="font-size:0.78rem; opacity:0.9; margin-left:6px;">• {it}</div>""" for it in items)

        contact_html = "".join(f"""<div style="margin-bottom:4px; font-size:0.8rem; opacity:0.95;">• {c}</div>""" for c in contacts)

        exp_html = ""
        for e in profile.get("experience", []):
            exp_html += f"""
            <div style="margin-bottom:14px;">
              <div style="display:flex; justify-content:space-between; align-items:baseline;">
                <span style="font-weight:700; color:#0f172a; font-size:0.95rem;">{e.get('heading', '')}</span>
                <span style="font-size:0.82rem; font-style:italic; color:#64748b;">{e.get('date', '')}</span>
              </div>
              {f'<div style="font-size:0.84rem; font-style:italic; color:#475569; margin-bottom:4px;">{e["sub"]}</div>' if e.get('sub') else ''}
              <ul style="margin:4px 0 0 16px; padding:0; color:#334155; font-size:0.88rem;">
            """
            for b in e.get("bullets", []):
                exp_html += f"""<li style="margin-bottom:3px;">{b}</li>"""
            exp_html += "</ul></div>"

        edu_html = ""
        for ed in profile.get("education", []):
            edu_html += f"""
            <div style="margin-bottom:10px;">
              <div style="display:flex; justify-content:space-between; align-items:baseline;">
                <span style="font-weight:700; color:#0f172a; font-size:0.92rem;">{ed.get('heading', '')}</span>
                <span style="font-size:0.82rem; font-style:italic; color:#64748b;">{ed.get('date', '')}</span>
              </div>
              {f'<div style="font-size:0.84rem; color:#475569;">{ed["sub"]}</div>' if ed.get('sub') else ''}
            </div>
            """

        return f"""
        <div style="font-family:{font_fam}; background:#ffffff; color:#1e293b; border-radius:10px; border:1px solid #e2e8f0; box-shadow:0 4px 20px rgba(0,0,0,0.08); max-width:840px; margin:0 auto; overflow:hidden; display:flex;">
          <!-- Left Sidebar -->
          <div style="width:34%; background:{accent}; color:#ffffff; padding:28px 20px; box-sizing:border-box;">
            <div style="width:58px; height:58px; background:rgba(255,255,255,0.22); border-radius:50%; display:flex; align-items:center; justify-content:center; margin:0 auto 12px auto; border:2px solid rgba(255,255,255,0.4); font-size:26px;">
              👤
            </div>
            <div style="font-size:1.35rem; font-weight:800; text-align:center; line-height:1.15; color:#ffffff;">{name}</div>
            <div style="font-size:0.85rem; opacity:0.88; text-align:center; margin-top:3px; margin-bottom:18px;">Professional Profile</div>

            <div style="font-size:0.82rem; font-weight:800; border-bottom:1px solid rgba(255,255,255,0.35); padding-bottom:3px; margin-bottom:8px; text-transform:uppercase; letter-spacing:0.04em;">Contact Info</div>
            <div style="margin-bottom:18px;">{contact_html}</div>

            <div style="font-size:0.82rem; font-weight:800; border-bottom:1px solid rgba(255,255,255,0.35); padding-bottom:3px; margin-bottom:8px; text-transform:uppercase; letter-spacing:0.04em;">Skills</div>
            <div>{skills_html}</div>
          </div>
          <!-- Right Body -->
          <div style="width:66%; background:#ffffff; padding:28px 24px; box-sizing:border-box;">
            {f'<div style="font-size:0.88rem; font-weight:800; text-transform:uppercase; color:{accent}; border-bottom:2px solid {accent}; padding-bottom:3px; margin-bottom:8px;">Professional Summary</div><p style="margin:0 0 16px 0; font-size:0.9rem; color:#334155; line-height:1.45;">{profile["summary"]}</p>' if profile.get("summary") else ''}

            <div style="font-size:0.88rem; font-weight:800; text-transform:uppercase; color:{accent}; border-bottom:2px solid {accent}; padding-bottom:3px; margin-bottom:10px;">Work History</div>
            {exp_html}

            <div style="font-size:0.88rem; font-weight:800; text-transform:uppercase; color:{accent}; border-bottom:2px solid {accent}; padding-bottom:3px; margin-bottom:10px; margin-top:16px;">Education</div>
            {edu_html}
          </div>
        </div>
        """

    # B. CLASSIC CENTERED / TOP BANNER / OTHER FORMATS
    contact_str = " &nbsp;·&nbsp; ".join(contacts)
    border_decor = f"border-bottom: 2px solid {accent}; padding-bottom: 4px; margin-bottom: 10px;"

    html_parts = [
        f"""
        <div style="font-family: {font_fam}; background: #ffffff; color: #1e293b; padding: 32px 36px; border-radius: 10px; border: 1px solid #e2e8f0; box-shadow: 0 4px 20px rgba(0,0,0,0.08); max-width: 820px; margin: 0 auto; line-height: 1.5; font-size: 0.92rem;">
          <div style="text-align: center; margin-bottom: 18px;">
            <div style="font-size: 1.85rem; font-weight: 800; color: {accent}; letter-spacing: -0.01em;">{name}</div>
            <div style="font-size: 0.86rem; color: #64748b; margin-top: 4px;">{contact_str}</div>
          </div>
        """
    ]

    if profile.get("summary"):
        html_parts.append(
            f"""
            <div style="margin-bottom: 16px;">
              <div style="font-size: 0.88rem; font-weight: 700; text-transform: uppercase; color: {accent}; {border_decor}">Professional Summary</div>
              <p style="margin: 0; color: #334155; font-size: 0.9rem;">{profile['summary']}</p>
            </div>
            """
        )

    if profile.get("skills"):
        html_parts.append(
            f"""
            <div style="margin-bottom: 16px;">
              <div style="font-size: 0.88rem; font-weight: 700; text-transform: uppercase; color: {accent}; {border_decor}">Skills</div>
            """
        )
        for cat, items in profile["skills"].items():
            html_parts.append(
                f"""<div style="margin-bottom: 3px;"><strong style="color: #0f172a;">{cat}:</strong> <span style="color: #475569;">{", ".join(items)}</span></div>"""
            )
        html_parts.append("</div>")

    if profile.get("experience"):
        html_parts.append(
            f"""
            <div style="margin-bottom: 16px;">
              <div style="font-size: 0.88rem; font-weight: 700; text-transform: uppercase; color: {accent}; {border_decor}">Work History / Experience</div>
            """
        )
        for e in profile["experience"]:
            html_parts.append(
                f"""
                <div style="margin-bottom: 12px;">
                  <div style="display: flex; justify-content: space-between; align-items: baseline;">
                    <span style="font-weight: 700; color: #0f172a; font-size: 0.94rem;">{e.get('heading', '')}</span>
                    <span style="font-size: 0.82rem; font-style: italic; color: #64748b;">{e.get('date', '')}</span>
                  </div>
                  {f'<div style="font-size: 0.84rem; font-style: italic; color: #475569; margin-bottom: 4px;">{e["sub"]}</div>' if e.get('sub') else ''}
                  <ul style="margin: 4px 0 0 16px; padding: 0; color: #334155;">
                """
            )
            for b in e.get("bullets", []):
                html_parts.append(f"""<li style="margin-bottom: 3px;">{b}</li>""")
            html_parts.append("</ul></div>")
        html_parts.append("</div>")

    if profile.get("education"):
        html_parts.append(
            f"""
            <div style="margin-bottom: 16px;">
              <div style="font-size: 0.88rem; font-weight: 700; text-transform: uppercase; color: {accent}; {border_decor}">Education</div>
            """
        )
        for ed in profile["education"]:
            html_parts.append(
                f"""
                <div style="margin-bottom: 8px;">
                  <div style="display: flex; justify-content: space-between; align-items: baseline;">
                    <span style="font-weight: 700; color: #0f172a;">{ed.get('heading', '')}</span>
                    <span style="font-size: 0.82rem; font-style: italic; color: #64748b;">{ed.get('date', '')}</span>
                  </div>
                  {f'<div style="font-size: 0.84rem; color: #475569;">{ed["sub"]}</div>' if ed.get('sub') else ''}
                </div>
                """
            )
        html_parts.append("</div>")

    html_parts.append("</div>")
    return "".join(html_parts)


def get_template_preview(template_id: str, accent_hex: str = "#0284C7") -> bytes:
    """Returns in-memory PNG bytes for Streamlit st.image (100% reliable, no disk dependencies, no HTML code)."""
    import io
    import os
    try:
        from PIL import Image, ImageDraw, ImageFont
        accent_rgb = hex_to_rgb(accent_hex)
        W, H = 480, 660

        def get_f(name='arial.ttf', size=12):
            nl = name.lower()
            is_bold = 'bd' in nl or 'bold' in nl
            is_serif = 'times' in nl or 'georgia' in nl or 'serif' in nl
            if is_serif and is_bold:
                linux_fonts = ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf']
            elif is_serif:
                linux_fonts = ['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf']
            elif is_bold:
                linux_fonts = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']
            else:
                linux_fonts = ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf']
            for candidate in [name, *linux_fonts, 'Arial.ttf', 'calibri.ttf', 'DejaVuSans.ttf', 'times.ttf', 'Times.ttf']:
                try:
                    return ImageFont.truetype(candidate, size)
                except Exception:
                    continue
            try:
                return ImageFont.load_default(size=size)
            except TypeError:
                return ImageFont.load_default()

        def draw_avatar(draw, x, y, w, h, is_circle=False):
            if is_circle:
                draw.ellipse([x, y, x + w, y + h], fill=(226, 232, 240), outline=(255, 255, 255), width=2)
            else:
                draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=(226, 232, 240), outline=(255, 255, 255), width=1)
            draw.ellipse([x + w*0.25, y + h*0.14, x + w*0.75, y + h*0.75], fill=(71, 85, 105))
            draw.rectangle([x + w*0.42, y + h*0.5, x + w*0.58, y + h*0.68], fill=(203, 213, 225))
            draw.ellipse([x + w*0.32, y + h*0.26, x + w*0.68, y + h*0.58], fill=(248, 250, 252))
            draw.chord([x + w*0.28, y + h*0.18, x + w*0.72, y + h*0.44], start=180, end=360, fill=(51, 65, 85))
            draw.pieslice([x + w*0.1, y + h*0.62, x + w*0.9, y + h*1.15], start=180, end=360, fill=(100, 116, 139))

        f_body = get_f('arial.ttf', 9)
        f_bold = get_f('arialbd.ttf', 10)
        f_head = get_f('arialbd.ttf', 12)
        f_gray = get_f('arial.ttf', 9)
        f_serif_title = get_f('timesbd.ttf', 18)
        f_serif_sub = get_f('times.ttf', 10)

        img = Image.new('RGB', (W, H), (255, 255, 255))
        d = ImageDraw.Draw(img)

        if template_id == 'sidebar_modern':
            side_w = 160
            d.rectangle([0, 0, side_w, H], fill=accent_rgb)
            draw_avatar(d, 45, 25, 70, 70, is_circle=True)
            d.text((80, 105), 'Saanvi Patel', fill=(255, 255, 255), font=get_f('arialbd.ttf', 16), anchor='mm')
            d.text((80, 125), 'Profession', fill=(220, 230, 245), font=get_f('arial.ttf', 10), anchor='mm')
            d.line([15, 142, side_w - 15, 142], fill=(255, 255, 255, 100), width=1)
            d.text((15, 150), 'CONTACT', fill=(255, 255, 255), font=get_f('arialbd.ttf', 11))
            d.text((15, 170), 'New Delhi, India 110014\n+91 97170 54977\nsaanvipatel@sample.in', fill=(235, 245, 255), font=f_gray, spacing=5)
            d.line([15, 235, side_w - 15, 235], fill=(255, 255, 255, 100), width=1)
            d.text((15, 245), 'SKILLS', fill=(255, 255, 255), font=get_f('arialbd.ttf', 11))
            skills = ['• Stock opening & closing', '• Sales expertise', '• Accurate Money Handling', '• Store Merchandising', '• Loss prevention']
            d.text((15, 268), '\n'.join(skills), fill=(235, 245, 255), font=f_gray, spacing=6)
            rx = 180
            d.text((rx, 25), 'Education', fill=accent_rgb, font=get_f('arialbd.ttf', 13))
            d.text((rx, 50), 'June 2016   Diploma: Financial Accounting', fill=(15, 23, 42), font=f_bold)
            d.text((rx, 68), 'Oxford Business Institute, New Delhi', fill=(100, 116, 139), font=f_gray)
            d.rectangle([rx, 90, rx + 285, 165], fill=(248, 250, 252))
            d.line([rx, 90, rx, 165], fill=accent_rgb, width=3)
            sum_text = 'Motivated Sales Associate with 5 years of experience boosting sales\nand customer loyalty through individualized service. Resourceful expert\nat training customer needs and meeting sales quotas.'
            d.text((rx + 10, 98), sum_text, fill=(71, 85, 105), font=f_body, spacing=5)
            d.text((rx, 185), 'Work History', fill=accent_rgb, font=get_f('arialbd.ttf', 13))
            d.text((rx, 210), '2016-07 - Current   Retail Sales Associate', fill=(15, 23, 42), font=f_bold)
            d.text((rx, 228), 'ABC Store, New Delhi', fill=(100, 116, 139), font=f_gray)
            w1 = ['• Effectively upsold products by introducing accessories, adding', '  ₹8,000 to average monthly sales volume.', '• Maintained 95%+ positive customer feedback and store loyalty.']
            d.text((rx + 5, 248), '\n'.join(w1), fill=(51, 65, 85), font=f_body, spacing=5)
            d.text((rx, 335), '2015-01 - 2016-06   Barista', fill=(15, 23, 42), font=f_bold)
            d.text((rx, 353), 'Starbucks - New Delhi', fill=(100, 116, 139), font=f_gray)
            w2 = ['• Created over 60 drinks per hour with top satisfaction scores.', '• Handled peak transactions with zero error.']
            d.text((rx + 5, 372), '\n'.join(w2), fill=(51, 65, 85), font=f_body, spacing=5)

        elif template_id in ('classic_serif', 'classic_ats'):
            d.text((W // 2, 36), 'SAANVI PATEL', fill=(17, 24, 39), font=f_serif_title, anchor='mm')
            d.text((W // 2, 54), 'PROFESSION', fill=(75, 85, 99), font=f_serif_sub, anchor='mm')
            d.line([30, 68, W - 30, 68], fill=(156, 163, 175), width=1)
            d.text((W // 2, 79), 'New Delhi, India 110014 | +91 97170 54977 | saanvipatel@sample.in', fill=(107, 114, 128), font=f_gray, anchor='mm')
            d.line([30, 90, W - 30, 90], fill=(209, 213, 219), width=1)

            # Education
            d.text((W // 2, 108), 'EDUCATION', fill=(17, 24, 39), font=f_bold, anchor='mm')
            d.line([30, 117, W - 30, 117], fill=(229, 231, 235), width=1)
            d.text((32, 126), 'Diploma: Financial Accounting, June 2016', fill=(17, 24, 39), font=f_bold)
            d.text((32, 140), 'Oxford Business Institute & Oxford School of English — New Delhi, India', fill=(75, 85, 99), font=f_body)

            # Professional Summary
            d.text((W // 2, 168), 'PROFESSIONAL SUMMARY', fill=(17, 24, 39), font=f_bold, anchor='mm')
            d.line([30, 177, W - 30, 177], fill=(229, 231, 235), width=1)
            sum_lines = [
                'Motivated Sales Associate with 5 years of experience boosting sales and customer loyalty through',
                'individualized service. Resourceful expert at training customer needs, directing to desirable merchandise',
                'and upselling to meet sales quotas. Committed to strengthening customer experience with positivity and',
                'professionalism when answering inquiries and processing sales.'
            ]
            d.text((32, 185), '\n'.join(sum_lines), fill=(55, 65, 81), font=f_body, spacing=3)

            # Skills (2 columns)
            d.text((W // 2, 255), 'SKILLS', fill=(17, 24, 39), font=f_bold, anchor='mm')
            d.line([30, 264, W - 30, 264], fill=(229, 231, 235), width=1)
            sk_col1 = ['• Stock opening and closing', '• Accurate Money Handling', '• Loss prevention']
            sk_col2 = ['• Sales expertise', '• Store Merchandising', '• Product promotions']
            d.text((45, 272), '\n'.join(sk_col1), fill=(55, 65, 81), font=f_body, spacing=4)
            d.text((260, 272), '\n'.join(sk_col2), fill=(55, 65, 81), font=f_body, spacing=4)

            # Work History
            d.text((W // 2, 340), 'WORK HISTORY', fill=(17, 24, 39), font=f_bold, anchor='mm')
            d.line([30, 349, W - 30, 349], fill=(229, 231, 235), width=1)
            d.text((32, 358), 'Retail Sales Associate (07/2016 - Current)', fill=(17, 24, 39), font=f_bold)
            d.text((32, 372), 'ABC Store — New Delhi', fill=(75, 85, 99), font=f_body)
            wh1 = [
                '• Effectively upsold products by introducing accessories and other add-ons, adding ₹8000 to average',
                '  monthly sales.',
                '• Operated point-of-sale systems with 100% accuracy and handled customer requests with speed.'
            ]
            d.text((35, 388), '\n'.join(wh1), fill=(55, 65, 81), font=f_body, spacing=3)

            d.text((32, 432), 'Barista (01/2015 - 06/2016)', fill=(17, 24, 39), font=f_bold)
            d.text((32, 446), 'Starbucks — New Delhi', fill=(75, 85, 99), font=f_body)
            wh2 = [
                '• Created over 60 drinks per hour with consistently positive customer satisfaction scores.',
                '• Upheld baked goods and menu alerts with beverages, increasing store sales by ₹5000 per month.'
            ]
            d.text((35, 462), '\n'.join(wh2), fill=(55, 65, 81), font=f_body, spacing=3)

        elif template_id == 'top_banner':
            b_h = 135
            d.rectangle([0, 0, W, b_h], fill=accent_rgb)
            draw_avatar(d, 375, 18, 80, 98, is_circle=False)
            d.text((25, 20), 'Saanvi Patel', fill=(255, 255, 255), font=get_f('arialbd.ttf', 22))
            d.text((25, 48), 'Profession', fill=(240, 255, 230), font=get_f('arial.ttf', 12))
            d.text((25, 72), '📍 New Delhi, India 110014\n📞 +91 97170 54977\n✉️ saanvipatel@sample.in', fill=(255, 255, 255), font=f_gray, spacing=4)
            d.text((25, 155), '●  Education', fill=accent_rgb, font=f_head)
            d.text((25, 178), 'Diploma: Financial Accounting', fill=(15, 23, 42), font=f_bold)
            d.text((25, 195), 'Oxford Business Institute, New Delhi (June 2016)', fill=(100, 116, 139), font=f_gray)
            d.text((25, 230), '●  Professional Summary', fill=accent_rgb, font=f_head)
            d.text((25, 252), 'Motivated Sales Associate with 5 years of experience boosting sales\nand customer loyalty through individualized service.', fill=(51, 65, 85), font=f_body, spacing=4)
            d.text((25, 315), '●  Work History', fill=accent_rgb, font=f_head)
            d.text((25, 340), 'Retail Sales Associate (07/2016 - Current)', fill=(15, 23, 42), font=f_bold)
            d.text((25, 357), 'ABC Store, New Delhi', fill=(100, 116, 139), font=f_gray)
            d.text((30, 375), '• Boosted monthly sales volume by ₹8,000 via accessories.\n• Maintained 95%+ positive customer loyalty.', fill=(51, 65, 85), font=f_body, spacing=5)

        elif template_id in ('executive_header', 'executive_suite'):
            b_h = 135
            d.rectangle([0, 0, W, b_h], fill=(38, 43, 48))
            draw_avatar(d, 375, 18, 80, 98, is_circle=False)
            d.line([0, b_h, W, b_h], fill=accent_rgb, width=3)
            d.text((25, 20), 'Saanvi Patel', fill=(255, 255, 255), font=get_f('arialbd.ttf', 22))
            d.text((25, 48), 'Profession', fill=(203, 213, 225), font=get_f('arial.ttf', 12))
            d.text((25, 72), 'Address: New Delhi, India 110014\nPhone: +91 97170 54977\nEmail: saanvipatel@sample.in', fill=(226, 232, 240), font=f_gray, spacing=4)
            d.text((25, 155), '◆  Education', fill=(15, 23, 42), font=f_head)
            d.text((25, 178), 'Diploma: Financial Accounting, June 2016', fill=(15, 23, 42), font=f_bold)
            d.text((25, 195), 'Oxford Business Institute, New Delhi', fill=(100, 116, 139), font=f_gray)
            d.text((25, 230), '◆  Professional Summary', fill=(15, 23, 42), font=f_head)
            d.text((25, 252), 'Motivated Sales Associate with 5 years of experience boosting sales\nand customer loyalty through individualized service.', fill=(51, 65, 85), font=f_body, spacing=4)
            d.text((25, 315), '◆  Work History', fill=(15, 23, 42), font=f_head)
            d.text((25, 340), 'Retail Sales Associate (07/2016 - Current)', fill=(15, 23, 42), font=f_bold)
            d.text((25, 357), 'ABC Store, New Delhi', fill=(100, 116, 139), font=f_gray)
            d.text((30, 375), '• Controlled merchandising and boosted store revenue by ₹8,000/mo.\n• Promoted high customer satisfaction and store loyalty.', fill=(51, 65, 85), font=f_body, spacing=5)

        else:
            tpl = get_template(template_id)
            prof = get_dummy_profile(template_id)
            header_layout = tpl.get("header_layout", "left")
            rule_style = tpl.get("rule_style", "solid")
            is_serif = tpl.get("font_family_pdf", "Helvetica") == "Times"
            f_title = get_f('timesbd.ttf' if is_serif else 'arialbd.ttf', 17)
            f_sub = get_f('timesi.ttf' if is_serif else 'arial.ttf', 9.5)
            f_sec = get_f('timesbd.ttf' if is_serif else 'arialbd.ttf', 10.5)
            f_item = get_f('timesbd.ttf' if is_serif else 'arialbd.ttf', 9.5)
            f_txt = get_f('times.ttf' if is_serif else 'arial.ttf', 8.5)
            f_sm = get_f('arial.ttf', 8)

            def wrap_lines(text, max_chars=74):
                words = (text or "").split()
                lines, cur = [], ""
                for w in words:
                    if len(cur) + len(w) + 1 <= max_chars:
                        cur = f"{cur} {w}".strip()
                    else:
                        if cur:
                            lines.append(cur)
                        cur = w
                if cur:
                    lines.append(cur)
                return lines

            def draw_sec_hdr(y_pos, label, color=accent_rgb, pad=26):
                if rule_style == "pill":
                    d.rounded_rectangle([pad, y_pos, W - pad, y_pos + 18], radius=4, fill=(
                        min(255, color[0] + 215), min(255, color[1] + 215), min(255, color[2] + 215)
                    ))
                    d.text((pad + 7, y_pos + 3), label, fill=color, font=f_sec)
                    return y_pos + 24
                d.text((pad, y_pos), label, fill=color, font=f_sec)
                ly = y_pos + 15
                if rule_style == "thick":
                    d.line([pad, ly, W - pad, ly], fill=color, width=2)
                elif rule_style == "thin":
                    d.line([pad, ly, W - pad, ly], fill=(30, 41, 59), width=1)
                elif rule_style == "double":
                    d.line([pad, ly, W - pad, ly], fill=color, width=1)
                    d.line([pad, ly + 2, W - pad, ly + 2], fill=color, width=1)
                else:
                    d.line([pad, ly, W - pad, ly], fill=color, width=1)
                return ly + 6

            if header_layout == "soft_sidebar":
                side_w = 158
                tint = (
                    min(255, int(accent_rgb[0] * 0.10 + 235)),
                    min(255, int(accent_rgb[1] * 0.10 + 240)),
                    min(255, int(accent_rgb[2] * 0.10 + 244)),
                )
                d.rectangle([0, 0, side_w, H], fill=tint)
                d.line([side_w, 0, side_w, H], fill=accent_rgb, width=2)
                d.text((16, 26), prof.get("name", "Candidate"), fill=(15, 23, 42), font=get_f('arialbd.ttf', 15))
                if prof.get("headline"):
                    for idx, hl in enumerate(wrap_lines(prof["headline"], 22)[:2]):
                        d.text((16, 48 + idx * 12), hl, fill=accent_rgb, font=f_sm)
                d.text((16, 86), 'CONTACT', fill=accent_rgb, font=f_sec)
                d.line([16, 101, side_w - 14, 101], fill=accent_rgb, width=1)
                c_lines = [prof.get("location", ""), prof.get("phone", ""), prof.get("email", "")]
                d.text((16, 108), '\n'.join([c[:24] for c in c_lines if c]), fill=(51, 65, 85), font=f_sm, spacing=5)
                d.text((16, 175), 'SKILLS', fill=accent_rgb, font=f_sec)
                d.line([16, 190, side_w - 14, 190], fill=accent_rgb, width=1)
                sy = 198
                for cat, items in list(prof.get("skills", {}).items())[:3]:
                    d.text((16, sy), cat[:22], fill=(15, 23, 42), font=f_bold)
                    sy += 14
                    for it in items[:4]:
                        d.text((20, sy), f"• {it[:21]}", fill=(51, 65, 85), font=f_sm)
                        sy += 12
                    sy += 6

                rx = side_w + 18
                rw = W - rx - 18
                ry = 26
                d.text((rx, ry), 'PROFESSIONAL SUMMARY', fill=accent_rgb, font=f_sec)
                d.line([rx, ry + 14, rx + rw, ry + 14], fill=accent_rgb, width=2)
                ry += 22
                for ln in wrap_lines(prof.get("summary", ""), 44)[:4]:
                    d.text((rx, ry), ln, fill=(51, 65, 85), font=f_txt)
                    ry += 12
                ry += 10
                d.text((rx, ry), 'EXPERIENCE', fill=accent_rgb, font=f_sec)
                d.line([rx, ry + 14, rx + rw, ry + 14], fill=accent_rgb, width=2)
                ry += 22
                for e in prof.get("experience", [])[:2]:
                    d.text((rx, ry), e.get("heading", "")[:40], fill=(15, 23, 42), font=f_item)
                    ry += 13
                    if e.get("date"):
                        d.text((rx, ry), e["date"], fill=(100, 116, 139), font=f_sm)
                        ry += 12
                    for b in e.get("bullets", [])[:2]:
                        for ln in wrap_lines(f"• {b}", 44)[:2]:
                            d.text((rx + 4, ry), ln, fill=(51, 65, 85), font=f_txt)
                            ry += 11
                    ry += 8
                if prof.get("education"):
                    d.text((rx, ry), 'EDUCATION', fill=accent_rgb, font=f_sec)
                    d.line([rx, ry + 14, rx + rw, ry + 14], fill=accent_rgb, width=2)
                    ry += 22
                    ed = prof["education"][0]
                    d.text((rx, ry), ed.get("heading", "")[:42], fill=(15, 23, 42), font=f_item)
                    if ed.get("sub"):
                        d.text((rx, ry + 13), ed["sub"][:44], fill=(100, 116, 139), font=f_sm)
            else:
                y = 24
                if header_layout == "word_center":
                    d.text((W // 2, y + 6), prof.get("name", "CANDIDATE").upper(), fill=(15, 23, 42), font=get_f('arialbd.ttf', 18), anchor='mm')
                    y += 22
                    if prof.get("headline"):
                        d.text((W // 2, y), prof["headline"], fill=accent_rgb, font=get_f('arialbd.ttf', 10), anchor='mm')
                        y += 15
                    c1 = "  •  ".join([x for x in (prof.get("location"), prof.get("phone"), prof.get("email")) if x])
                    d.text((W // 2, y), c1[:82], fill=(55, 65, 81), font=f_sm, anchor='mm')
                    y += 13
                    links = []
                    if prof.get("github"):
                        links.append(f"GitHub: {prof['github']}")
                    if prof.get("linkedin"):
                        links.append(f"LinkedIn: {prof['linkedin']}")
                    if links:
                        d.text((W // 2, y), "  •  ".join(links)[:82], fill=accent_rgb, font=f_sm, anchor='mm')
                        y += 12
                    d.line([26, y + 2, W - 26, y + 2], fill=accent_rgb, width=2)
                    y += 10
                elif header_layout == "center":
                    d.text((W // 2, y + 6), prof.get("name", "Candidate").upper(), fill=accent_rgb, font=f_title, anchor='mm')
                    y += 21
                    if prof.get("headline"):
                        d.text((W // 2, y), prof["headline"], fill=(55, 65, 81), font=f_sub, anchor='mm')
                        y += 14
                    c_line = " | ".join([x for x in (prof.get("location"), prof.get("phone"), prof.get("email")) if x])
                    d.text((W // 2, y), c_line[:80], fill=(75, 85, 99), font=f_sm, anchor='mm')
                    y += 12
                    d.line([26, y + 2, W - 26, y + 2], fill=accent_rgb, width=1)
                    y += 9
                elif header_layout == "split":
                    d.rectangle([0, 0, W, 6], fill=accent_rgb)
                    y = 20
                    d.text((26, y), prof.get("name", "Candidate"), fill=accent_rgb, font=f_title)
                    d.text((W - 26, y + 4), prof.get("location", ""), fill=(75, 85, 99), font=f_sm, anchor='ra')
                    y += 22
                    d.text((26, y), f"{prof.get('email', '')}  |  {prof.get('phone', '')}", fill=(55, 65, 81), font=f_sm)
                    y += 14
                    d.line([26, y, W - 26, y], fill=accent_rgb, width=1)
                    y += 10
                else:
                    d.rectangle([0, 0, W, 6], fill=accent_rgb)
                    y = 18
                    d.text((26, y), prof.get("name", "Candidate"), fill=(15, 23, 42), font=f_title)
                    y += 21
                    if prof.get("headline"):
                        d.text((26, y), prof["headline"], fill=accent_rgb, font=get_f('arialbd.ttf', 9.5))
                        y += 14
                    c_line = "  •  ".join([x for x in (prof.get("email"), prof.get("phone"), prof.get("location"), prof.get("github")) if x])
                    d.text((26, y), c_line[:82], fill=(71, 85, 105), font=f_sm)
                    y += 14

                # Summary
                if prof.get("summary"):
                    y = draw_sec_hdr(y, "PROFESSIONAL SUMMARY")
                    for ln in wrap_lines(prof["summary"], 76)[:3]:
                        d.text((26, y), ln, fill=(51, 65, 85), font=f_txt)
                        y += 11
                    y += 6

                # Order: skills_first puts skills & projects first; word_ats_pro puts skills & projects before experience
                order = ("skills", "projects", "experience", "education") if template_id in ("word_ats_pro", "skills_first_modern") else ("skills", "experience", "projects", "education")
                for sec_key in order:
                    if y > H - 65:
                        break
                    if sec_key == "skills" and prof.get("skills"):
                        y = draw_sec_hdr(y, "TECHNICAL SKILLS" if template_id in ("word_ats_pro", "modern_tech", "data_science_ai", "faang_minimal") else "CORE SKILLS")
                        for cat, items in list(prof["skills"].items())[:4]:
                            line = f"{cat}: {', '.join(items)}"
                            for ln in wrap_lines(line, 76)[:1]:
                                d.text((26, y), ln, fill=(30, 41, 59), font=f_txt)
                                y += 11
                        y += 6
                    elif sec_key == "projects" and prof.get("projects"):
                        hdr = "AI / ML & SOFTWARE PROJECTS" if template_id == "word_ats_pro" else "PROJECTS"
                        y = draw_sec_hdr(y, hdr)
                        for pr in prof["projects"][:2]:
                            d.text((26, y), pr.get("heading", "")[:62], fill=(15, 23, 42), font=f_item)
                            if pr.get("date"):
                                d.text((W - 26, y + 1), pr["date"][:28], fill=accent_rgb, font=f_sm, anchor='ra')
                            y += 12
                            for b in pr.get("bullets", [])[:2]:
                                for ln in wrap_lines(f"• {b}", 74)[:2]:
                                    d.text((32, y), ln, fill=(51, 65, 85), font=f_txt)
                                    y += 11
                            y += 4
                        y += 4
                    elif sec_key == "experience" and prof.get("experience"):
                        y = draw_sec_hdr(y, "EXPERIENCE")
                        for e in prof["experience"][:2]:
                            d.text((26, y), e.get("heading", "")[:56], fill=(15, 23, 42), font=f_item)
                            if e.get("date"):
                                d.text((W - 26, y + 1), e["date"], fill=(100, 116, 139), font=f_sm, anchor='ra')
                            y += 12
                            if e.get("sub"):
                                d.text((26, y), e["sub"][:66], fill=(100, 116, 139), font=f_sm)
                                y += 11
                            for b in e.get("bullets", [])[:2]:
                                for ln in wrap_lines(f"• {b}", 74)[:2]:
                                    d.text((32, y), ln, fill=(51, 65, 85), font=f_txt)
                                    y += 11
                            y += 4
                        y += 4
                    elif sec_key == "education" and prof.get("education"):
                        y = draw_sec_hdr(y, "EDUCATION")
                        for ed in prof["education"][:2]:
                            d.text((26, y), ed.get("heading", "")[:56], fill=(15, 23, 42), font=f_item)
                            if ed.get("date"):
                                d.text((W - 26, y + 1), ed["date"], fill=(100, 116, 139), font=f_sm, anchor='ra')
                            y += 12
                            if ed.get("sub"):
                                d.text((26, y), ed["sub"][:68], fill=(100, 116, 139), font=f_sm)
                                y += 11
                        y += 4

                if y < H - 42 and (prof.get("certifications") or prof.get("languages")):
                    hdr = "CERTIFICATIONS & LANGUAGES" if prof.get("languages") else "CERTIFICATIONS"
                    y = draw_sec_hdr(y, hdr)
                    if prof.get("certifications"):
                        d.text((26, y), f"Certifications: {' • '.join(prof['certifications'])}"[:76], fill=(51, 65, 85), font=f_txt)
                        y += 11
                    if prof.get("languages"):
                        d.text((26, y), f"Languages: {' • '.join(prof['languages'])}"[:76], fill=(51, 65, 85), font=f_txt)

        buf = io.BytesIO()
        img.save(buf, format='PNG')
        return buf.getvalue()

    except Exception:
        fallback_img = Image.new('RGB', (480, 660), (255, 255, 255))
        d_fb = ImageDraw.Draw(fallback_img)
        d_fb.rectangle([0, 0, 480, 80], fill=(2, 132, 199))
        d_fb.text((240, 40), 'Resume Template', fill=(255, 255, 255), anchor='mm')
        buf = io.BytesIO()
        fallback_img.save(buf, format='PNG')
        return buf.getvalue()
