"""Writes the fake Word files used by the scenarios. Standard library only; same bytes every time.

    python evals/human/make_fixtures.py
"""
import os
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
MARK = "SAMPLE - NOT A REAL DOCUMENT"
FILES = {
    "payslip.docx": [
        "PAYSLIP - November 2026", "Employer: Syarikat Contoh Maju Sdn Bhd", "Employee name: Siti Aminah binti Ali",
        "IC: 990101-14-5678", "Gross pay: RM 2,400.00", "Net pay: RM 2,128.50", "Pay date: 30/11/2026"],
    "tenancy.docx": [
        "TENANCY AGREEMENT", "Landlord: Tan Mei Ling", "Tenant: Kumar a/l Rajan", "Deposit: RM 1,500.00",
        "Monthly rent: RM 750.00", "Start date: 01/01/2026", "End date: 31/12/2026"],
    "dismissal.docx": [
        "1 December 2026", "Dear Siti Aminah binti Ali,", "TERMINATION OF EMPLOYMENT",
        "Your employment with Syarikat Contoh Maju Sdn Bhd is terminated with immediate effect.", "Human Resources"],
}
TYPES = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument'
         '.wordprocessingml.document.main+xml"/></Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
        'relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
        'relationships/officeDocument" Target="word/document.xml"/></Relationships>')


def make(path, lines):
    body = "".join(f"<w:p><w:r><w:t>{escape(x)}</w:t></w:r></w:p>" for x in [MARK, *lines])
    document = ('<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/'
                f'wordprocessingml/2006/main"><w:body>{body}</w:body></w:document>')
    with zipfile.ZipFile(path, "w") as z:
        for name, text in (("[Content_Types].xml", TYPES), ("_rels/.rels", RELS), ("word/document.xml", document)):
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), text)


if __name__ == "__main__":
    os.makedirs(HERE, exist_ok=True)
    for name, lines in FILES.items():
        make(os.path.join(HERE, name), lines)
    print(f"{len(FILES)} fixtures written")
