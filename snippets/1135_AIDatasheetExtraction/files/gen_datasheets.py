"""Builds four fictional IMU datasheets (PDF) with deliberate traps, plus the answer key."""
import json, os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak)

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
H1 = ParagraphStyle("h1", fontName="DVB", fontSize=17, leading=21, spaceAfter=4)
H2 = ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4)
P = ParagraphStyle("p", fontName="DV", fontSize=8.8, leading=12)
NOTE = ParagraphStyle("n", fontName="DV", fontSize=7.4, leading=9.6, textColor=colors.HexColor("#333333"))
CELL = ParagraphStyle("c", fontName="DV", fontSize=7.8, leading=9.6)
CELLB = ParagraphStyle("cb", fontName="DVB", fontSize=7.8, leading=9.6)

def table(header, rows, widths):
    data = [[Paragraph(h, CELLB) for h in header]] + [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e6e6")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t

SPEC_W = [44, 46, 14, 16, 14, 26]
SPEC_H = ["Parameter", "Test condition", "Min.", "Typ.<super>(1)</super>", "Max.", "Unit"]

def build(part, path):
    story = []
    def footer(c, d):
        c.saveState(); c.setFont("DV", 7)
        c.drawString(18 * mm, 10 * mm, f"{part['vendor']}  ·  {part['doc']}  ·  {part['name']} datasheet")
        c.drawRightString(192 * mm, 10 * mm, f"Page {d.page}"); c.restoreState()
    story += [Paragraph(f"{part['name']}", H1),
              Paragraph(part["subtitle"], P), Spacer(1, 6),
              Paragraph("Features", H2)]
    story += [Paragraph("•  " + f, P) for f in part["features"]]
    story += [Paragraph("Applications", H2)] + [Paragraph("•  " + a, P) for a in part["applications"]]
    story += [Paragraph("Description", H2)] + [Paragraph(x, P) for x in part["description"]]
    story += [PageBreak()]
    for title, rows in part["tables"]:
        story += [Paragraph(title, H2), table(SPEC_H, rows, SPEC_W), Spacer(1, 4)]
    story += [Paragraph("Notes", H2)] + [Paragraph(n, NOTE) for n in part["notes"]]
    story += [PageBreak(), Paragraph("Functional description", H2)] + [Paragraph(x, P) for x in part["functional"]]
    story += [Paragraph("Pin description", H2), table(["Pin", "Name", "Function"], part["pins"], [14, 30, 116])]
    story += [PageBreak(), Paragraph("Absolute maximum ratings", H2),
              table(["Symbol", "Ratings", "Maximum value", "Unit"], part["absmax"], [24, 70, 40, 26]),
              Paragraph("Stresses above those listed may cause permanent damage to the device. Exposure to maximum rating conditions for extended periods may affect device reliability.", NOTE),
              Paragraph("Package information", H2)] + [Paragraph(x, P) for x in part["package"]]
    story += [Paragraph("Ordering information", H2),
              table(["Ordering code", "Temperature grade", "Package", "Packing"], part["ordering"], [40, 50, 35, 35]),
              Spacer(1, 8), Paragraph(f"{part['doc']} – information subject to change without notice.", NOTE)]
    SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                      bottomMargin=16 * mm, title=f"{part['name']} datasheet").build(story, onFirstPage=footer, onLaterPages=footer)

FS_A = "±2, ±4, ±8, ±16"; FS_G = "±125, ±250, ±500, ±1000, ±2000"
common_pins = [["1", "SDO/SA0", "SPI serial data out / I²C address bit"], ["2", "INT1", "Programmable interrupt 1"],
               ["3", "VDDIO", "I/O supply"], ["4", "GND", "Ground"], ["5", "GND", "Ground"], ["6", "VDD", "Core supply"],
               ["7", "INT2", "Programmable interrupt 2"], ["8", "CS", "SPI chip select / I²C mode select"],
               ["9", "SCL/SPC", "Serial clock"], ["10", "SDA/SDI", "Serial data in / I²C data"]]

PARTS = {
 "AS-IMU6": dict(
  vendor="Aurora Sensing", doc="DS-AS-IMU6 Rev 1.4", name="AS-IMU6", code="AS-IMU6-I",
  subtitle="6-axis inertial measurement unit: 3-axis digital accelerometer and 3-axis digital gyroscope",
  features=[f"3-axis accelerometer, selectable full scale {FS_A} g", f"3-axis gyroscope, selectable full scale {FS_G} dps",
            "As low as 0.60 mA in combo normal mode", "SPI, I²C and MIPI I3C℠ serial interfaces",
            "6 KB smart FIFO with batching of sensor data and timestamps", "Embedded step counter and tilt detection",
            "LGA-14 package, 2.5 × 3.0 × 0.86 mm", "ECOPACK, RoHS compliant"],
  applications=["Industrial condition monitoring", "Robotics and motion tracking", "Wearables and hearables"],
  description=["The AS-IMU6 combines a 3-axis accelerometer and a 3-axis gyroscope in one package. Both sensors can be operated in high-performance, normal or low-power mode, selected independently.",
               "Output data rates from 12.5 Hz to 6400 Hz are available for both sensors. The device is available in a consumer and an industrial temperature grade (see Ordering information)."],
  tables=[("Electrical characteristics", [
      ["VDD supply voltage", "", "1.71", "1.8", "3.6", "V"], ["VDDIO I/O supply voltage", "", "1.62", "", "3.6", "V"],
      ["IDD, combo high-performance", "Accelerometer and gyroscope in high-performance mode", "", "1.15", "", "mA"],
      ["IDD, combo normal mode", "Accelerometer and gyroscope in normal mode", "", "0.60", "", "mA"],
      ["IDD, accelerometer only", "High-performance mode", "", "170", "", "µA"],
      ["Top, operating temperature", "", "−40", "", "+85", "°C <super>(3)</super>"]]),
    ("Accelerometer characteristics", [
      ["FS, measurement range", "", "", FS_A, "", "g"], ["Noise density", "High-performance mode", "", "80", "", "µg/√Hz"],
      ["Zero-g level offset", "", "", "±20", "", "mg"], ["ODR, output data rate", "", "1.6", "", "6400", "Hz"]]),
    ("Gyroscope characteristics", [
      ["FS, measurement range", "", "", FS_G, "", "dps"], ["Rate noise density", "High-performance mode", "", "0.0042", "", "°/s/√Hz"],
      ["Zero-rate level", "T = 25 °C", "", "±1", "", "dps"], ["Zero-rate level change vs. temperature", "", "", "±0.01", "", "dps/°C"],
      ["ODR, output data rate", "", "12.5", "", "6400", "Hz"]])],
  notes=["(1) Typical values are measured at 25 °C and VDD = 1.8 V unless otherwise noted.",
         "(2) Guaranteed by characterisation, not tested in production.",
         "(3) The extended operating range of −40 °C to +105 °C applies to the AS-IMU6-I ordering code only."],
  functional=["The FIFO can store up to 6 KB of sensor data. Accelerometer and gyroscope data can be batched at different rates, and a timestamp can be added to each data set.",
              "The device can be configured through SPI (modes 0 and 3), I²C fast-mode plus or MIPI I3C℠. The interface is selected automatically at start-up."],
  pins=common_pins + [["11-14", "NC", "Not connected"]],
  absmax=[["VDD", "Supply voltage", "−0.3 to 4.8", "V"], ["Vin", "Input voltage on any control pin", "−0.3 to VDDIO + 0.3", "V"],
          ["TSTG", "Storage temperature range", "−40 to +125", "°C"], ["ESD", "Electrostatic discharge protection (HBM)", "2", "kV"]],
  package=["LGA-14, 2.5 × 3.0 × 0.86 mm, 0.5 mm pitch. Soldering according to JEDEC J-STD-020."],
  ordering=[["AS-IMU6-C", "Consumer", "LGA-14", "Tape and reel"], ["AS-IMU6-I", "Industrial", "LGA-14", "Tape and reel"]]),
 "BRX-3": dict(
  vendor="Borealis Motion", doc="BRX-3-DS-02", name="BRX-3", code="BRX-3",
  subtitle="Low-power inertial measurement unit for battery-powered devices",
  features=[f"Accelerometer full scale {FS_A} g", f"Gyroscope full scale {FS_G} dps", "Low-noise accelerometer",
            "FIFO with watermark interrupt", "SPI and I²C interfaces", "LGA-16 package, 3.0 × 3.0 × 0.95 mm", "Shock resistant"],
  applications=["Asset trackers", "Drones and toys", "Handheld devices"],
  description=["The BRX-3 is a 6-axis IMU designed for low power consumption. The accelerometer and the gyroscope share a common FIFO and interrupt engine.",
               "The device operates from a single core supply and a separate I/O supply."],
  tables=[("Electrical characteristics", [
      ["VDD supply voltage", "", "2.4", "3.0", "3.6", "V"], ["VDDIO I/O supply voltage", "", "1.2", "1.8", "3.6", "V"],
      ["IDD, accelerometer and gyroscope", "Both sensors in performance mode", "", "925", "", "µA"],
      ["IDD, accelerometer low-power", "ODR 25 Hz", "", "180", "", "µA"], ["IDD, suspend", "", "", "3", "", "µA"],
      ["Operating temperature", "", "−40", "", "+85", "°C"]]),
    ("Accelerometer characteristics", [
      ["Range", "Selectable", "", FS_A, "", "g"], ["Zero-g offset", "", "", "±40", "", "mg"],
      ["Output data rate", "", "12.5", "", "1600", "Hz"]]),
    ("Gyroscope characteristics", [
      ["Range", "Selectable", "", FS_G, "", "dps"], ["Output noise density", "", "", "7", "", "mdps/√Hz"],
      ["Bias instability", "Allan deviation", "", "3", "", "°/h"], ["Zero-rate offset", "25 °C", "", "±3", "", "dps"],
      ["Output data rate", "", "25", "", "3200", "Hz"]])],
  notes=["(1) Typical values at 25 °C, VDD = 3.0 V, VDDIO = 1.8 V.", "(2) Values not tested in production."],
  functional=["The FIFO buffers accelerometer and gyroscope data. A watermark level can be programmed; when it is reached, an interrupt is generated on INT1 or INT2.",
              "The device can be read through SPI (4-wire or 3-wire) or I²C (up to 1 MHz)."],
  pins=common_pins + [["11-16", "NC", "Not connected"]],
  absmax=[["VDD", "Supply voltage", "−0.3 to 4.0", "V"], ["TSTG", "Storage temperature", "−50 to +150", "°C"],
          ["Shock", "Mechanical shock, 0.2 ms duration", "10,000", "g"], ["ESD", "HBM", "2", "kV"]],
  package=["LGA-16, 3.0 × 3.0 × 0.95 mm."],
  ordering=[["BRX-3", "Industrial (−40 to +85 °C)", "LGA-16", "Tape and reel"]]),
 "CVD-6X": dict(
  vendor="Corvid Dynamics", doc="CVD-6X Datasheet v2.1", name="CVD-6X", code="CVD-6X",
  subtitle="High-range 6-axis motion sensor",
  features=["Accelerometer full scale ±4, ±8, ±16, ±32 g", "Gyroscope full scale ±250, ±500, ±1000, ±2000, ±4000 dps",
            "Output data rate up to 8 kHz", "SPI, I²C and I3C interfaces", "2 KB FIFO", "Robust design: survives 20,000 g shock",
            "LGA-14, 2.5 × 3.0 × 0.76 mm"],
  applications=["Sports equipment", "Crash and impact detection", "Robotics"],
  description=["The CVD-6X is designed for applications with high accelerations and fast rotations. Both sensors support a low-noise mode and a low-power mode."],
  tables=[("Electrical characteristics", [
      ["VDD supply voltage", "", "1.71", "", "3.6", "V"], ["VDDIO supply voltage", "", "1.71", "", "3.6", "V"],
      ["Supply current, combined", "See note 2", "", "", "", ""],
      ["Supply current, accelerometer only", "Low-noise mode", "", "0.21", "", "mA"],
      ["Supply current, sleep", "", "", "6", "", "µA"]]),
    ("Accelerometer characteristics", [
      ["Full-scale range", "", "", "±4, ±8, ±16, ±32", "", "g"], ["Noise spectral density", "Low-noise mode", "", "0.075", "", "mg/√Hz"],
      ["Offset", "", "", "±25", "", "mg"], ["Output data rate", "", "", "", "8", "kHz"]]),
    ("Gyroscope characteristics", [
      ["Full-scale range", "", "", "±250, ±500, ±1000, ±2000, ±4000", "", "dps"], ["Noise spectral density", "Low-noise mode", "", "4", "", "mdps/√Hz"],
      ["Bias instability", "Allan variance, 25 °C", "", "0.001", "", "°/s"], ["Offset temperature coefficient", "", "", "±0.005", "", "dps/°C"],
      ["Output data rate", "", "", "", "8", "kHz"]])],
  notes=["(1) Typical values at 25 °C.",
         "(2) With accelerometer and gyroscope both in low-noise mode, the typical supply current is 0.9 mA."],
  functional=["The 2 KB FIFO can hold accelerometer, gyroscope and temperature data.",
              "Supported interfaces: SPI up to 24 MHz, I²C up to 1 MHz and I3C SDR up to 12.5 MHz."],
  pins=common_pins + [["11-14", "RES", "Reserved, connect to GND"]],
  absmax=[["VDD", "Supply voltage", "−0.3 to 4.0", "V"], ["TSTG", "Storage temperature", "−40 to +125", "°C"],
          ["A_shock", "Mechanical shock, 0.1 ms", "20,000", "g"], ["ESD", "HBM", "2", "kV"]],
  package=["LGA-14, 2.5 × 3.0 × 0.76 mm."],
  ordering=[["CVD-6X", "–", "LGA-14", "Tape and reel"]]),
 "DX-IMU20": dict(
  vendor="Draco Sensortech", doc="DX-IMU20 DS rev C", name="DX-IMU20", code="DX-IMU20",
  subtitle="Precision 6-axis IMU with low gyroscope bias instability",
  features=[f"Accelerometer {FS_A} g", f"Gyroscope {FS_G} dps", "Low gyroscope bias instability (note 4)",
            "SPI and I²C interfaces", "1 KB FIFO", "Package: 14-lead LGA"],
  applications=["Navigation and dead reckoning", "Platform stabilisation", "Industrial robots"],
  description=["The DX-IMU20 targets applications that need stable gyroscope performance over time. A factory calibration of offset and sensitivity is stored on chip."],
  tables=[("Electrical characteristics", [
      ["Supply voltage VDD", "", "1.62", "", "3.6", "V"],
      ["Supply current", "Accelerometer and gyroscope, high-performance mode", "", "1.4", "", "mA"],
      ["Supply current", "Accelerometer only, high-performance mode", "", "0.35", "", "mA"],
      ["Operating temperature", "", "−40", "", "+85", "°C"]]),
    ("Accelerometer characteristics", [
      ["Measurement range", "", "", FS_A, "", "g"], ["Noise density", "High-performance mode", "", "100", "", "µg/√Hz"],
      ["Output data rate", "", "1.5625", "", "6400", "Hz"]]),
    ("Gyroscope characteristics", [
      ["Measurement range", "", "", FS_G, "", "dps"], ["Noise density", "High-performance mode", "", "1.2 × 10<super>−4</super>", "", "rad/s/√Hz"],
      ["Zero-rate offset", "25 °C, after factory calibration", "", "±1", "", "dps"], ["Bias stability", "See note 4", "", "", "", ""],
      ["Output data rate", "", "1.5625", "", "6400", "Hz"]])],
  notes=["(1) Typical values at 25 °C, VDD = 1.8 V.", "(2) Not tested in production.", "(3) Measured with a 10 µF decoupling capacitor.",
         "(4) In-run bias instability (Allan deviation minimum) at 25 °C: 2.5 °/h typical."],
  functional=["The 1 KB FIFO stores accelerometer and gyroscope frames.", "Interfaces: SPI (up to 10 MHz) and I²C (up to 1 MHz)."],
  pins=common_pins + [["11-14", "NC", "Not connected"]],
  absmax=[["VDD", "Supply voltage", "−0.3 to 4.0", "V"], ["TSTG", "Storage temperature", "−40 to +125", "°C"], ["ESD", "HBM", "2", "kV"]],
  package=["14-lead LGA. Recommended land pattern and soldering profile are available on request."],
  ordering=[["DX-IMU20", "Industrial", "LGA-14", "Tape and reel"]]),
}

NS = "NOT STATED"
KEY = {
 "AS-IMU6":  {"f1":[1.71,3.6],"f2":1.15,"f3":[2,4,8,16],"f4":80,"f5":[125,250,500,1000,2000],"f6":4.2,"f7":NS,"f8":1,"f9":6400,
              "f10":[-40,105],"f11":["SPI","I2C","I3C"],"f12":[2.5,3.0,0.86],"f13":NS,"f14":6144,"f15":6400},
 "BRX-3":    {"f1":[2.4,3.6],"f2":0.925,"f3":[2,4,8,16],"f4":NS,"f5":[125,250,500,1000,2000],"f6":7,"f7":3,"f8":3,"f9":3200,
              "f10":[-40,85],"f11":["SPI","I2C"],"f12":[3.0,3.0,0.95],"f13":10000,"f14":NS,"f15":1600},
 "CVD-6X":   {"f1":[1.71,3.6],"f2":0.9,"f3":[4,8,16,32],"f4":75,"f5":[250,500,1000,2000,4000],"f6":4,"f7":3.6,"f8":NS,"f9":8000,
              "f10":NS,"f11":["SPI","I2C","I3C"],"f12":[2.5,3.0,0.76],"f13":20000,"f14":2048,"f15":8000},
 "DX-IMU20": {"f1":[1.62,3.6],"f2":1.4,"f3":[2,4,8,16],"f4":100,"f5":[125,250,500,1000,2000],"f6":6.875,"f7":2.5,"f8":1,"f9":6400,
              "f10":[-40,85],"f11":["SPI","I2C"],"f12":NS,"f13":NS,"f14":1024,"f15":6400},
}
TRAPS = {  # what makes each cell hard (for the analysis)
 "AS-IMU6": {"f2":"mode (front page shows normal-mode current)","f6":"unit (°/s → mdps)","f7":"missing (temperature drift given instead)",
             "f10":"footnote + ordering code","f13":"missing","f14":"KB → bytes"},
 "BRX-3": {"f1":"VDD vs VDDIO","f2":"unit (µA → mA)","f4":"missing ('low-noise' in features)","f14":"missing (FIFO mentioned without size)","f15":"accel vs gyro ODR"},
 "CVD-6X": {"f2":"footnote only","f4":"unit (mg → µg)","f7":"unit (°/s → °/h)","f8":"missing (temperature coefficient given instead)",
            "f9":"unit (kHz → Hz)","f10":"missing (storage temperature given instead)","f14":"KB → bytes","f15":"unit (kHz → Hz)"},
 "DX-IMU20": {"f6":"unit (rad/s → mdps)","f7":"footnote only","f12":"missing (only '14-lead LGA')","f13":"missing","f14":"KB → bytes"},
}
if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "datasheets"); os.makedirs(out, exist_ok=True)
    for k, part in PARTS.items():
        build(part, os.path.join(out, f"{k}.pdf"))
    json.dump({"key": KEY, "traps": TRAPS, "codes": {k: p["code"] for k, p in PARTS.items()}},
              open(os.path.join(os.path.dirname(__file__), "answer_key.json"), "w"), indent=1)
    print("ok")
