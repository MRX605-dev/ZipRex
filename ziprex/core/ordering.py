import random

def _mix(x, r, seed):
	v = (x * 2654435761 + r * 2246822519 + seed * 3266489917) & 0xFFFFFFFF
	v ^= v >> 15
	v = (v * 2246822519) & 0xFFFFFFFF
	v ^= v >> 13
	v = (v * 3266489917) & 0xFFFFFFFF
	v ^= v >> 16
	return v

def _feistel_permute(n, seed, rounds=4):
	if n <= 0:
		return
	bits = max(2, (n - 1).bit_length())
	if bits % 2 == 1:
		bits += 1
	half = bits // 2
	mask = (1 << half) - 1

	def feistel(x):
		l = (x >> half) & mask
		r = x & mask
		for rnd in range(rounds):
			l, r = r, l ^ (_mix(r, rnd, seed) & mask)
		return (l << half) | r

	x = 0
	ceiling = 1 << bits
	seen = 0
	while seen < n and x < ceiling:
		y = feistel(x)
		x += 1
		if y < n:
			yield y
			seen += 1

def order_indices(total, order="random", seed=None):
	if total <= 0:
		return
	order = (order or "random").lower()
	if order in ("asc", "ascending", "up"):
		for i in range(total):
			yield i
	elif order in ("desc", "descending", "down"):
		for i in range(total - 1, -1, -1):
			yield i
	elif order in ("middle", "center", "middle_out", "center_out"):
		mid = total // 2
		yield mid
		d = 1
		while mid - d >= 0 or mid + d < total:
			if mid - d >= 0:
				yield mid - d
			if mid + d < total:
				yield mid + d
			d += 1
	else:
		seed = seed if seed is not None else random.randint(1, 1 << 30)
		yield from _feistel_permute(total, seed)
