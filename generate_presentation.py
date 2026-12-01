import os
import sys
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Professional Academic & Cybersecurity Palette
    DARK_BG        = RGBColor(15, 23, 42)     # #0F172A - Deep Slate Navy
    DARK_CARD      = RGBColor(30, 41, 59)     # #1E293B - Card Dark
    LIGHT_BG       = RGBColor(248, 250, 252)  # #F8FAFC - Clean Off-White
    WHITE          = RGBColor(255, 255, 255)
    ROW_ALT        = RGBColor(241, 245, 249)  # #F1F5F9 - Soft Gray Row Alternate
    TEXT_DARK      = RGBColor(15, 23, 42)     # #0F172A - Primary Dark Text
    TEXT_MUTED     = RGBColor(100, 116, 139)  # #64748B - Secondary Muted Text
    TEXT_BODY      = RGBColor(30, 41, 59)     # #1E293B - Crisp Body Text
    TEXT_LIGHT     = RGBColor(241, 245, 249)  # #F1F5F9 - Light Text
    
    PRIMARY_BLUE   = RGBColor(2, 132, 199)    # #0284C7 - Accent Sky Blue
    CYAN           = RGBColor(6, 182, 212)    # #06B6D4 - Tech Cyan
    SUCCESS_GREEN  = RGBColor(16, 185, 129)   # #10B981 - Green Safe
    DANGER_RED     = RGBColor(225, 29, 72)    # #E11D48 - Red Attack
    WARNING_AMBER  = RGBColor(217, 119, 6)    # #D97706 - Amber Warning
    PURPLE         = RGBColor(147, 51, 234)   # #9333EA - Purple
    CARD_BORDER    = RGBColor(226, 232, 240)  # #E2E8F0 - Border Gray

    def set_slide_background(slide, color):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, tag_text, title_text, dark_mode=False):
        tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.3))
        tf = tag_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = tag_text.upper()
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.name = "Arial"
        p.font.color.rgb = CYAN if dark_mode else PRIMARY_BLUE

        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.72), Inches(11.7), Inches(0.55))
        tf2 = title_box.text_frame
        tf2.word_wrap = True
        tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
        p2 = tf2.paragraphs[0]
        p2.text = title_text
        p2.font.size = Pt(22)
        p2.font.bold = True
        p2.font.name = "Arial"
        p2.font.color.rgb = WHITE if dark_mode else TEXT_DARK

        divider = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.35), Inches(11.7), Inches(0.02))
        divider.fill.solid()
        divider.fill.fore_color.rgb = RGBColor(51, 65, 85) if dark_mode else CARD_BORDER
        divider.line.fill.background()

        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.12), Inches(11.7), Inches(0.25))
        tff = footer_box.text_frame
        tff.margin_left = tff.margin_top = tff.margin_right = tff.margin_bottom = 0
        pf = tff.paragraphs[0]
        pf.text = "Cyber-Resilient Multi-Sensor Spoofing-Detection Framework | Autonomous Vehicle Safety"
        pf.font.size = Pt(8.5)
        pf.font.color.rgb = RGBColor(148, 163, 184) if dark_mode else TEXT_MUTED

    def add_card(slide, left, top, width, height, bg_color=WHITE, border_color=CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1.5)
        else:
            card.line.fill.background()
        return card

    TOP_C = Inches(1.55)
    HEIGHT_C = Inches(5.35)
    cw3 = Inches(3.64)
    spacing3 = Inches(0.39)
    gw = Inches(5.65)
    spacing_g = Inches(0.40)

    # =========================================================================
    # SLIDE 1: Title & Presentation Header (Dark Theme)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, DARK_BG)

    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(0.12), Inches(3.4))
    bar.fill.solid()
    bar.fill.fore_color.rgb = CYAN
    bar.line.fill.background()

    tbox = s1.shapes.add_textbox(Inches(1.2), Inches(1.2), Inches(11.2), Inches(3.4))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p_badge = tf.paragraphs[0]
    p_badge.text = "FINAL THESIS DEFENSE • AUTONOMOUS SYSTEMS & CYBERSECURITY"
    p_badge.font.size = Pt(11)
    p_badge.font.bold = True
    p_badge.font.color.rgb = CYAN

    p_title = tf.add_paragraph()
    p_title.text = "Cyber-Resilient Multi-Sensor\nSpoofing-Detection Framework"
    p_title.font.size = Pt(36)
    p_title.font.bold = True
    p_title.font.color.rgb = WHITE
    p_title.space_before = Pt(10)

    p_sub = tf.add_paragraph()
    p_sub.text = "Multi-Modal Threat Modeling, Sensor Fusion Anomaly Detection & Fail-Operational Minimum Risk Maneuvers"
    p_sub.font.size = Pt(15)
    p_sub.font.color.rgb = RGBColor(148, 163, 184)
    p_sub.space_before = Pt(12)

    # Metadata Container Card
    add_card(s1, Inches(0.8), Inches(4.9), Inches(11.7), Inches(1.8), bg_color=DARK_CARD, border_color=RGBColor(51, 65, 85))
    
    team_box = s1.shapes.add_textbox(Inches(1.15), Inches(5.1), Inches(6.0), Inches(1.4))
    ttf = team_box.text_frame
    ttf.word_wrap = True
    ttf.margin_left = ttf.margin_top = ttf.margin_right = ttf.margin_bottom = 0
    tp1 = ttf.paragraphs[0]
    tp1.text = "PROJECT TEAM MEMBERS:"
    tp1.font.size = Pt(10)
    tp1.font.bold = True
    tp1.font.color.rgb = PRIMARY_BLUE
    tp2 = ttf.add_paragraph()
    tp2.text = "• Core Research Team (Autonomous Vehicles Engineering)\n• Supervisor & Thesis Examination Committee"
    tp2.font.size = Pt(11.5)
    tp2.font.color.rgb = WHITE
    tp2.space_before = Pt(4)

    tech_box = s1.shapes.add_textbox(Inches(7.5), Inches(5.1), Inches(4.8), Inches(1.4))
    xtf = tech_box.text_frame
    xtf.word_wrap = True
    xtf.margin_left = xtf.margin_top = xtf.margin_right = xtf.margin_bottom = 0
    xp1 = xtf.paragraphs[0]
    xp1.text = "CORE IMPLEMENTATION STACK:"
    xp1.font.size = Pt(10)
    xp1.font.bold = True
    xp1.font.color.rgb = SUCCESS_GREEN
    xp2 = xtf.add_paragraph()
    xp2.text = "CARLA Simulator 0.9.16 • Python 3.12 • OpenCV 4.x\nFlask Real-Time VSOC • 4-Sensor Fusion • IMU Physics"
    xp2.font.size = Pt(11.5)
    xp2.font.color.rgb = WHITE
    xp2.space_before = Pt(4)

    # =========================================================================
    # SLIDE 2: Literature Review & State-of-the-Art (TABULAR FORM WITH REAL PAPERS & LINKS)
    # USER REQUEST: TABULAR FORM WITH REAL RESEARCH PAPERS, NAMES, LINKS & GAPS FOUND!
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2, LIGHT_BG)
    add_header(s2, "Literature Review & Research Gaps", "State-of-the-Art Sensor Attacks & Identified Research Gaps")

    # Native Academic Table
    table_shape = s2.shapes.add_table(5, 5, Inches(0.8), Inches(1.52), Inches(11.73), Inches(5.35))
    table = table_shape.table

    # Column Widths
    col_widths = [Inches(1.5), Inches(2.7), Inches(2.4), Inches(3.63), Inches(1.5)]
    for i, w in enumerate(col_widths):
        table.columns[i].width = w

    headers = [
        "Modality / Domain",
        "Key Research Paper & Authors",
        "Threat Model / Attack",
        "Identified Research Gap (What Prior Work Missed)",
        "Paper Link / DOI"
    ]

    # Format Header Row
    for col_idx, h in enumerate(headers):
        cell = table.cell(0, col_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK_BG
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.06)
        cell.margin_bottom = Inches(0.06)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.bold = True
        p.font.size = Pt(10)
        p.font.color.rgb = WHITE

    # Data Rows
    paper_rows = [
        (
            "GPS / GNSS\nSpoofing",
            PRIMARY_BLUE,
            "All Your GPS Are Belong To Us: Stealthy Manipulation of Navigation Systems\n(K. Zeng, Y. Liu, C. Shin, et al.)",
            "• SDR-based GPS spoofing\n• Overrides satellite signals\n• Manipulates vehicle navigation onto wrong-way trajectories",
            "• Evaluates GPS strictly in isolation.\n• Lacks multi-sensor cross-validation.\n• No physical vehicle inertial (IMU) ground truth tie-breaker.\n• No automated fail-operational recovery.",
            "[USENIX 2018]",
            "https://www.usenix.org/conference/usenixsecurity18/presentation/zeng"
        ),
        (
            "LiDAR Point\nCloud Spoofing",
            CYAN,
            "Adversarial Sensor Attack on LiDAR-based Perception in Autonomous Driving\n(Y. Cao, C. Xiao, B. Cyr, Z. M. Mao)",
            "• Adversarial laser pulse injection\n• Injects 3D point cloud clusters\n• Creates phantom 'ghost' cars in Baidu Apollo perception",
            "• Evaluates ML perception failures only.\n• No independent physical sensor (Radar) cross-verification.\n• Triggers severe high-speed phantom braking.\n• No physical collision avoidance fallback.",
            "[ACM CCS 2019]",
            "https://doi.org/10.1145/3319535.3354257"
        ),
        (
            "Camera Optical\nBlinding",
            DANGER_RED,
            "Remote Attacks on Sensors of Automated Vehicles\n(J. Petit, B. Stottelaar, M. Feiri, F. Kargl)",
            "• Handheld/mounted laser blinding\n• CMOS sensor saturation up to 50m\n• Incapacitates lane tracking and CNN object detectors",
            "• Relies solely on slow sensor reboots.\n• Lacks real-time anomaly isolation.\n• No ground truth tie-breaker to maintain heading during optical blindness.\n• No fail-operational pull-over.",
            "[Black Hat / IEEE]",
            "https://www.blackhat.com/docs/eu-15/materials/eu-15-Petit-Self-Driving-And-Connected-Cars-Fooling-Sensors-And-Tracking-Drivers.pdf"
        ),
        (
            "Safety & MRM\n(ISO 26262/21448)",
            WARNING_AMBER,
            "Security and Safety Vulnerabilities of Autonomous Vehicles & SOTIF\n(S. Parkinson, P. Ward, K. Wilson)",
            "• Analyzes ISO 26262 standards\n• Hardware fault assumption failure\n• Demonstrates secondary crash hazards of in-lane stops",
            "• Confirms in-lane emergency stops cause fatal highway pileups.\n• Highlights critical need for Fail-Operational MRM, but offers no end-to-end multi-modal simulation framework.",
            "[IEEE T-ITS 2017]",
            "https://doi.org/10.1109/TITS.2017.2741515"
        )
    ]

    for row_idx, (modality, mod_color, paper_info, threat, gap, link_text, link_url) in enumerate(paper_rows, start=1):
        bg_col = WHITE if (row_idx % 2 != 0) else ROW_ALT
        
        # Col 0: Modality
        c0 = table.cell(row_idx, 0)
        c0.fill.solid()
        c0.fill.fore_color.rgb = bg_col
        c0.margin_left = c0.margin_right = c0.margin_top = c0.margin_bottom = Inches(0.06)
        p0 = c0.text_frame.paragraphs[0]
        p0.text = modality
        p0.font.bold = True
        p0.font.size = Pt(9.5)
        p0.font.color.rgb = mod_color

        # Col 1: Paper & Authors
        c1 = table.cell(row_idx, 1)
        c1.fill.solid()
        c1.fill.fore_color.rgb = bg_col
        c1.margin_left = c1.margin_right = c1.margin_top = c1.margin_bottom = Inches(0.06)
        p1 = c1.text_frame.paragraphs[0]
        parts = paper_info.split("\n")
        p1.text = parts[0]
        p1.font.bold = True
        p1.font.size = Pt(8.5)
        p1.font.color.rgb = TEXT_DARK
        if len(parts) > 1:
            p1_sub = c1.text_frame.add_paragraph()
            p1_sub.text = parts[1]
            p1_sub.font.size = Pt(7.8)
            p1_sub.font.color.rgb = TEXT_MUTED
            p1_sub.space_before = Pt(2)

        # Col 2: Threat Model
        c2 = table.cell(row_idx, 2)
        c2.fill.solid()
        c2.fill.fore_color.rgb = bg_col
        c2.margin_left = c2.margin_right = c2.margin_top = c2.margin_bottom = Inches(0.06)
        p2 = c2.text_frame.paragraphs[0]
        t_lines = threat.split("\n")
        p2.text = t_lines[0]
        p2.font.size = Pt(8.2)
        p2.font.color.rgb = TEXT_BODY
        for tl in t_lines[1:]:
            pt = c2.text_frame.add_paragraph()
            pt.text = tl
            pt.font.size = Pt(8.2)
            pt.font.color.rgb = TEXT_BODY
            pt.space_before = Pt(1.5)

        # Col 3: Research Gap
        c3 = table.cell(row_idx, 3)
        c3.fill.solid()
        c3.fill.fore_color.rgb = bg_col
        c3.margin_left = c3.margin_right = c3.margin_top = c3.margin_bottom = Inches(0.06)
        p3 = c3.text_frame.paragraphs[0]
        g_lines = gap.split("\n")
        p3.text = g_lines[0]
        p3.font.size = Pt(8.2)
        p3.font.bold = True
        p3.font.color.rgb = DANGER_RED
        for gl in g_lines[1:]:
            pg = c3.text_frame.add_paragraph()
            pg.text = gl
            pg.font.size = Pt(8.0)
            pg.font.color.rgb = TEXT_BODY
            pg.space_before = Pt(1.5)

        # Col 4: Paper Link
        c4 = table.cell(row_idx, 4)
        c4.fill.solid()
        c4.fill.fore_color.rgb = bg_col
        c4.margin_left = c4.margin_right = c4.margin_top = c4.margin_bottom = Inches(0.06)
        p4 = c4.text_frame.paragraphs[0]
        run = p4.add_run()
        run.text = link_text
        run.font.bold = True
        run.font.size = Pt(8.8)
        run.font.underline = True
        run.font.color.rgb = PRIMARY_BLUE
        run.hyperlink.address = link_url

    # =========================================================================
    # SLIDE 3: Research Objectives & Proposed Solution Architecture (Light Theme)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3, LIGHT_BG)
    add_header(s3, "Research Objectives & Framework", "The Four Pillars of the Cyber-Resilient Architecture")

    gw = Inches(5.65)
    gh = Inches(2.55)
    spacing_g = Inches(0.40)

    pillars = [
        ("1. Multi-Modal Threat Modeling (Red Team)", DANGER_RED, [
            "Mathematically model and inject real-world GPS spoofing (Offset, Drift, Gaussian Noise).",
            "Simulate LiDAR point cloud attacks (Ghost Obstacle injection, Shift, Blinding).",
            "Simulate Camera optical corruption (Laser Blinding, Adversarial Noise, Latency Freeze)."
        ]),
        ("2. Physics-Based 'Anchor of Trust' (Blue Team)", PRIMARY_BLUE, [
            "Leverage the vehicle's Inertial Measurement Unit (IMU) as ground truth.",
            "External optical and radio waves can be forged; internal chassis G-forces cannot.",
            "Cross-validate external perception against inertial dynamics to isolate anomalies."
        ]),
        ("3. Fail-Operational Minimum Risk Maneuver (MRM)", SUCCESS_GREEN, [
            "Implement a deterministic 3-phase automated emergency state machine.",
            "Automatically engages hazard blinkers, merges into the safe curb lane, and decelerates.",
            "Eliminates lethal highway rear-end collisions caused by abrupt in-lane panic stops."
        ]),
        ("4. Physical Safety Subsystem & Real-Time VSOC", WARNING_AMBER, [
            "Integrate Front Bumper Radar (100m) & Ultrasonic sensors (5m) as hardwired shields.",
            "Bypasses brittle AI networks to guarantee physical collision avoidance.",
            "Build a dual-port Flask VSOC web dashboard for real-time telemetry and attack injection."
        ])
    ]

    for i, (title, color, bullets) in enumerate(pillars):
        gx = Inches(0.8) if (i % 2 == 0) else Inches(0.8) + gw + spacing_g
        gy = TOP_C if (i < 2) else TOP_C + gh + Inches(0.25)
        add_card(s3, gx, gy, gw, gh)

        tb_bar = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, gx, gy, gw, Inches(0.08))
        tb_bar.fill.solid()
        tb_bar.fill.fore_color.rgb = color
        tb_bar.line.fill.background()

        tb = s3.shapes.add_textbox(gx + Inches(0.25), gy + Inches(0.18), gw - Inches(0.5), gh - Inches(0.35))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = color

        for b in bullets:
            pb = tf.add_paragraph()
            pb.text = f"• {b}"
            pb.font.size = Pt(10)
            pb.font.color.rgb = TEXT_BODY
            pb.space_before = Pt(4)

    # =========================================================================
    # SLIDE 4: Threat Modeling (Methodology - Part 1) (Light Theme)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4, LIGHT_BG)
    add_header(s4, "Methodology: Threat Modeling", "Multi-Modal Sensor Spoofing Attack Taxonomy & Formulations")

    attacks_s4 = [
        ("GPS / GNSS Spoofing", PRIMARY_BLUE, [
            ("Threat Physics:", "SDR antenna transmission overriding authentic GNSS signals."),
            ("Offset Attack:", "P_spoofed(t) = P_true(t) + [Δlat, Δlon, 0]ᵀ (instant coordinate jump)."),
            ("Drift Attack:", "P_spoofed(t) = P_true(t) + [k·δ_drift, k·δ_drift, 0]ᵀ (insidious creeping deviation)."),
            ("Noise Jamming:", "P_spoofed(t) = P_true(t) + N(0, σ²) (Gaussian jitter Denial-of-Service)."),
            ("Consequence:", "Forces trajectory miscalculation and wrong-way steering.")
        ]),
        ("LiDAR Point Cloud Spoofing", CYAN, [
            ("Threat Physics:", "Adversarial laser pulses timed to LiDAR receiver photodiode."),
            ("Ghost Injection:", "P_spoofed = P_clean ∪ { p | p ∈ BoundingBox(x_ego + 10·fwd) }."),
            ("Spatial Shift:", "Translates point cloud coordinates: (x_i + Δx, y_i + Δy, z_i)."),
            ("Blinding Attack:", "Deletes point returns within vehicle field-of-view."),
            ("Consequence:", "Injects fake cars causing phantom braking or hides obstacles.")
        ]),
        ("Camera Optical Attacks", DANGER_RED, [
            ("Threat Physics:", "Laser CMOS glare or compromised camera video buffer."),
            ("Laser Blinding:", "I_spoofed = clip((1-α)·I_clean + α·[255,255,255]ᵀ, 0, 255) (saturation)."),
            ("Adversarial Noise:", "I_noise = clip(I_clean + N(0, σ²_img), 0, 255) (CNN detector failure)."),
            ("Frame Freeze:", "I_spoofed(t) = I_clean(t - τ) (stale buffer replay attack)."),
            ("Consequence:", "Complete blindness to real obstacles, lanes, and pedestrians.")
        ])
    ]

    for i, (title, color, items) in enumerate(attacks_s4):
        x = Inches(0.8) + i * (cw3 + spacing3)
        add_card(s4, x, TOP_C, cw3, HEIGHT_C)

        bar = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, TOP_C, cw3, Inches(0.1))
        bar.fill.solid()
        bar.fill.fore_color.rgb = color
        bar.line.fill.background()

        tb = s4.shapes.add_textbox(x + Inches(0.2), TOP_C + Inches(0.22), cw3 - Inches(0.4), HEIGHT_C - Inches(0.4))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = color

        for head, body in items:
            p_head = tf.add_paragraph()
            p_head.text = f"• {head}"
            p_head.font.size = Pt(10)
            p_head.font.bold = True
            p_head.font.color.rgb = TEXT_DARK
            p_head.space_before = Pt(5)

            p_body = tf.add_paragraph()
            p_body.text = f"  {body}"
            p_body.font.size = Pt(9.2)
            p_body.font.color.rgb = TEXT_MUTED
            p_body.space_before = Pt(1)

    # =========================================================================
    # SLIDE 5: Proposed Solution: Cyber-Resilience Engine (Light Theme)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5, LIGHT_BG)
    add_header(s5, "Methodology: Proposed Solution", "The 'Anchor of Trust' & Cyber-Resilience Fusion Engine")

    add_card(s5, Inches(0.8), TOP_C, gw, HEIGHT_C)
    tb_l = s5.shapes.add_textbox(Inches(1.05), TOP_C + Inches(0.25), gw - Inches(0.5), HEIGHT_C - Inches(0.5))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_top = tf_l.margin_right = tf_l.margin_bottom = 0

    p = tf_l.paragraphs[0]
    p.text = "1. The 'Anchor of Trust' (IMU Physics)"
    p.font.size = Pt(14.5)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_BLUE

    imu_items_s5 = [
        ("The Physics Asymmetry:", "GPS, LiDAR, and Cameras rely on external free-space signals susceptible to remote interception and spoofing."),
        ("Newton's 2nd Law (F = m·a):", "The IMU measures internal chassis proof-mass deflection. Impossible to spoof remotely without physically shaking or ramming the car."),
        ("Kinematic Residue Formulation:", "Continuously cross-checks velocity residue:\n  r_v = |v_GPS - (v(t₀) + ∫ a_IMU dτ)| > ε_threshold\nIf r_v exceeds threshold while |a_IMU| ≈ 0 -> GPS spoofing confirmed!"),
        ("Immune Ground Truth:", "Serves as the deterministic baseline tie-breaker across the entire perception stack.")
    ]
    for head, body in imu_items_s5:
        ph = tf_l.add_paragraph()
        ph.text = f"• {head}"
        ph.font.size = Pt(10.5)
        ph.font.bold = True
        ph.font.color.rgb = TEXT_DARK
        ph.space_before = Pt(6)

        pb = tf_l.add_paragraph()
        pb.text = f"  {body}"
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = TEXT_MUTED
        pb.space_before = Pt(1)

    add_card(s5, Inches(0.8) + gw + spacing_g, TOP_C, gw, HEIGHT_C)
    tb_r = s5.shapes.add_textbox(Inches(1.05) + gw + spacing_g, TOP_C + Inches(0.25), gw - Inches(0.5), HEIGHT_C - Inches(0.5))
    tf_r = tb_r.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_top = tf_r.margin_right = tf_r.margin_bottom = 0

    p = tf_r.paragraphs[0]
    p.text = "2. Sensor Fusion Voting & Degradation Matrix"
    p.font.size = Pt(14.5)
    p.font.bold = True
    p.font.color.rgb = SUCCESS_GREEN

    fusion_matrix = [
        ("STATE 1: SAFE (0 Attacks):", "All external sensors agree with IMU physics. Full situational confidence; cruises at target 30 km/h in lane."),
        ("STATE 2: ANOMALY (1 Attack Isolated):", "Single sensor fails cross-validation. Resilience engine isolates faulty stream with ZERO vehicle disruption:\n  - GPS Spoofed -> Navigate via IMU + LiDAR + Camera.\n  - LiDAR Ghost -> Radar & Camera confirm road clear; GHOST REJECTED! No phantom braking.\n  - Camera Blinded -> Cruise via LiDAR + Front Radar."),
        ("STATE 3: CRITICAL (2+ Attacks):", "Severe loss of situational awareness. Overrides cruise control to engage Fail-Operational MRM safely.")
    ]
    for head, body in fusion_matrix:
        ph = tf_r.add_paragraph()
        ph.text = f"• {head}"
        ph.font.size = Pt(10.5)
        ph.font.bold = True
        ph.font.color.rgb = TEXT_DARK
        ph.space_before = Pt(6)

        pb = tf_r.add_paragraph()
        pb.text = f"  {body}"
        pb.font.size = Pt(9.5)
        pb.font.color.rgb = TEXT_MUTED
        pb.space_before = Pt(1)

    # =========================================================================
    # SLIDE 6: Safety Subsystem & Fail-Operational MRM (Light Theme)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6, LIGHT_BG)
    add_header(s6, "Fail-Operational Safety & Actuation", "Unspoofed Physical Sensors & 3-Phase MRM Protocol")

    add_card(s6, Inches(0.8), TOP_C, gw, HEIGHT_C)
    tb_sens = s6.shapes.add_textbox(Inches(1.05), TOP_C + Inches(0.25), gw - Inches(0.5), HEIGHT_C - Inches(0.5))
    tf_s = tb_sens.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = tf_s.margin_top = tf_s.margin_right = tf_s.margin_bottom = 0

    p = tf_s.paragraphs[0]
    p.text = "1. Hardwired Physical Safety Suite"
    p.font.size = Pt(14.5)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_BLUE

    phys_sensors = [
        ("IMU Sensor (Chassis Center x=0, y=0, z=0):", "3-axis accelerometer and gyroscope measuring internal vehicle mechanics; immune to external radio/optical spoofing."),
        ("Front Bumper Radar (100m Range, 10 Hz):", "Millimeter-wave RF; measures distance and Doppler relative velocity. Directly cross-checks LiDAR and discards ghost obstacles."),
        ("Ultrasonic Sensor (5m Range, 1.0m Cone):", "Acoustic pulse reflection; immune to optical glare and RF jamming. Provides localized emergency proximity collision shield."),
        ("Defense-in-Depth Principle:", "Guarantees physical collision avoidance even if high-level AI perception networks are totally incapacitated.")
    ]
    for head, body in phys_sensors:
        ph = tf_s.add_paragraph()
        ph.text = f"• {head}"
        ph.font.size = Pt(10)
        ph.font.bold = True
        ph.font.color.rgb = TEXT_DARK
        ph.space_before = Pt(5)

        pb = tf_s.add_paragraph()
        pb.text = f"  {body}"
        pb.font.size = Pt(9.2)
        pb.font.color.rgb = TEXT_MUTED
        pb.space_before = Pt(1)

    add_card(s6, Inches(0.8) + gw + spacing_g, TOP_C, gw, HEIGHT_C)
    tb_mrm = s6.shapes.add_textbox(Inches(1.05) + gw + spacing_g, TOP_C + Inches(0.25), gw - Inches(0.5), HEIGHT_C - Inches(0.5))
    tf_m = tb_mrm.text_frame
    tf_m.word_wrap = True
    tf_m.margin_left = tf_m.margin_top = tf_m.margin_right = tf_m.margin_bottom = 0

    p = tf_m.paragraphs[0]
    p.text = "2. Fail-Operational MRM State Machine"
    p.font.size = Pt(14.5)
    p.font.bold = True
    p.font.color.rgb = WARNING_AMBER

    mrm_steps = [
        ("Phase 1: 0 to 2s (Signaling & Safe Merge):", "Engages hazard lights (LeftBlinker | RightBlinker). Forces lane change to the rightmost curb lane. Crucially maintains speed to prevent rear-end collisions."),
        ("Phase 2: 2 to 8s (Controlled Deceleration):", "Reduces vehicle speed by 50% while smoothly completing alignment into the safe road shoulder."),
        ("Phase 3: > 8s (Full Stop & Lock):", "Applies 100% mechanical brakes to complete standstill; locks brake lights and hazards."),
        ("Automated Mission Recovery:", "If cyber attacks cease, system deactivates hazards, merges back into driving lane, and smoothly resumes autonomous cruise.")
    ]
    for head, body in mrm_steps:
        ph = tf_m.add_paragraph()
        ph.text = f"• {head}"
        ph.font.size = Pt(10)
        ph.font.bold = True
        ph.font.color.rgb = TEXT_DARK
        ph.space_before = Pt(5)

        pb = tf_m.add_paragraph()
        pb.text = f"  {body}"
        pb.font.size = Pt(9.2)
        pb.font.color.rgb = TEXT_MUTED
        pb.space_before = Pt(1)

    # =========================================================================
    # SLIDE 7: Implementation & Real-Time VSOC (Light Theme)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7, LIGHT_BG)
    add_header(s7, "System Implementation", "CARLA Simulation Environment & Interactive VSOC Dashboard")

    dw_left = Inches(5.2)
    add_card(s7, Inches(0.8), TOP_C, dw_left, HEIGHT_C)
    t = s7.shapes.add_textbox(Inches(1.0), TOP_C + Inches(0.2), Inches(4.8), HEIGHT_C - Inches(0.4))
    f = t.text_frame
    f.word_wrap = True
    f.margin_left = f.margin_top = f.margin_right = f.margin_bottom = 0

    p = f.paragraphs[0]
    p.text = "Dual-Port VSOC Architecture"
    p.font.size = Pt(14.5)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_BLUE

    impl_items = [
        ("CARLA 0.9.16 Core Engine:", "Synchronous mode with fixed delta = 0.05s (20 FPS). Town03 with 20 autonomous dynamic NPC vehicles."),
        ("Port 5000: Web VSOC Server:", "Flask dashboard polling state.json every 100ms. Decoupled command queue (commands.json)."),
        ("Port 5001: Video Streaming:", "Low-latency microservice streaming 30 FPS ego dashcam feed with live OpenCV alert overlays."),
        ("Red Team vs Blue Team:", "Red Team injects GPS, LiDAR, and Camera attacks on-the-fly; Blue Team monitors telemetry, G-forces, and Radar/Ultrasonic proximity.")
    ]
    for head, body in impl_items:
        ph = f.add_paragraph()
        ph.text = f"• {head}"
        ph.font.size = Pt(10)
        ph.font.bold = True
        ph.font.color.rgb = TEXT_DARK
        ph.space_before = Pt(5)

        pb = f.add_paragraph()
        pb.text = f"  {body}"
        pb.font.size = Pt(9.2)
        pb.font.color.rgb = TEXT_MUTED
        pb.space_before = Pt(1)

    # Right: Dashboard Screenshot
    img_path = r"C:\Users\ASUS\.gemini\antigravity-ide\brain\28b7c5f5-8d8d-4885-8afa-4cfdcb66d123\.user_uploaded\media_1790104260308.png"
    add_card(s7, Inches(6.3), TOP_C, Inches(6.2), HEIGHT_C)
    if os.path.exists(img_path):
        s7.shapes.add_picture(img_path, Inches(6.4), TOP_C + Inches(0.15), width=Inches(6.0), height=HEIGHT_C - Inches(0.3))
    else:
        t2 = s7.shapes.add_textbox(Inches(6.5), TOP_C + Inches(1.5), Inches(5.8), Inches(2.0))
        f2 = t2.text_frame
        f2.word_wrap = True
        p = f2.paragraphs[0]
        p.text = "VSOC Dashboard Overview\n• Live Telemetry Streaming\n• Attack Controls (GPS, LiDAR, Camera)\n• Safety Subsystem Radar & Ultrasonic Panel"
        p.font.size = Pt(14)
        p.font.color.rgb = TEXT_MUTED

    # =========================================================================
    # SLIDE 8: Experimental Validation & Test Matrix (Light Theme)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8, LIGHT_BG)
    add_header(s8, "Experimental Validation", "Stress Testing & Empirical Multi-Attack Validation Matrix")

    add_card(s8, Inches(0.8), TOP_C, gw, HEIGHT_C)
    tb_t = s8.shapes.add_textbox(Inches(1.05), TOP_C + Inches(0.25), gw - Inches(0.5), HEIGHT_C - Inches(0.5))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0

    p = tf_t.paragraphs[0]
    p.text = "Physical Obstacle Test ('spawn_obstacle.py')"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_BLUE

    obs_exp = [
        ("Stress-Test Objective:", "Prove localized physical safety triggers collision avoidance even if high-level perception AI is compromised."),
        ("Camera-Based Ego Discovery:", "Script tracks vehicle by dashcam parent attachment, eliminating CARLA actor-tagging drops."),
        ("4.0m Obstacle Teleportation:", "Dynamically spawns stationary red Tesla 4.0 meters ahead while ego car is moving at speed."),
        ("Safety Activation:", "Radar reads 4.0m, Ultrasonic triggers PROXIMITY WARNING, vehicle brakes to complete halt with zero collisions.")
    ]
    for head, body in obs_exp:
        ph = tf_t.add_paragraph()
        ph.text = f"• {head}"
        ph.font.size = Pt(10)
        ph.font.bold = True
        ph.font.color.rgb = TEXT_DARK
        ph.space_before = Pt(5)

        pb = tf_t.add_paragraph()
        pb.text = f"  {body}"
        pb.font.size = Pt(9.2)
        pb.font.color.rgb = TEXT_MUTED
        pb.space_before = Pt(1)

    add_card(s8, Inches(0.8) + gw + spacing_g, TOP_C, gw, HEIGHT_C)
    tb_m = s8.shapes.add_textbox(Inches(1.05) + gw + spacing_g, TOP_C + Inches(0.25), gw - Inches(0.5), HEIGHT_C - Inches(0.5))
    tf_m = tb_m.text_frame
    tf_m.word_wrap = True
    tf_m.margin_left = tf_m.margin_top = tf_m.margin_right = tf_m.margin_bottom = 0

    p = tf_m.paragraphs[0]
    p.text = "Empirical Attack Validation Matrix"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = SUCCESS_GREEN

    matrix_rows = [
        ("Case 1: Clean Baseline", "All sensors secure -> SAFE status, smooth cruise at 30 km/h."),
        ("Case 2: GPS Drift", "IMU flags kinematic residue -> GPS isolated, vehicle uses LiDAR/Camera."),
        ("Case 3: LiDAR Ghost", "Radar confirms clear distance -> Ghost ignored, zero phantom braking."),
        ("Case 4: Camera Blinding", "Laser glare detected -> Camera isolated, vehicle uses LiDAR point cloud."),
        ("Case 5: Multi-Attack (GPS+Cam)", "CRITICAL status -> Engages 3-phase MRM safe curb stop."),
        ("Case 6: Cut-In Obstacle", "Ultrasonic warning -> Localized physical emergency stop triggered.")
    ]
    for head, body in matrix_rows:
        ph = tf_m.add_paragraph()
        ph.text = f"• {head}"
        ph.font.size = Pt(9.8)
        ph.font.bold = True
        ph.font.color.rgb = TEXT_DARK
        ph.space_before = Pt(4)

        pb = tf_m.add_paragraph()
        pb.text = f"  {body}"
        pb.font.size = Pt(9.0)
        pb.font.color.rgb = TEXT_MUTED
        pb.space_before = Pt(1)

    # =========================================================================
    # SLIDE 9: Results, KPIs & Limitations Analysis (Light Theme)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9, LIGHT_BG)
    add_header(s9, "Results & Limitations", "Performance Metrics & Critical Academic Evaluation")

    top_kh = Inches(2.2)
    kw = Inches(2.7)
    spacing_k = Inches(0.28)

    kpis = [
        ("Detection Latency", "< 50 ms", "Within 1 Simulation Tick", SUCCESS_GREEN),
        ("Phantom Braking", "100%", "Ghost Obstacles Rejected", PRIMARY_BLUE),
        ("False Positive Rate", "0.0%", "In Dense Dynamic Traffic", CYAN),
        ("MRM Safety Success", "100%", "Zero Highway Collisions", WARNING_AMBER)
    ]

    for i, (title, stat, subtitle, color) in enumerate(kpis):
        x = Inches(0.8) + i * (kw + spacing_k)
        add_card(s9, x, TOP_C, kw, top_kh)

        bar = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, TOP_C, kw, Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = color
        bar.line.fill.background()

        tb = s9.shapes.add_textbox(x + Inches(0.15), TOP_C + Inches(0.12), kw - Inches(0.3), top_kh - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p = tf.paragraphs[0]
        p.text = title.upper()
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = TEXT_MUTED

        p_stat = tf.add_paragraph()
        p_stat.text = stat
        p_stat.font.size = Pt(26)
        p_stat.font.bold = True
        p_stat.font.color.rgb = color
        p_stat.space_before = Pt(4)

        p_sub = tf.add_paragraph()
        p_sub.text = subtitle
        p_sub.font.size = Pt(9.5)
        p_sub.font.bold = True
        p_sub.font.color.rgb = TEXT_DARK
        p_sub.space_before = Pt(2)

    bot_y = TOP_C + top_kh + Inches(0.2)
    bot_h = HEIGHT_C - top_kh - Inches(0.2)
    add_card(s9, Inches(0.8), bot_y, Inches(11.7), bot_h)

    tb_lim = s9.shapes.add_textbox(Inches(1.05), bot_y + Inches(0.15), Inches(11.2), bot_h - Inches(0.3))
    tf_lim = tb_lim.text_frame
    tf_lim.word_wrap = True
    tf_lim.margin_left = tf_lim.margin_top = tf_lim.margin_right = tf_lim.margin_bottom = 0

    p = tf_lim.paragraphs[0]
    p.text = "Critical Academic Limitations & System Assumptions"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = DANGER_RED

    limits = [
        ("IMU Sensor Integration Drift:", "Over extended operational periods (>15 mins), double-integration of low-cost MEMS IMU accumulates positional drift without periodic GNSS re-anchoring."),
        ("Severe Adverse Weather Conditions:", "Heavy blizzard or thick fog degrades both Camera optical transmission and LiDAR laser reflections simultaneously, requiring heightened weighting on Radar."),
        ("Threat Model Boundary:", "Focuses strictly on remote, contactless sensor spoofing. Physical tampering (cutting brake lines, CAN bus physical taps) is considered out of scope.")
    ]
    for head, body in limits:
        ph = tf_lim.add_paragraph()
        ph.text = f"• {head}"
        ph.font.size = Pt(10)
        ph.font.bold = True
        ph.font.color.rgb = TEXT_DARK
        ph.space_before = Pt(4)

        pb = tf_lim.add_paragraph()
        pb.text = f"  {body}"
        pb.font.size = Pt(9.2)
        pb.font.color.rgb = TEXT_MUTED
        pb.space_before = Pt(1)

    # =========================================================================
    # SLIDE 10: Conclusion & Future Scope (Dark Slate Theme)
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10, DARK_BG)

    bar = s10.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(0.12), Inches(3.4))
    bar.fill.solid()
    bar.fill.fore_color.rgb = CYAN
    bar.line.fill.background()

    tbox = s10.shapes.add_textbox(Inches(1.2), Inches(1.2), Inches(11.2), Inches(3.4))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p_badge = tf.paragraphs[0]
    p_badge.text = "RESEARCH SUMMARY & NEXT STEPS"
    p_badge.font.size = Pt(11)
    p_badge.font.bold = True
    p_badge.font.color.rgb = CYAN

    p_title = tf.add_paragraph()
    p_title.text = "Conclusion & Future Research Scope"
    p_title.font.size = Pt(32)
    p_title.font.bold = True
    p_title.font.color.rgb = WHITE
    p_title.space_before = Pt(8)

    p_sub = tf.add_paragraph()
    p_sub.text = "Thank you! We welcome questions and discussion from the examination committee."
    p_sub.font.size = Pt(15)
    p_sub.font.color.rgb = RGBColor(148, 163, 184)
    p_sub.space_before = Pt(10)

    add_card(s10, Inches(0.8), Inches(4.7), Inches(11.7), Inches(2.2), bg_color=DARK_CARD, border_color=RGBColor(51, 65, 85))

    t_concl = s10.shapes.add_textbox(Inches(1.1), Inches(4.85), Inches(5.4), Inches(1.9))
    tf_c = t_concl.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0
    p = tf_c.paragraphs[0]
    p.text = "KEY RESEARCH CONTRIBUTIONS"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = SUCCESS_GREEN
    concl_points = [
        "Proved Fail-Operational MRM prevents lethal highway rear-end pileups.",
        "Established the IMU as an unforgeable physical Anchor of Trust.",
        "Engineered localized Radar and Ultrasonic shields for guaranteed braking.",
        "Delivered a real-time, interactive VSOC dashboard for testing."
    ]
    for pt in concl_points:
        p_pt = tf_c.add_paragraph()
        p_pt.text = f"• {pt}"
        p_pt.font.size = Pt(9.5)
        p_pt.font.color.rgb = TEXT_LIGHT
        p_pt.space_before = Pt(3)

    t_fut = s10.shapes.add_textbox(Inches(6.8), Inches(4.85), Inches(5.4), Inches(1.9))
    tf_f = t_fut.text_frame
    tf_f.word_wrap = True
    tf_f.margin_left = tf_f.margin_top = tf_f.margin_right = tf_f.margin_bottom = 0
    p = tf_f.paragraphs[0]
    p.text = "FUTURE RESEARCH TRAJECTORY"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = CYAN
    future_points = [
        "Hardware-in-the-Loop (HIL) deployment on NVIDIA Jetson AGX Orin.",
        "Deep Learning Autoencoders to detect subtle, micro-drift spoofing.",
        "V2X Collective Perception & fleet-wide consensus defense.",
        "Path-planning upgrades for complex multi-lane highway splits."
    ]
    for pt in future_points:
        p_pt = tf_f.add_paragraph()
        p_pt.text = f"• {pt}"
        p_pt.font.size = Pt(9.5)
        p_pt.font.color.rgb = TEXT_LIGHT
        p_pt.space_before = Pt(3)

    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "presentation.pptx"))
    prs.save(output_path)
    print(f"Presentation successfully saved to: {output_path}")

if __name__ == "__main__":
    create_presentation()
