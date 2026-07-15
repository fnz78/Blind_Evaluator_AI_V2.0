"""
Export Routes - Excel, PDF, and Print Outputs
Phase 12: Documentation & Output Generation
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, StreamingResponse, HTMLResponse
from datetime import datetime
import io
import os

# Import database services
from backend.db.db_service import (
    get_student_from_db,
    load_evaluations_from_db,
    get_final_result_from_db,
    get_revaluation_history_from_db
)

# Import session
from backend.voice.session_state import session

router = APIRouter()

# ============================================
# EXCEL EXPORT
# ============================================

@router.get("/export/excel/{register_number}", tags=["Export"])
async def export_excel(register_number: str):
    """
    Export evaluation results to Excel
    Used by: Voice command "export excel" or "generate excel"
    """
    try:
        import pandas as pd
        
        # Get data
        student = get_student_from_db(register_number)
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        evaluations = load_evaluations_from_db(register_number)
        result = get_final_result_from_db(register_number)
        history = get_revaluation_history_from_db(register_number)
        
        # Build Excel data
        data = {
            "Field": [],
            "Value": []
        }
        
        # Student Info
        data["Field"].append("Student Name")
        data["Value"].append(student.student_name)
        data["Field"].append("Register Number")
        data["Value"].append(register_number)
        data["Field"].append("Subject")
        data["Value"].append(student.subject)
        data["Field"].append("Evaluation Date")
        data["Value"].append(datetime.now().strftime("%Y-%m-%d %H:%M"))
        
        # Marks
        data["Field"].append("")
        data["Value"].append("")
        data["Field"].append("QUESTION MARKS")
        data["Value"].append("")
        
        for eval_obj in evaluations:
            data["Field"].append(eval_obj.question_no)
            data["Value"].append(eval_obj.marks)
        
        # Results
        data["Field"].append("")
        data["Value"].append("")
        data["Field"].append("FINAL RESULTS")
        data["Value"].append("")
        
        if result:
            data["Field"].append("Section A")
            data["Value"].append(f"{result.section_a}/{result.section_a_max if hasattr(result, 'section_a_max') else 15}")
            data["Field"].append("Section B")
            data["Value"].append(f"{result.section_b}/{result.section_b_max if hasattr(result, 'section_b_max') else 25}")
            data["Field"].append("Section C")
            data["Value"].append(f"{result.section_c}/{result.section_c_max if hasattr(result, 'section_c_max') else 20}")
            data["Field"].append("Total Marks")
            data["Value"].append(f"{result.total_marks}/{result.max_marks if hasattr(result, 'max_marks') else 60}")
            data["Field"].append("Percentage")
            data["Value"].append(f"{result.percentage}%")
            data["Field"].append("Grade")
            data["Value"].append(f"{result.grade} - {result.grade_description if hasattr(result, 'grade_description') else ''}")
        
        # Revaluation History
        if history:
            data["Field"].append("")
            data["Value"].append("")
            data["Field"].append("REVALUATION HISTORY")
            data["Value"].append("")
            
            for record in history:
                data["Field"].append(f"{record.question_no}")
                data["Value"].append(f"{record.old_marks} → {record.new_marks} (Reason: {record.reason})")
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        # Create Excel file in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Evaluation Results', index=False)
            
            # Auto-adjust column widths
            worksheet = writer.sheets['Evaluation Results']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        output.seek(0)
        
        filename = f"Evaluation_Result_{register_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except ImportError:
        raise HTTPException(status_code=500, detail="pandas or openpyxl not installed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Excel export failed: {str(e)}")


# ============================================
# PDF EXPORT
# ============================================

@router.get("/export/pdf/{register_number}", tags=["Export"])
async def export_pdf(register_number: str):
    """
    Export evaluation results to PDF
    Used by: Voice command "export pdf" or "generate pdf"
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from reportlab.lib.units import inch
        
        # Get data
        student = get_student_from_db(register_number)
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        evaluations = load_evaluations_from_db(register_number)
        result = get_final_result_from_db(register_number)
        history = get_revaluation_history_from_db(register_number)
        
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2d7dd2'),
            alignment=1  # Center
        )
        heading_style = ParagraphStyle(
            'HeadingStyle',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1a1a2e')
        )
        normal_style = ParagraphStyle(
            'NormalStyle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#333333')
        )
        
        # Build PDF content
        story = []
        
        # Title
        story.append(Paragraph("BLIND EVALUATOR AI", title_style))
        story.append(Paragraph("Evaluation Result Certificate", title_style))
        story.append(Spacer(1, 0.5*inch))
        
        # Student Details
        story.append(Paragraph("Student Details", heading_style))
        story.append(Paragraph(f"Student Name: {student.student_name}", normal_style))
        story.append(Paragraph(f"Register Number: {register_number}", normal_style))
        story.append(Paragraph(f"Subject: {student.subject}", normal_style))
        story.append(Paragraph(f"Evaluation Date: {datetime.now().strftime('%B %d, %Y %H:%M')}", normal_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Marks Table
        if result:
            story.append(Paragraph("Final Results", heading_style))
            story.append(Spacer(1, 0.1*inch))
            
            data = [
                ["Section", "Obtained", "Maximum"],
                ["Section A", str(result.section_a), str(result.section_a_max if hasattr(result, 'section_a_max') else 15)],
                ["Section B", str(result.section_b), str(result.section_b_max if hasattr(result, 'section_b_max') else 25)],
                ["Section C", str(result.section_c), str(result.section_c_max if hasattr(result, 'section_c_max') else 20)],
                ["Total", str(result.total_marks), str(result.max_marks if hasattr(result, 'max_marks') else 60)]
            ]
            
            t = Table(data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d7dd2')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f5f7fa')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
            ]))
            story.append(t)
            story.append(Spacer(1, 0.2*inch))
            
            # Grade
            grade_color = {
                'O': '#ffd700',
                'A': '#2e7d32',
                'B': '#1565c0',
                'C': '#f57c00',
                'D': '#e65100',
                'F': '#c62828'
            }.get(result.grade, '#333333')
            
            grade_style = ParagraphStyle(
                'GradeStyle',
                parent=styles['Heading1'],
                fontSize=36,
                textColor=colors.HexColor(grade_color),
                alignment=1
            )
            desc = result.grade_description if hasattr(result, 'grade_description') else ''
            story.append(Paragraph(f"Grade: {result.grade} - {desc}", grade_style))
            story.append(Paragraph(f"Percentage: {result.percentage}%", normal_style))
            story.append(Spacer(1, 0.3*inch))
        
        # Revaluation History
        if history:
            story.append(Paragraph("Revaluation History", heading_style))
            story.append(Spacer(1, 0.1*inch))
            
            hist_data = [["Question", "Old Marks", "New Marks", "Reason"]]
            for record in history[:5]:  # Show last 5
                hist_data.append([
                    record.question_no,
                    str(record.old_marks),
                    str(record.new_marks),
                    record.reason[:30] + "..." if len(record.reason) > 30 else record.reason
                ])
            
            if len(history) > 5:
                hist_data.append(["", "", "", f"... and {len(history)-5} more changes"])
            
            t = Table(hist_data, colWidths=[1*inch, 1*inch, 1*inch, 2.5*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d7dd2')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
            ]))
            story.append(t)
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Generated by Blind Evaluator AI v1.0 | Accessibility First", normal_style))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        filename = f"Evaluation_Result_{register_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return StreamingResponse(
            buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except ImportError:
        raise HTTPException(status_code=500, detail="reportlab not installed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF export failed: {str(e)}")


# ============================================
# HTML REPORT (For Printing)
# ============================================

@router.get("/export/html/{register_number}", tags=["Export"])
async def export_html(register_number: str):
    """
    Generate HTML report for printing
    Used by: Print button in frontend
    """
    try:
        # Get data
        student = get_student_from_db(register_number)
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        evaluations = load_evaluations_from_db(register_number)
        result = get_final_result_from_db(register_number)
        history = get_revaluation_history_from_db(register_number)
        
        # Generate HTML
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Evaluation Result - {student.student_name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; max-width: 1000px; margin: 40px auto; padding: 20px; }}
                .header {{ text-align: center; border-bottom: 3px solid #2d7dd2; padding-bottom: 20px; }}
                .header h1 {{ color: #2d7dd2; margin: 0; }}
                .header h2 {{ color: #1a1a2e; margin: 5px 0; }}
                .section {{ margin: 20px 0; padding: 15px; background: #f5f7fa; border-radius: 8px; }}
                .section h3 {{ color: #2d7dd2; margin-top: 0; }}
                table {{ width: 100%; border-collapse: collapse; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background: #2d7dd2; color: white; }}
                .grade {{ text-align: center; font-size: 48px; font-weight: bold; padding: 20px; }}
                .grade-O {{ color: #ffd700; }}
                .grade-A {{ color: #2e7d32; }}
                .grade-B {{ color: #1565c0; }}
                .grade-C {{ color: #f57c00; }}
                .grade-D {{ color: #e65100; }}
                .grade-F {{ color: #c62828; }}
                .footer {{ text-align: center; margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #888; font-size: 12px; }}
                .print-btn {{ background: #2d7dd2; color: white; border: none; padding: 10px 30px; border-radius: 5px; font-size: 16px; cursor: pointer; }}
                .print-btn:hover {{ background: #1a5a9e; }}
                @media print {{
                    .no-print {{ display: none; }}
                    body {{ margin: 0; padding: 20px; }}
                }}
            </style>
        </head>
        <body>
            <div class="no-print" style="text-align: right; margin-bottom: 20px;">
                <button class="print-btn" onclick="window.print()">🖨️ Print / Save PDF</button>
            </div>
            
            <div class="header">
                <h1>🎤 BLIND EVALUATOR AI</h1>
                <h2>Evaluation Result Certificate</h2>
                <p>Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
            </div>
            
            <div class="section">
                <h3>👤 Student Details</h3>
                <table>
                    <tr><td><strong>Student Name:</strong></td><td>{student.student_name}</td></tr>
                    <tr><td><strong>Register Number:</strong></td><td>{register_number}</td></tr>
                    <tr><td><strong>Subject:</strong></td><td>{student.subject}</td></tr>
                    <tr><td><strong>Status:</strong></td><td>{"Completed" if result else "In Progress"}</td></tr>
                </table>
            </div>
            
            <div class="section">
                <h3>📝 Question Marks</h3>
                <table>
                    <tr>
                        <th>Question</th>
                        <th>Section</th>
                        <th>Marks Obtained</th>
                        <th>Max Marks</th>
                    </tr>
        """
        
        for eval_obj in evaluations:
            max_m = 3 if eval_obj.question_no.startswith("A") else (5 if eval_obj.question_no.startswith("B") else 10)
            html += f"""
                    <tr>
                        <td>{eval_obj.question_no}</td>
                        <td>{eval_obj.section}</td>
                        <td>{eval_obj.marks}</td>
                        <td>{max_m}</td>
                    </tr>
            """
        
        html += """
                </table>
            </div>
        """
        
        if result:
            grade_class = f"grade-{result.grade}"
            desc = result.grade_description if hasattr(result, 'grade_description') else ''
            html += f"""
            <div class="section">
                <h3>🏆 Final Results</h3>
                <table>
                    <tr><td><strong>Section A:</strong></td><td>{result.section_a}/{result.section_a_max if hasattr(result, 'section_a_max') else 15}</td></tr>
                    <tr><td><strong>Section B:</strong></td><td>{result.section_b}/{result.section_b_max if hasattr(result, 'section_b_max') else 25}</td></tr>
                    <tr><td><strong>Section C:</strong></td><td>{result.section_c}/{result.section_c_max if hasattr(result, 'section_c_max') else 20}</td></tr>
                    <tr><td><strong>Total Marks:</strong></td><td>{result.total_marks}/{result.max_marks if hasattr(result, 'max_marks') else 60}</td></tr>
                    <tr><td><strong>Percentage:</strong></td><td>{result.percentage}%</td></tr>
                </table>
                <div class="grade {grade_class}">{result.grade} - {desc}</div>
            </div>
            """
        
        if history:
            html += """
            <div class="section">
                <h3>📜 Revaluation History</h3>
                <table>
                    <tr>
                        <th>Question</th>
                        <th>Old Marks</th>
                        <th>New Marks</th>
                        <th>Reason</th>
                        <th>Date</th>
                    </tr>
            """
            for record in history:
                html += f"""
                    <tr>
                        <td>{record.question_no}</td>
                        <td>{record.old_marks}</td>
                        <td>{record.new_marks}</td>
                        <td>{record.reason}</td>
                        <td>{record.timestamp[:10] if record.timestamp else ''}</td>
                    </tr>
                """
            html += """
                </table>
            </div>
            """
        
        html += f"""
            <div class="footer">
                <p>Generated by Blind Evaluator AI v1.0 | Accessibility First</p>
                <p>System designed for blind and partially blind teachers</p>
            </div>
        </body>
        </html>
        """
        
        return HTMLResponse(content=html)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"HTML export failed: {str(e)}")


# ============================================
# VOICE COMMAND RESPONSE FOR EXPORT
# ============================================

def get_export_response(register_number: str, export_type: str):
    """
    Generate voice response for export commands
    Used by: action_engine.py
    """
    student = get_student_from_db(register_number)
    name = student.student_name if student else "Unknown Student"
    
    if export_type == "excel":
        return f"Excel report generated for {name}. File saved as Evaluation_Result_{register_number}.xlsx"
    elif export_type == "pdf":
        return f"PDF report generated for {name}. File saved as Evaluation_Result_{register_number}.pdf"
    elif export_type == "print":
        return f"Printing result for {name}. Please check the printer."
    else:
        return f"Report generated for {name}."
