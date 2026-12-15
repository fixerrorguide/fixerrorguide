"""Dryer + Fridge cheat sheets — companion to make_cheatsheet.py (same layout/branding).

IMPORTANT (honesty rule): our verified code coverage is washers only. Dryers and
fridges do not use standardised brand error codes the way washers do, so these
sheets are organised by SYMPTOM with common causes and first safe checks —
no invented brand error codes.
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER

BASE = os.path.dirname(os.path.abspath(__file__))
NAVY = colors.HexColor("#0a2540")
ORG = colors.HexColor("#f97316")
LIGHT = colors.HexColor("#eef3f8")

title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=NAVY, alignment=TA_CENTER)
sub = ParagraphStyle("s", fontName="Helvetica", fontSize=10.5, leading=14, textColor=colors.HexColor("#425466"), alignment=TA_CENTER)
brand = ParagraphStyle("b", fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=colors.white)
cellh = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=NAVY)
cell = ParagraphStyle("x", fontName="Helvetica", fontSize=9.3, leading=12.3, textColor=colors.HexColor("#1a2b3c"))
foot = ParagraphStyle("f", fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#687385"), alignment=TA_CENTER)

DRYER = [
 ("Runs but no heat",
  "Heating element or thermal fuse failed — often because a clogged vent let the dryer overheat.",
  "Clean the lint filter, then run the dryer and check the outside vent: air should blow out strong. Weak airflow means a blocked vent run."),
 ("Won't start at all",
  "Door switch not engaging, a blown thermal fuse, or no power reaching the dryer.",
  "Push the door firmly until it clicks. Check the plug and the breaker before anything else."),
 ("Motor hums, drum won't tumble",
  "Snapped drive belt — the single most common dryer failure.",
  "Open the door and turn the drum by hand: if it spins far too easily with no resistance, the belt has snapped."),
 ("Takes forever to dry",
  "Restricted airflow from lint build-up in the vent hose or wall duct.",
  "Disconnect the vent hose and clear it end to end. A load that suddenly dries normally with a clear vent confirms it."),
 ("Stops mid-cycle",
  "Overheating from a blocked vent, a failing cycling thermostat, or an overheating motor.",
  "Clean the full vent run, let the dryer cool completely, then retry with a small load."),
 ("Loud thumping or squealing",
  "Worn drum rollers, idler pulley or a stretched belt.",
  "Empty the drum and spin it by hand — a thump once per turn points to a roller or something caught at the drum seam."),
 ("Trips the breaker",
  "A shorted heating element or motor fault — an electrical problem, not a settings issue.",
  "Stop, unplug, and do not keep resetting the breaker: a technician should test it before it runs again."),
]

FRIDGE = [
 ("Not cooling enough",
  "Dirty condenser coils, blocked internal vents, or a failing evaporator fan.",
  "Unplug, pull the fridge out and vacuum the condenser coils. Check nothing inside blocks the air vents."),
 ("Freezer cold, fridge warm",
  "Airflow between the two sections is blocked, or the defrost system is failing and icing the vent.",
  "Do not overpack. Check the vent between freezer and fridge is open and not iced over."),
 ("Runs constantly, never stops",
  "Dirty coils working overtime, a warm room, or a door gasket leaking cold air.",
  "Clean the coils, then do the paper test: close the door on a sheet of paper — if it slides out easily, the gasket leaks."),
 ("Water inside or on the floor",
  "A blocked defrost drain, or a cracked drain pan underneath.",
  "Find the drain hole at the back of the fridge section and clear it gently with warm water."),
 ("Ice maker stopped making ice",
  "Water inlet valve fault, a frozen fill line, or the maker switched off by its arm or switch.",
  "Confirm the water line is turned on and the ice maker arm/switch is in the on position."),
 ("Heavy frost in the freezer",
  "Door left ajar, a worn gasket, or a defrost heater/timer fault.",
  "Check the door seals fully all round. Frost that returns within days means the defrost system needs a technician."),
 ("Clicking, then silence — won't start",
  "Failed start relay on the compressor — often an inexpensive part.",
  "Unplug for 10 minutes and retry. Repeated clicking without the compressor starting is a relay job for a pro."),
 ("Loud buzzing or rattling",
  "A fan blade hitting ice build-up, or the fridge is not level.",
  "Level the front feet. If the noise comes from the freezer fan area, check for ice around the fan cover."),
]


def build(rows, doc_title, heading, intro, filename, safety):
    story = [Paragraph(heading, title), Paragraph(intro, sub), Spacer(1, 5 * mm)]
    data = [[Paragraph("SYMPTOM", brand), Paragraph("WHAT IT USUALLY MEANS", brand), Paragraph("FIRST SAFE CHECK", brand)]]
    for s, m, c in rows:
        data.append([Paragraph(s, cellh), Paragraph(m, cell), Paragraph(c, cell)])
    t = Table(data, colWidths=[38 * mm, 66 * mm, 76 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, 0), 1.2, ORG),
    ]))
    story += [t, Spacer(1, 5 * mm),
              Paragraph("Full step-by-step washer code guides, repair costs and more free tools:", foot),
              Paragraph("fixerrorguide.netlify.app", ParagraphStyle("u", parent=foot, textColor=ORG, fontName="Helvetica-Bold")),
              Spacer(1, 2 * mm),
              Paragraph(safety, foot)]
    out = os.path.join(BASE, "public", filename)
    SimpleDocTemplate(out, pagesize=A4, topMargin=14 * mm, bottomMargin=12 * mm,
                      leftMargin=15 * mm, rightMargin=15 * mm,
                      title=doc_title, author="FixErrorGuide").build(story)
    print("PDF written:", out, os.path.getsize(out), "bytes")


build(DRYER, "Dryer Troubleshooting Cheat Sheet — FixErrorGuide",
      "Dryer Troubleshooting Cheat Sheet",
      "Most dryers don't show standardised error codes like washers do — faults announce themselves as symptoms. "
      "Find yours below: what it usually means, and the first safe check to try yourself.",
      "dryer-troubleshooting-cheat-sheet.pdf",
      "Safety first: unplug the dryer before any check beyond the door and filter, and never bypass a thermal fuse or door switch — they are fire-safety parts.")

build(FRIDGE, "Fridge Troubleshooting Cheat Sheet — FixErrorGuide",
      "Fridge Troubleshooting Cheat Sheet",
      "Fridge fault codes vary wildly between brands, so this sheet is organised by symptom instead: "
      "what yours usually means, and the first safe check to try yourself.",
      "fridge-troubleshooting-cheat-sheet.pdf",
      "Safety first: unplug the fridge before cleaning coils or clearing drains, and never puncture or pry at frost near refrigerant lines.")
