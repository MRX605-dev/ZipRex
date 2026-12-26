import string
from ..ui.colors import info
from ..core.ordering import order_indices

ORDER_CHOICES = ("random", "asc", "desc", "middle")

def _digit_at(i, length):
	return str(i).zfill(length)

def _letters_at(i, charset, length):
	base = len(charset)
	chars = []
	for _ in range(length):
		chars.append(charset[i % base])
		i //= base
	return "".join(reversed(chars))

def digit_bruteforce(engine, length, order="random", resume_from=None, seed=None):
	total = 10 ** length
	info(f"Brute-forcing {length}-digit numbers, order={order}, total {total:,}")
	def gen():
		for i in order_indices(total, order, seed):
			yield _digit_at(i, length)
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "digits", "length": length, "order": order})

def letter_bruteforce(engine, length, case="both", order="random", resume_from=None, seed=None):
	if case == "lower":
		charset = string.ascii_lowercase
	elif case == "upper":
		charset = string.ascii_uppercase
	else:
		charset = string.ascii_letters
	total = len(charset) ** length
	info(f"Letter brute-force length={length} charset={len(charset)} order={order} total={total:,}")
	def gen():
		for i in order_indices(total, order, seed):
			yield _letters_at(i, charset, length)
	return engine.run_generator(gen(), total=total, resume_from=resume_from,
								state_extra={"mode": "letters", "length": length, "case": case, "order": order})

def letter_digit_combo(engine, style, length_letters, length_digits, order="random", resume_from=None, seed=None):
	letters = string.ascii_lowercase
	digits = string.digits
	total_letters = len(letters) ** length_letters
	total_digits = 10 ** length_digits
	total = total_letters * total_digits
	info(f"Letter+Digit combo style={style} L={length_letters} D={length_digits} order={order} total={total:,}")
	def _combo_at(i):
		li = i // total_digits
		di = i % total_digits
		lc = _letters_at(li, letters, length_letters)
		dc = _digit_at(di, length_digits)
		if style == "digit_letter":
			return dc + lc
		return lc + dc
	def gen():
		if style == "mixed":
			for i in order_indices(total, order, seed):
				li = i // total_digits
				di = i % total_digits
				lc = _letters_at(li, letters, length_letters)
				dc = _digit_at(di, length_digits)
				yield lc + dc
				yield dc + lc
		else:
			for i in order_indices(total, order, seed):
				yield _combo_at(i)
	return engine.run_generator(gen(), total=total if style != "mixed" else total * 2,
								resume_from=resume_from,
								state_extra={"mode": "let_dig", "style": style,
											 "ll": length_letters, "ld": length_digits, "order": order})
