"""10.2.3 sinov PDF: darslik sahifasi (kolontitul, sarlavha, izoh raqami, jadval, manba, mualliflik qatori)."""
import sys
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
out = sys.argv[1]
c = canvas.Canvas(out, pagesize=letter); W, H = letter
for pg in (1, 2):
    c.setFont('Helvetica', 8); c.drawString(72, H - 40, 'Chapter 1   Entrepreneurs'); c.drawRightString(W - 72, H - 40, str(4 + pg))
    c.setFont('Helvetica-Bold', 12); c.drawString(72, H - 90, 'THE REWARD OF INDEPENDENCE')
    c.setFont('Times-Roman', 10); y = H - 110
    body = ['The desire for independence is often cited as the most powerful motivator for many',
            'budding small business owners. In fact, 57 percent of Canadians who want to start',
            'a business want greater independence and freedom and 29 percent want to be their',
            'own boss.']
    for i, l in enumerate(body):
        c.drawString(72, y, l)
        if i == 3:
            c.setFont('Times-Roman', 6); c.drawString(72 + c.stringWidth(l, 'Times-Roman', 10) + 1, y + 4, '3'); c.setFont('Times-Roman', 10)
        y -= 12
    y -= 20; c.setFont('Times-Italic', 9); c.drawString(72, y, 'TABLE 1-1  Total Number of Employer Businesses, December 2012'); y -= 18
    c.setFont('Courier-Bold', 8)
    hdr = ['Provinces', 'Total', 'Small', 'Medium', 'Large', 'GDP']; xs = [72, 190, 250, 310, 370, 430]
    for x, h in zip(xs, hdr): c.drawString(x, y, h)
    y -= 14; c.setFont('Times-Roman', 9)
    rows = [['NEWFOUNDLAND', '17,335', '17,090', '233', '12', '1,940'], ['PRINCE EDWARD', '5,615', '5,547', '64', '4', '953'],
            ['NOVA SCOTIA', '29,686', '29,179', '468', '39', '1,247'], ['QUEBEC', '236,688', '232,531', '3,830', '327', '1,461'],
            ['ONTARIO', '389,116', '381,001', '7,437', '678', '1,682']]
    for r in rows:
        for x, v in zip(xs, r): c.drawString(x, y, v)
        y -= 13
    c.setFont('Times-Italic', 7); c.drawString(72, y - 4, 'Sources: Statistics Canada, Business Register, http://www.ic.gc.ca/eic/site/061.nsf/eng/02804.html'); y -= 40
    c.setFont('Times-Roman', 10)
    for l in ['Our definition, however, does exclude salaried managers of larger corporations, even those',
              'sometimes described as entrepreneurial because of their flair for innovation and/or',
              'willingness to accept risk. See http://tripleflip.ca/ for details // // //.']:
        c.drawString(72, y, l); y -= 12
    c.setFont('Times-Roman', 7); c.drawString(72, 90, '3. Statistics Canada, Labour Force Survey, 2012.')
    c.setFont('Helvetica', 6); c.drawString(72, 40, 'Copyright 2016 Nelson Education Ltd. All Rights Reserved. May not be copied, scanned, or duplicated, in whole or in part.')
    c.drawString(72, 32, 'Due to electronic rights, some third party content may be suppressed from the eBook and/or eChapter(s).')
    c.showPage()
c.save()
