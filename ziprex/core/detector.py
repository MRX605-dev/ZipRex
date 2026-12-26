import sys

try:
	import pyzipper
except ImportError:
	print("\033[91m[!] pyzipper not found. Install with: pip install pyzipper\033[0m")
	sys.exit(1)

def detect_encryption(zip_path):
	try:
		with pyzipper.AESZipFile(zip_path, "r") as zf:
			info_list = zf.infolist()
			if not info_list:
				return "empty", None
			encrypted = False
			aes = False
			for info in info_list:
				if info.flag_bits & 0x1:
					encrypted = True
				if info.flag_bits & 0x40 or getattr(info, "compress_type", 0) == 99:
					aes = True
			if not encrypted:
				return "none", None
			if aes:
				return "AES", info_list
			return "ZipCrypto", info_list
	except Exception as e:
		try:
			import zipfile
			with zipfile.ZipFile(zip_path, "r") as zf:
				info_list = zf.infolist()
				encrypted = any(i.flag_bits & 0x1 for i in info_list)
				if not encrypted:
					return "none", None
				return "ZipCrypto", info_list
		except Exception as e2:
			return "error", str(e2)

def test_password(zip_path, password, enc_type="AES"):
	pwd = password.encode("utf-8", errors="ignore") if isinstance(password, str) else password
	try:
		with pyzipper.AESZipFile(zip_path, "r") as zf:
			zf.setpassword(pwd)
			for info in zf.infolist():
				if info.flag_bits & 0x1:
					zf.read(info.filename)
					return True
			return True
	except Exception:
		return False
