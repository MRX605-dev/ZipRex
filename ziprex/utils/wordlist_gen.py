from ..ui.colors import success

def generate_wordlist_from_hints(hints, output_path="generated_wordlist.txt"):
	words = set()
	for h in hints:
		h = h.strip()
		if not h:
			continue
		words.add(h)
		words.add(h.lower())
		words.add(h.upper())
		words.add(h.capitalize())
		words.add(h[::-1])
		for y in range(1990, 2031):
			words.add(f"{h}{y}")
			words.add(f"{y}{h}")
			words.add(f"{h}_{y}")
			words.add(f"{h}@{y}")
		for n in range(0, 100):
			words.add(f"{h}{n}")
			words.add(f"{h}{n:02d}")
	words = sorted(words)
	with open(output_path, "w", encoding="utf-8") as f:
		for w in words:
			f.write(w + "\n")
	success(f"Generated {len(words)} passwords -> {output_path}")
	return output_path
