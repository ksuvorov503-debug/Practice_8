import os
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML
from docx import Document

TEMPLATE_DIR = "templates"
EXPORT_DIR = "parchments"

class TemplateEngine:
    def __init__(self):
        os.makedirs(EXPORT_DIR, exist_ok=True)
        self.env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))

    def export_from_template(self, quest: dict, template_name: str, as_pdf: bool = True):
        template = self.env.get_template(template_name)
        html_content = template.render(quest=quest)
        filename_base = f"{EXPORT_DIR}/{quest['id']}_{quest['title'].replace(' ', '_')}"
        if as_pdf:
            HTML(string=html_content).write_pdf(f"{filename_base}.pdf")
        else:
            doc = Document()
            doc.add_paragraph(quest['title'])
            doc.add_paragraph(quest['difficulty'])
            doc.add_paragraph(str(quest['reward']))
            doc.add_paragraph(quest['description'])
            doc.save(f"{filename_base}.docx")
