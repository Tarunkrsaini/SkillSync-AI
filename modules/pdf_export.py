"""
PDF Report Export using reportlab.
Generates a career progress report PDF.
"""
import io
from datetime import datetime


def generate_progress_pdf(user_name: str, track: str, readiness_score: int,
                           quiz_history: list, lang_progress: dict,
                           skills: list, missing_skills: list) -> bytes:
    """
    Generate a PDF progress report.
    Returns PDF as bytes.
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.units import cm

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                                rightMargin=2*cm, leftMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        styles = getSampleStyleSheet()
        story = []

        # Title
        title_style = ParagraphStyle('title', parent=styles['Title'],
                                     fontSize=22, textColor=colors.HexColor('#2563EB'),
                                     spaceAfter=6)
        story.append(Paragraph("SkillSync AI - Career Progress Report", title_style))

        sub_style = ParagraphStyle('sub', parent=styles['Normal'],
                                   fontSize=11, textColor=colors.grey)
        story.append(Paragraph(f"Generated for: <b>{user_name}</b> | {datetime.now().strftime('%d %B %Y')}", sub_style))
        story.append(Spacer(1, 0.4*cm))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#E2E8F0')))
        story.append(Spacer(1, 0.4*cm))

        # Readiness Score
        heading = ParagraphStyle('heading', parent=styles['Heading2'],
                                  fontSize=14, textColor=colors.HexColor('#1E293B'))
        story.append(Paragraph(f"AI Career Readiness Score: {readiness_score}%", heading))

        if readiness_score >= 80:
            verdict = "[READY] Interview & Exam Ready!"
            color = '#16A34A'
        elif readiness_score >= 60:
            verdict = "[ALMOST READY] Keep Practicing"
            color = '#D97706'
        else:
            verdict = "[IN PROGRESS] Needs More Practice"
            color = '#DC2626'

        verdict_style = ParagraphStyle('verdict', parent=styles['Normal'],
                                       fontSize=13, textColor=colors.HexColor(color))
        story.append(Paragraph(verdict, verdict_style))
        story.append(Spacer(1, 0.5*cm))

        # Track
        track_label = "IT & Corporate" if track == "tech" else "Government Exams"
        story.append(Paragraph(f"<b>Career Track:</b> {track_label}", styles['Normal']))
        story.append(Spacer(1, 0.4*cm))

        # Skills
        if skills:
            skills_title = "Subjects Covered:" if track == "govt" else "Skills Identified from Resume:"
            story.append(Paragraph(skills_title, heading))
            skills_text = " | ".join(skills[:20])
            story.append(Paragraph(skills_text, styles['Normal']))
            story.append(Spacer(1, 0.3*cm))

        if missing_skills:
            missing_title = "Remaining Syllabus Topics:" if track == "govt" else "Skill Gaps to Address:"
            story.append(Paragraph(missing_title, heading))
            missing_text = " | ".join(missing_skills[:15])
            story.append(Paragraph(missing_text, styles['Normal']))
            story.append(Spacer(1, 0.4*cm))

        # Quiz History
        if quiz_history:
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#E2E8F0')))
            story.append(Spacer(1, 0.3*cm))
            story.append(Paragraph("Quiz Performance History:", heading))
            data = [["Topic", "Best Score", "Attempts"]]
            for q in quiz_history:
                data.append([q['topic'], f"{q['best_score']}%", str(q['attempts'])])
            table = Table(data, colWidths=[9*cm, 4*cm, 3*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563EB')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ]))
            story.append(table)
            story.append(Spacer(1, 0.4*cm))

        # Language test progress
        if lang_progress and track != "govt":
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#E2E8F0')))
            story.append(Spacer(1, 0.3*cm))
            story.append(Paragraph("Language Mastery Progress:", heading))
            for lang, levels in lang_progress.items():
                level_str = " | ".join([f"{lv}: {sc}/10" for lv, sc in levels.items()])
                story.append(Paragraph(f"<b>{lang}</b>: {level_str}", styles['Normal']))
            story.append(Spacer(1, 0.4*cm))

        # Footer
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#E2E8F0')))
        footer_style = ParagraphStyle('footer', parent=styles['Normal'],
                                       fontSize=9, textColor=colors.grey, alignment=1)
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph("Generated by SkillSync AI - Your Personal Career Copilot", footer_style))

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes

    except ImportError:
        # Fallback: return simple text as bytes if reportlab not installed
        text = f"""SkillSync AI — Career Progress Report
User: {user_name}
Date: {datetime.now().strftime('%d %B %Y')}
Track: {track}
Readiness Score: {readiness_score}%
Skills: {', '.join(skills[:15])}
Missing Skills: {', '.join(missing_skills[:10])}
"""
        return text.encode('utf-8')
