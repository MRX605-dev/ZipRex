from ..ui.colors import info

def name_year_combo(engine, name, year_start, year_end, resume_from=None):
	candidates = []
	name_variants = [name, name.lower(), name.upper(), name.capitalize()]
	separators = ["", "_", "-", "@", ".", " "]
	for y in range(year_start, year_end + 1):
		for nv in name_variants:
			for sep in separators:
				candidates.append(f"{nv}{sep}{y}")
				candidates.append(f"{y}{sep}{nv}")
			candidates.append(f"{nv}{y}")
			candidates.append(f"{y}{nv}")
			for m in range(1, 13):
				for d in [1, 15]:
					dd = f"{d:02d}"
					mm = f"{m:02d}"
					candidates.append(f"{nv}{dd}{mm}{y}")
					candidates.append(f"{nv}{y}{mm}{dd}")
					candidates.append(f"{dd}{mm}{y}{nv}")
	candidates = list(dict.fromkeys(candidates))
	total = len(candidates)
	info(f"Name+Year candidates for '{name}': {total:,}")
	def gen():
		for c in candidates:
			yield c
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "name_year", "name": name,
											 "ys": year_start, "ye": year_end})
