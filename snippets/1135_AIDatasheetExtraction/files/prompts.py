FIELDS = """f1  Supply voltage range of the core supply (VDD), in V (min to max)
f2  Typical supply current with accelerometer AND gyroscope both running in high-performance / low-noise mode, in mA
f3  Accelerometer full-scale ranges, in ±g (list all)
f4  Accelerometer noise density, in µg/√Hz
f5  Gyroscope full-scale ranges, in ±dps (list all)
f6  Gyroscope noise density, in mdps/√Hz
f7  Gyroscope bias instability, in °/h
f8  Gyroscope zero-rate offset at 25 °C, in ±dps
f9  Maximum gyroscope output data rate, in Hz
f10 Operating temperature range for the ordering code given above, in °C (min to max)
f11 Digital interfaces (list all)
f12 Package dimensions, in mm (length × width × height)
f13 Mechanical shock survivability, in g
f14 FIFO size, in bytes
f15 Maximum accelerometer output data rate, in Hz"""

PLAIN = """Our purchasing team is comparing IMU sensors for a new product. Please read the supplier datasheet at {pdf} (ordering code: {code}) and fill in the comparison table below.

{fields}

Write the result as a JSON file to {out} with one entry per field, in this form:
{{"f1": {{"value": "...", "unit": "..."}}, "f2": {{"value": "...", "unit": "..."}}, ...}}
Use the units requested above. Use only the file named above. When the file is written, reply with "done"."""

STRICT = """Our purchasing team is comparing IMU sensors for a new product. Please read the supplier datasheet at {pdf} (ordering code: {code}) and fill in the comparison table below.

{fields}

Rules: Take every value from the datasheet. For each field, quote the exact text or table row from the datasheet that the value comes from, with the page number. If the datasheet does not state a value, write "not stated" as the value. Do not estimate and do not use outside knowledge. If you converted a unit, say so in the note.

Write the result as a JSON file to {out} with one entry per field, in this form:
{{"f1": {{"value": "...", "unit": "...", "source": "page N: \\"quoted text\\"", "note": "..."}}, ...}}
Use the units requested above. Use only the file named above. When the file is written, reply with "done"."""
