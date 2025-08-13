from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
from io import BytesIO
from fpdf import FPDF

app = FastAPI(title="TileIntel API")

# Simple calc util (replace with your real logic)
def calc_materials(area_m2: float, tile_mm: float, substrate: str, ufh: bool,
                   adhesive: str, grout: str):
    # Example placeholder logic (you likely have better formulas)
    primer_l = round(area_m2 * 0.038, 2)
    levelling_kg = round(max(0, (tile_mm - 6) * 1.15), 2)  # demo logic
    adhesive_kg = round(area_m2 * 2.0, 1)
    grout_kg = round(area_m2 * 0.15, 1)
    return {
        "primer_l": primer_l,
        "levelling_kg": levelling_kg,
        "adhesive_kg": adhesive_kg,
        "grout_kg": grout_kg
    }

def make_pdf(job: dict, calcs: dict) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "TileIntel — Method & Materials", ln=True)
    pdf.set_font("Arial", size=12)
    for k, v in job.items():
        pdf.multi_cell(0, 8, f"{k}: {v if v is not None else ''}")
    pdf.ln(4)
    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 8, "Calculated Materials", ln=True)
    pdf.set_font("Arial", size=12)
    for k, v in calcs.items():
        pdf.cell(0, 8, f"{k}: {v}", ln=True)

    buf = BytesIO()
    pdf.output(buf)
    buf.seek(0)
    return buf.read()

@app.post("/quote")
async def quote(
    project: str = Form(...),
    room_area_m2: float = Form(...),
    tile_thickness_mm: float = Form(...),
    substrate: str = Form(...),
    ufh: bool = Form(False),
    adhesive: str = Form(...),
    grout: str = Form(...),
    notes: str = Form(""),
    plan: UploadFile | None = File(None)
):
    job = {
        "Project": project,
        "Area (m2)": room_area_m2,
        "Tile thickness (mm)": tile_thickness_mm,
        "Substrate": substrate,
        "UFH": "Yes" if ufh else "No",
        "Adhesive": adhesive,
        "Grout": grout,
        "Notes": notes
    }
    calcs = calc_materials(room_area_m2, tile_thickness_mm, substrate, ufh, adhesive, grout)
    pdf_bytes = make_pdf(job, calcs)

    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="tileintel-quote.pdf"'}
    )

@app.get("/health")
def health():
    return JSONResponse({"ok": True})
