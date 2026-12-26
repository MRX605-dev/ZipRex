from datetime import datetime
from ..ui.colors import info

def date_attack(engine, year_start, year_end, resume_from=None):
	formats = []
	info(f"Generating dates from {year_start} to {year_end}...")
	for y in range(year_start, year_end + 1):
		formats.append(str(y))
		formats.append(f"{y}0101")
		formats.append(f"0101{y}")
		for m in range(1, 13):
			for d in range(1, 32):
				try:
					datetime(y, m, d)
				except ValueError:
					continue
				dd = f"{d:02d}"
				mm = f"{m:02d}"
				formats.append(f"{dd}{mm}{y}")
				formats.append(f"{mm}{dd}{y}")
				formats.append(f"{y}{mm}{dd}")
				formats.append(f"{dd}-{mm}-{y}")
				formats.append(f"{y}-{mm}-{dd}")
				formats.append(f"{dd}/{mm}/{y}")
				formats.append(f"{mm}/{dd}/{y}")
	total = len(formats)
	info(f"Total date candidates: {total:,}")
	def gen():
		for f in formats:
			yield f
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "dates", "ys": year_start, "ye": year_end})
