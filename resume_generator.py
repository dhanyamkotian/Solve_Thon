import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkfont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageTemplate, Frame
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from pathlib import Path
import os
from reportlab.lib import colors as rl_colors
import re

def generate_pdf():
    name = entry_name.get().strip()
    email = entry_email.get().strip()
    phone = entry_phone.get().strip()
    linkedin = entry_linkedin.get().strip() if 'entry_linkedin' in globals() else ''
    # normalize LinkedIn URL to include scheme so PDF link works
    if linkedin and not linkedin.lower().startswith(('http://', 'https://')):
        linkedin = 'https://' + linkedin
    about = text_about.get("1.0", tk.END).strip()
    degree = entry_degree.get().strip()
    degree_cgpa = entry_degree_cgpa.get().strip() if 'entry_degree_cgpa' in globals() else ''
    college = entry_college.get().strip() if 'entry_college' in globals() else ''
    school_12 = entry_12th_school.get().strip() if 'entry_12th_school' in globals() else ''
    perc_12 = entry_12th.get().strip() if 'entry_12th' in globals() else ''
    school_10 = entry_10th_school.get().strip() if 'entry_10th_school' in globals() else ''
    perc_10 = entry_10th.get().strip() if 'entry_10th' in globals() else ''
    projects = text_projects.get("1.0", tk.END).strip()
    internships = text_internships.get("1.0", tk.END).strip()
    certifications = text_certifications.get("1.0", tk.END).strip()
    achievements = text_achievements.get("1.0", tk.END).strip()
    languages = entry_languages.get().strip()

    if not name:
        messagebox.showerror("Error", "Name is required!")
        return

    # Validate email
    if not email:
        messagebox.showerror("Error", "Email is required!")
        return
    email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    if not re.match(email_pattern, email):
        messagebox.showerror("Error", "Please enter a valid email address.")
        return

    # Validate phone - ensure exactly 10 digits
    phone_digits = ''.join(ch for ch in phone if ch.isdigit())
    if len(phone_digits) != 10:
        messagebox.showerror("Error", "Phone must be exactly 10 digits.")
        return
    phone = phone_digits

    # Validate Degree CGPA if provided (numeric, 0-10)
    if degree_cgpa:
        try:
            cgpa_val = float(degree_cgpa.replace(',', '.'))
        except ValueError:
            messagebox.showerror("Error", "Degree CGPA must be a number (e.g. 8.5).")
            return
        if not (0 <= cgpa_val <= 10):
            messagebox.showerror("Error", "Degree CGPA must be between 0 and 10.")
            return
        # normalize formatting
        degree_cgpa = str(cgpa_val).rstrip('0').rstrip('.')

    try:
        downloads = Path.home() / "Downloads"
        downloads.mkdir(parents=True, exist_ok=True)
        file_name = f"{name.replace(' ', '_')}_Resume.pdf"
        file_path = downloads / file_name

        # Enhanced margins and document setup for professional look
        doc = SimpleDocTemplate(str(file_path), pagesize=letter,
                                rightMargin=54, leftMargin=54,
                                topMargin=48, bottomMargin=48)
        
        elements = []

        styles = getSampleStyleSheet()
        normal = styles["Normal"]
        
        # Professional color palette
        PRIMARY_COLOR = '#1a3a52'  # Professional dark blue
        ACCENT_COLOR = '#0066cc'   # Accent blue
        SECTION_COLOR = '#2c5aa0'  # Section blue
        TEXT_COLOR = '#222222'     # Dark text
        
        # Create custom styles for professional look
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=rl_colors.HexColor(PRIMARY_COLOR),
            spaceAfter=4,
            alignment=1,  # Center
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'Subtitle',
            parent=normal,
            fontSize=10,
            textColor=rl_colors.HexColor(TEXT_COLOR),
            alignment=1,  # Center
            spaceAfter=12
        )
        
        section_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading2'],
            fontSize=11,
            textColor=rl_colors.HexColor(SECTION_COLOR),
            spaceBefore=10,
            spaceAfter=8,
            fontName='Helvetica-Bold',
            borderColor=rl_colors.HexColor(SECTION_COLOR),
            borderWidth=1.5,
            borderPadding=6,
            borderRadius=2
        )

        # Add name as title (centered and styled)
        elements.append(Paragraph(name.upper(), title_style))
        
        # Add a decorative line
        line_table = Table([[''], ], colWidths=[letter[0]-108])
        line_table.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (-1, -1), 2, rl_colors.HexColor(SECTION_COLOR)),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ]))
        elements.append(line_table)
        elements.append(Spacer(1, 0.1 * inch))

        # Contact information with nice formatting
        contact = ""
        if email:
            contact += f"<b>Email:</b> {email}"
        if phone:
            if contact:
                contact += " &nbsp;&nbsp;|&nbsp;&nbsp; "
            contact += f"<b>Phone:</b> {phone}"
        if linkedin:
            if contact:
                contact += " &nbsp;&nbsp;|&nbsp;&nbsp; "
            contact += f"<b>LinkedIn:</b> <a href=\"{linkedin}\" color=\"{ACCENT_COLOR}\">{linkedin}</a>"
        if contact:
            contact_style = ParagraphStyle('Contact', parent=normal, fontSize=9, 
                                          textColor=rl_colors.HexColor(TEXT_COLOR),
                                          alignment=1)  # Center
            elements.append(Paragraph(contact, contact_style))
            elements.append(Spacer(1, 0.2 * inch))

        def add_section_title(title):
            elements.append(Paragraph(title, section_style))

        def add_multiline_list(text):
            list_style = ParagraphStyle('ListItem', parent=normal, fontSize=10, 
                                       leftIndent=18, spaceAfter=6,
                                       textColor=rl_colors.HexColor(TEXT_COLOR))
            for line in [l.strip() for l in text.splitlines() if l.strip()]:
                elements.append(Paragraph(f"• {line}", list_style))

        # About Me section
        if about:
            add_section_title("ABOUT ME")
            about_style = ParagraphStyle('About', parent=normal, fontSize=10, 
                                        spaceAfter=10,
                                        textColor=rl_colors.HexColor(TEXT_COLOR),
                                        alignment=4)  # Justify
            elements.append(Paragraph(about.replace('\n', '<br />'), about_style))
            elements.append(Spacer(1, 0.15 * inch))

        # Education section
        add_section_title("EDUCATION")
        edu_style = ParagraphStyle('Education', parent=normal, fontSize=10, spaceAfter=5,
                                  textColor=rl_colors.HexColor(TEXT_COLOR))
        if degree or degree_cgpa or college:
            deg_text = ''
            if degree:
                deg_text += degree
                if degree_cgpa:
                    deg_text += f' (CGPA: {degree_cgpa})'
            if college:
                deg_text += (f', {college}' if deg_text else college)
            elements.append(Paragraph(f"<b>Degree:</b> {deg_text}", edu_style))
        if school_12 or perc_12:
            s12 = ''
            if school_12:
                s12 += school_12
            if perc_12:
                s12 += (f' - {perc_12}' if s12 else perc_12)
            elements.append(Paragraph(f"<b>12th:</b> {s12}", edu_style))
        if school_10 or perc_10:
            s10 = ''
            if school_10:
                s10 += school_10
            if perc_10:
                s10 += (f' - {perc_10}' if s10 else perc_10)
            elements.append(Paragraph(f"<b>10th:</b> {s10}", edu_style))
        elements.append(Spacer(1, 0.15 * inch))

        # Projects
        if projects:
            add_section_title("PROJECTS")
            add_multiline_list(projects)
            elements.append(Spacer(1, 0.15 * inch))

        # Internships
        if internships:
            add_section_title("INTERNSHIPS")
            add_multiline_list(internships)
            elements.append(Spacer(1, 0.15 * inch))

        # Certifications
        if certifications:
            add_section_title("CERTIFICATIONS")
            add_multiline_list(certifications)
            elements.append(Spacer(1, 0.15 * inch))

        # Achievements & Extracurricular
        if achievements:
            add_section_title("ACHIEVEMENTS & EXTRACURRICULAR")
            add_multiline_list(achievements)
            elements.append(Spacer(1, 0.15 * inch))

        # Languages
        if languages:
            add_section_title("LANGUAGES")
            lang_style = ParagraphStyle('Languages', parent=normal, fontSize=10,
                                       textColor=rl_colors.HexColor(TEXT_COLOR))
            elements.append(Paragraph(languages, lang_style))

        # Build PDF with all styled elements
        doc.build(elements)

        # Friendly prompt with option to open file
        prompt = (
            "✓ Professional resume created successfully!\n\n"
            "Would you like to open it now?"
        )
        if messagebox.askyesno("Resume Ready", prompt):
            try:
                os.startfile(str(file_path))
            except Exception:
                messagebox.showinfo("Opened", "Couldn't open the file automatically, but it's in Downloads.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to generate PDF:\n{e}")

# ------------------ GUI ------------------

root = tk.Tk()
root.title("Resume")
root.geometry("1000x950")

# Color scheme
BG_COLOR = "#f5f7fa"
HEADER_BG = "#1a3a52"
SECTION_BG = "#ffffff"
LABEL_COLOR = "#2c5aa0"
INPUT_BG = "#ffffff"
INPUT_FG = "#222222"
BUTTON_COLOR = "#0066cc"
BUTTON_HOVER = "#0052a3"
LABEL_TEXT = "#1a3a52"

root.configure(bg=BG_COLOR)

# Fonts & styles
label_font = tkfont.Font(root=root, family="Segoe UI", size=11, weight="bold")
title_font = tkfont.Font(root=root, family="Segoe UI", size=20, weight="bold")
subtitle_font = tkfont.Font(root=root, family="Segoe UI", size=10, weight="normal")
button_font = tkfont.Font(root=root, family="Segoe UI", size=12, weight="bold")

# Header frame with gradient effect
header_frame = tk.Frame(root, bg=HEADER_BG, height=90)
header_frame.pack(fill='x', padx=0, pady=0)
header_frame.pack_propagate(False)

title_label = tk.Label(header_frame, text="Resume", font=title_font, 
                       bg=HEADER_BG, fg="white")
title_label.pack(pady=(12, 2))

# Main container
container = tk.Frame(root, bg=BG_COLOR)
container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

# Canvas and Scrollbar for scrollable form
canvas = tk.Canvas(container, bg=BG_COLOR, highlightthickness=0)
scrollbar = tk.Scrollbar(container, orient='vertical', command=canvas.yview)
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
canvas.configure(yscrollcommand=scrollbar.set)

# Main frame inside canvas with professional styling
main_frame = tk.Frame(canvas, bg=SECTION_BG)
main_frame.pack(fill=tk.BOTH, expand=True)
canvas_window = canvas.create_window((0, 0), window=main_frame, anchor='nw')

# Bind mousewheel scrolling
def on_mousewheel(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), 'units')
root.bind_all("<MouseWheel>", on_mousewheel)

# Update scroll region
def update_scroll_region():
    main_frame.update_idletasks()
    canvas.configure(scrollregion=canvas.bbox('all'))

# Configure grid for 2-column balanced layout
main_frame.columnconfigure(0, weight=0, minsize=20)  # Left padding
main_frame.columnconfigure(1, weight=1, minsize=140)  # Left column label
main_frame.columnconfigure(2, weight=1, minsize=200)  # Left column input
main_frame.columnconfigure(3, weight=1, minsize=140)  # Right column label
main_frame.columnconfigure(4, weight=1, minsize=200)  # Right column input
main_frame.columnconfigure(5, weight=0, minsize=20)  # Right padding

# Helper function to create styled labels
def make_label(r, c, text):
    lbl = tk.Label(main_frame, text=text, anchor='w', font=label_font, 
                   bg=SECTION_BG, fg=LABEL_COLOR, justify='left')
    lbl.grid(row=r, column=c, sticky='w', padx=(20, 10), pady=10)
    return lbl

# Helper function to create styled entry widgets
def make_entry(r, c, width=35, colspan=1):
    entry = tk.Entry(main_frame, width=width, font=('Segoe UI', 10),
                     bg=INPUT_BG, fg=INPUT_FG, relief='solid', bd=1,
                     insertbackground=BUTTON_COLOR)
    entry.configure(highlightthickness=1, highlightcolor=BUTTON_COLOR, highlightbackground='#ddd')
    entry.grid(row=r, column=c, columnspan=colspan, sticky='ew', padx=(10, 20), pady=10)
    return entry

# Helper function to create styled text widgets
def make_text(height, width=45):
    text_frame = tk.Frame(main_frame, bg=SECTION_BG)
    text = tk.Text(text_frame, height=height, width=width, font=('Segoe UI', 10),
                   bg=INPUT_BG, fg=INPUT_FG, relief='solid', bd=1,
                   wrap=tk.WORD, insertbackground=BUTTON_COLOR)
    text.configure(highlightthickness=1, highlightcolor=BUTTON_COLOR, highlightbackground='#ddd')
    scroll = tk.Scrollbar(text_frame, command=text.yview)
    text.configure(yscrollcommand=scroll.set)
    text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scroll.pack(side=tk.RIGHT, fill=tk.Y)
    return text_frame, text

# Section dividers
def add_section_divider(row):
    divider = tk.Frame(main_frame, bg="#e0e0e0", height=1)
    divider.grid(row=row, column=0, columnspan=6, sticky='ew', padx=20, pady=(15, 5))
    return row + 1

# Form content
row = 0

# Contact Information Section
section_label = tk.Label(main_frame, text="CONTACT INFORMATION", font=tkfont.Font(root=root, family="Segoe UI", size=11, weight="bold"),
                        bg=SECTION_BG, fg=BUTTON_COLOR)
section_label.grid(row=row, column=0, columnspan=6, sticky='w', padx=20, pady=(20, 10))
row += 1

# Full Name (spans 2 cols)
make_label(row, 1, "Full Name *")
entry_name = make_entry(row, 2, colspan=3)
row += 1

# Email and Phone side by side
make_label(row, 1, "Email *")
entry_email = make_entry(row, 2)
make_label(row, 3, "Phone *")
entry_phone = make_entry(row, 4)
row += 1

# LinkedIn (spans 2 cols)
make_label(row, 1, "LinkedIn Profile")
entry_linkedin = make_entry(row, 2, colspan=3)
row += 1

row = add_section_divider(row)

# Professional Summary Section
section_label = tk.Label(main_frame, text="PROFESSIONAL SUMMARY", font=tkfont.Font(root=root, family="Segoe UI", size=11, weight="bold"),
                        bg=SECTION_BG, fg=BUTTON_COLOR)
section_label.grid(row=row, column=0, columnspan=6, sticky='w', padx=20, pady=(10, 10))
row += 1

make_label(row, 1, "About Me")
about_frame, text_about = make_text(4, 45)
about_frame.grid(row=row, column=2, columnspan=3, sticky='ew', padx=(10, 20), pady=10)
row += 1

row = add_section_divider(row)

# Education Section
section_label = tk.Label(main_frame, text="EDUCATION", font=tkfont.Font(root=root, family="Segoe UI", size=11, weight="bold"),
                        bg=SECTION_BG, fg=BUTTON_COLOR)
section_label.grid(row=row, column=0, columnspan=6, sticky='w', padx=20, pady=(10, 10))
row += 1

# Degree and Degree CGPA side by side
make_label(row, 1, "Degree")
entry_degree = make_entry(row, 2)
make_label(row, 3, "Degree CGPA")
entry_degree_cgpa = make_entry(row, 4)
row += 1

# College Name (spans 3 cols)
make_label(row, 1, "College Name")
entry_college = make_entry(row, 2, colspan=3)
row += 1

# 12th School and Percentage side by side
make_label(row, 1, "12th School")
entry_12th_school = make_entry(row, 2)
make_label(row, 3, "12th Percentage")
entry_12th = make_entry(row, 4)
row += 1

# 10th School and Percentage side by side
make_label(row, 1, "10th School")
entry_10th_school = make_entry(row, 2)
make_label(row, 3, "10th Percentage")
entry_10th = make_entry(row, 4)
row += 1

row = add_section_divider(row)

# Experience & Achievements Section
section_label = tk.Label(main_frame, text="EXPERIENCE & ACHIEVEMENTS", font=tkfont.Font(root=root, family="Segoe UI", size=11, weight="bold"),
                        bg=SECTION_BG, fg=BUTTON_COLOR)
section_label.grid(row=row, column=0, columnspan=6, sticky='w', padx=20, pady=(10, 10))
row += 1

make_label(row, 1, "Projects")
projects_frame, text_projects = make_text(5, 45)
projects_frame.grid(row=row, column=2, columnspan=3, sticky='ew', padx=(10, 20), pady=10)
row += 1

make_label(row, 1, "Internships")
interns_frame, text_internships = make_text(4, 45)
interns_frame.grid(row=row, column=2, columnspan=3, sticky='ew', padx=(10, 20), pady=10)
row += 1

make_label(row, 1, "Certifications")
certs_frame, text_certifications = make_text(4, 45)
certs_frame.grid(row=row, column=2, columnspan=3, sticky='ew', padx=(10, 20), pady=10)
row += 1

make_label(row, 1, "Achievements")
ach_frame, text_achievements = make_text(4, 45)
ach_frame.grid(row=row, column=2, columnspan=3, sticky='ew', padx=(10, 20), pady=10)
row += 1

row = add_section_divider(row)

# Additional Information Section
section_label = tk.Label(main_frame, text="ADDITIONAL INFORMATION", font=tkfont.Font(root=root, family="Segoe UI", size=11, weight="bold"),
                        bg=SECTION_BG, fg=BUTTON_COLOR)
section_label.grid(row=row, column=0, columnspan=6, sticky='w', padx=20, pady=(10, 10))
row += 1

make_label(row, 1, "Languages")
entry_languages = make_entry(row, 2, colspan=3)
row += 1

row += 1  # Extra spacing before button

# Generate Button
btn_frame = tk.Frame(main_frame, bg=SECTION_BG)
btn_frame.grid(row=row, column=1, columnspan=4, pady=(10, 30), sticky='ew', padx=(10, 20))

def on_enter(e):
    generate_btn.config(bg=BUTTON_HOVER)

def on_leave(e):
    generate_btn.config(bg=BUTTON_COLOR)

generate_btn = tk.Button(btn_frame, text="Generate", command=generate_pdf, 
                         width=50, bg=BUTTON_COLOR, fg="white", font=button_font, 
                         padx=20, pady=12, cursor="hand2", relief='raised', bd=0,
                         activebackground=BUTTON_HOVER, activeforeground="white")
generate_btn.pack(fill='x')
generate_btn.bind("<Enter>", on_enter)
generate_btn.bind("<Leave>", on_leave)

# Update scroll region
update_scroll_region()

# Bind canvas resize to update window width
def on_frame_configure(event):
    canvas.configure(scrollregion=canvas.bbox('all'))

main_frame.bind('<Configure>', on_frame_configure)

root.mainloop()