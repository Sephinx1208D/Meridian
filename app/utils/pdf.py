import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def generate_report_pdf(report_id: int, student_profile: dict, recommendations: list) -> str:
    """
    Compiles matching results and AI narratives into a premium PDF asset.
    Returns the absolute file system path to the compiled document.
    """
    # 1. Establish static assets filesystem directory path layout
    artifacts_dir = os.path.abspath("static/reports")
    os.makedirs(artifacts_dir, exist_ok=True)
    
    file_name = f"Meridian_Report_{report_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    pdf_path = os.path.join(artifacts_dir, file_name)
    
    # 2. Initialize simple flowable document template canvas wrapper 
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch
    )
    
    story = []
    
    # 3. Define brand typography and styling matrices
    styles = getSampleStyleSheet()
    
    brand_primary = colors.HexColor("#166534")  # Deep Emerald Green
    text_dark = colors.HexColor("#1C1C1A")      # Matte Off-Black
    text_muted = colors.HexColor("#6B7280")     # Cool Slate Gray
    bg_card = colors.HexColor("#F2F0EC")        # Architectural Cream Gray
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=30,
        textColor=text_dark,
        spaceAfter=4
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=brand_primary,
        spaceAfter=15
    )
    
    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=text_dark,
        spaceBefore=12,
        spaceAfter=8
    )
    
    meta_label = ParagraphStyle(
        'MetaLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=text_dark
    )
    
    meta_value = ParagraphStyle(
        'MetaValue',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=text_muted
    )
    
    # --- HEADER BLOCK ---
    story.append(Paragraph("Meridian<font color='#166534'>Engine</font>", title_style))
    story.append(Paragraph("OFFICIAL ACADEMIC EVALUATION & MATCH REPORT", subtitle_style))
    
    # --- STUDENT PROFILE SUMMARY TABLE ---
    profile_data = [
        [Paragraph("Target Field:", meta_label), Paragraph(str(student_profile.get('field_of_study')), meta_value),
         Paragraph("GPA Context:", meta_label), Paragraph(f"{student_profile.get('gpa')} / 4.0", meta_value)],
        [Paragraph("Annual Budget:", meta_label), Paragraph(f"${student_profile.get('budget'):,} USD", meta_value),
         Paragraph("Generated On:", meta_label), Paragraph(datetime.now().strftime("%B %d, %Y"), meta_value)]
    ]
    
    profile_table = Table(profile_data, colWidths=[1.1*inch, 2.55*inch, 1.1*inch, 2.55*inch])
    profile_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_card),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.HexColor("#EAEAEA")),
    ]))
    
    story.append(profile_table)
    story.append(Spacer(1, 20))
    story.append(Paragraph("Strategic Institution Recommendations", section_heading))
    
    # --- UNIVERSITY CARDS LOOP ---
    uni_title_style = ParagraphStyle('UniTitle', fontName='Helvetica-Bold', fontSize=12, leading=15, textColor=text_dark)
    uni_meta_style = ParagraphStyle('UniMeta', fontName='Helvetica', fontSize=9, leading=12, textColor=text_muted)
    uni_score_style = ParagraphStyle('UniScore', fontName='Helvetica-Bold', fontSize=14, leading=16, textColor=brand_primary, alignment=2)
    uni_score_lbl = ParagraphStyle('UniScoreLbl', fontName='Helvetica-Bold', fontSize=7, leading=9, textColor=text_muted, alignment=2)
    
    rationale_style = ParagraphStyle(
        'UniRationale',
        fontName='Helvetica-Oblique',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#2C3E50"),
        spaceBefore=6
    )

    for idx, uni in enumerate(recommendations):
        # Build individual clean table rows mapping university structural arrays
        card_content = [
            [
                Paragraph(f"{idx+1}. {uni['name']}", uni_title_style), 
                Paragraph(f"{round(uni['final_match_score'] * 100, 1)}%", uni_score_style)
            ],
            [
                Paragraph(f"Country: {uni['country']}  |  Global Rank: #{uni['rank']}  |  Tuition: ${uni['tuition_fee_usd']:,} USD", uni_meta_style),
                Paragraph("MATCH SCORE", uni_score_lbl)
            ],
            [
                Paragraph(uni.get('advisor_rationale', 'No advisor overview statement provided.'), rationale_style),
                ""
            ]
        ]
        
        # Format the university container block layout
        uni_table = Table(card_content, colWidths=[6.1*inch, 1.2*inch])
        uni_table.setStyle(TableStyle([
            ('SPAN', (0, 2), (1, 2)), # Stretch AI rationale across both columns
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FAF9F7")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#D1E2D3")),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('VALIGN', (0,0), (-1,-1), 'TOP')
        ]))
        
        # Wrap everything in KeepTogether so a card never awkwardly breaks in half across pages
        story.append(KeepTogether([uni_table, Spacer(1, 10)]))
        
    # 4. Compile layout document flow sequence down to the target path
    doc.build(story)
    return pdf_path