import itertools
import string
from ..ui.colors import info

def digit_bruteforce(engine, length, resume_from=None):
	total = 10 ** length
	info(f"Brute-forcing {length}-digit numbers (000... to 999...) total {total:,}")
	def gen():
		for i in range(total):
			yield str(i).zfill(length)
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "digits", "length": length})

def letter_bruteforce(engine, length, case="both", resume_from=None):
	if case == "lower":
		charset = string.ascii_lowercase
	elif case == "upper":
		charset = string.ascii_uppercase
	else:
		charset = string.ascii_letters
	total = len(charset) ** length
	info(f"Letter brute-force length={length} charset={len(charset)} total={total:,}")
	def gen():
		for combo in itertools.product(charset, repeat=length):
			yield "".join(combo)
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "letters", "length": length, "case": case})

def letter_digit_combo(engine, style, length_letters, length_digits, resume_from=None):
	letters = string.ascii_lowercase
	digits = string.digits
	total = (len(letters) ** length_letters) * (10 ** length_digits)
	info(f"Letter+Digit combo style={style} L={length_letters} D={length_digits} total={total:,}")
	def gen():
		if style == "letter_digit":
			for lc in itertools.product(letters, repeat=length_letters):
				for dc in itertools.product(digits, repeat=length_digits):
					yield "".join(lc) + "".join(dc)
		elif style == "digit_letter":
			for dc in itertools.product(digits, repeat=length_digits):
				for lc in itertools.product(letters, repeat=length_letters):
					yield "".join(dc) + "".join(lc)
		elif style == "mixed":
			for lc in itertools.product(letters, repeat=length_letters):
				for dc in itertools.product(digits, repeat=length_digits):
					yield "".join(lc) + "".join(dc)
					yield "".join(dc) + "".join(lc)
	return engine.run_generator(gen(), total=total if style != "mixed" else total * 2,
								resume_from=resume_from,
								state_extra={"mode": "let_dig", "style": style,
											 "ll": length_letters, "ld": length_digits})
