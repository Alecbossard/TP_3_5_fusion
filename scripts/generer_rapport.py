"""Exporte docs/rapport.md en PDF; necessite reportlab et pillow."""
from html import escape
from pathlib import Path
import re

from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'


def diagramme(classes):
    dessin = Drawing(510, 205)

    def boite(x, y, titre, lignes, largeur=150):
        dessin.add(Rect(x,y,largeur,60,strokeColor=colors.HexColor('#334155'),fillColor=colors.HexColor('#f1f5f9')))
        dessin.add(String(x+6,y+45,titre,fontName='Helvetica-Bold',fontSize=9))
        for i, ligne in enumerate(lignes):
            dessin.add(String(x+6,y+30-i*11,ligne,fontName='Helvetica',fontSize=8))

    def fleche(x1,y1,x2,y2,texte=''):
        dessin.add(Line(x1,y1,x2,y2,strokeColor=colors.HexColor('#334155')))
        if y1 == y2:
            dessin.add(Polygon([x2,y2,x2-5,y2+3,x2-5,y2-3],fillColor=colors.HexColor('#334155')))
        else:
            dessin.add(Polygon([x2,y2,x2-3,y2+5,x2+3,y2+5],fillColor=colors.HexColor('#334155')))
        if texte:
            dessin.add(String(min(x1,x2)+3,(y1+y2)/2+5,texte,fontSize=7))

    if classes:
        boite(0,140,'Application',['file Ivy, panneau Tk','actualiser(), traiter_message()'])
        boite(180,140,'ControleurFusion',['etat, objets','parole/geste/pointage/valider'])
        boite(360,140,'ContexteFusion',['slots, origines, clics, dates','affecter(), reinitialiser()'])
        boite(0,25,'Agents Ivy',['sra5 / OneDollarIvy','Palette / ppilot5'])
        boite(180,25,'Objet',['id, forme, couleur, x, y','contient(point)'])
        fleche(150,170,180,170)
        fleche(330,170,360,170)
        fleche(75,140,75,85,'messages')
        fleche(255,140,255,85,'contient')
    else:
        boite(0,140,'REPOS',['entree -> collecte','annuler / delai -> reset'])
        boite(180,140,'COLLECTE',['stocker et apparier','3 s ou valider -> verifier'])
        boite(360,140,'ATTENTE',['incomplet ou palette absente','complement -> collecte'])
        boite(0,25,'ERREUR',['conflit ou prelevement vide','annuler / delai -> repos'])
        boite(180,25,'EXECUTION',['garde satisfaite','succes -> repos'])
        boite(360,25,'AMBIGUITE',['selection non unique','precision puis valider'])
        fleche(150,170,180,170)
        fleche(330,170,360,170,'incomplet')
        fleche(255,140,255,85,'pret')
        fleche(330,55,360,55)
        dessin.add(String(0,5,'Annuler et expiration remettent tout etat stable au REPOS. Details : matrice ci-dessous.',fontSize=8))
    return dessin


def main():
    font = Path('C:/Windows/Fonts/arial.ttf')
    if font.is_file():
        pdfmetrics.registerFont(TTFont('Rapport', str(font)))
        pdfmetrics.registerFont(TTFont('RapportBold', 'C:/Windows/Fonts/arialbd.ttf'))
        pdfmetrics.registerFontFamily('Rapport', normal='Rapport', bold='RapportBold')
        normal, gras = 'Rapport', 'RapportBold'
    else:
        normal, gras = 'Helvetica', 'Helvetica-Bold'
    styles = getSampleStyleSheet()
    styles['BodyText'].fontName, styles['BodyText'].fontSize, styles['BodyText'].leading = normal, 9, 12
    for nom in ['Title','Heading1','Heading2']:
        styles[nom].fontName = gras
        styles[nom].keepWithNext = True
    cellule = ParagraphStyle('Cellule',fontName=normal,fontSize=7.5,leading=10)

    def texte(s, style='BodyText'):
        s = escape(s)
        s = re.sub(r'`([^`]+)`',r'<font name="Courier">\1</font>',s)
        s = re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
        return Paragraph(s,styles[style])

    lignes = (DOCS/'rapport.md').read_text(encoding='utf-8').splitlines()
    elements, i = [], 0
    while i < len(lignes):
        ligne = lignes[i]
        if not ligne.strip():
            i += 1
            continue
        if ligne.startswith('```'):
            bloc = []
            i += 1
            while i < len(lignes) and not lignes[i].startswith('```'):
                bloc.append(lignes[i]); i += 1
            elements.append(diagramme(any('classDiagram' in s for s in bloc)))
        elif ligne.startswith('|'):
            tableau = []
            while i < len(lignes) and lignes[i].startswith('|'):
                valeurs = [s.strip() for s in lignes[i].strip('|').split('|')]
                if not all(re.fullmatch(r'[-: ]+',s) for s in valeurs):
                    tableau.append([Paragraph(escape(s),cellule) for s in valeurs])
                i += 1
            t = Table(tableau,colWidths=[510/len(tableau[0])]*len(tableau[0]),repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e2e8f0')),
                ('GRID',(0,0),(-1,-1),.3,colors.lightgrey),('VALIGN',(0,0),(-1,-1),'TOP'),
                ('BOTTOMPADDING',(0,0),(-1,-1),5)]))
            elements.extend([t,Spacer(1,8)])
            continue
        elif ligne.startswith('!['):
            image = DOCS / re.search(r'\(([^)]+)\)',ligne)[1]
            elements.append(Image(str(image),width=390,height=292.5,hAlign='CENTER'))
        elif ligne.startswith('# '):
            elements.append(texte(ligne[2:],'Title'))
        elif ligne.startswith('## '):
            elements.append(texte(ligne[3:],'Heading2'))
        else:
            paragraphe = [ligne]
            i += 1
            while i < len(lignes) and lignes[i].strip() and not lignes[i].startswith(('#','|','```','![')):
                paragraphe.append(lignes[i]); i += 1
            elements.append(texte(' '.join(paragraphe)))
            continue
        i += 1

    document = SimpleDocTemplate(str(DOCS/'rapport.pdf'),pagesize=(595.28,841.89),
                                leftMargin=42,rightMargin=42,topMargin=35,bottomMargin=35,
                                title='TP 3-5 - Fusion multimodale',author='Guilhem Carmouze')
    def pied(canvas, doc):
        canvas.setFont('Helvetica',8)
        canvas.drawRightString(552,20,str(doc.page))
    document.build(elements,onFirstPage=pied,onLaterPages=pied)
    print('Rapport PDF genere :',document.page,'pages')


if __name__ == '__main__':
    main()
