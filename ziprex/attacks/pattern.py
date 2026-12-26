import itertools
import string
from ..ui.colors import info

def pattern_attack(engine, pattern, resume_from=None):
	info(f"Pattern attack: {pattern}")
	parts = []
	i = 0
	while i < len(pattern):
		c = pattern[i]
		if c == "?":
			if i + 1 < len(pattern):
				t = pattern[i+1]
				if t == "d":
					parts.append(string.digits)
					i += 2
					continue
				elif t == "l":
					parts.append(string.ascii_lowercase)
					i += 2
					continue
				elif t == "u":
					parts.append(string.ascii_uppercase)
					i += 2
					continue
				elif t == "a":
					parts.append(string.ascii_letters)
					i += 2
					continue
				elif t == "s":
					parts.append(string.punctuation)
					i += 2
					continue
			parts.append(string.ascii_letters + string.digits)
			i += 1
		else:
			parts.append([c])
			i += 1
	total = 1
	for p in parts:
		total *= len(p)
	info(f"Total pattern candidates: {total:,}")
	def gen():
		for combo in itertools.product(*parts):
			yield "".join(combo)
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "pattern", "pattern": pattern})
