#!/data/data/com.termux/files/usr/bin/bash
# ZipRex installer for Termux / Linux

echo "[*] Installing ZipRex dependencies..."
if command -v pkg >/dev/null 2>&1; then
	pkg update -y
	pkg install python git -y
fi

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

chmod +x ziprex.py
echo "[+] Done. Run with: python3 ziprex.py"
