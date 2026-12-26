#!/bin/bash
echo "[*] جاري تثبيت متطلبات أداة MTK Studio Pro..."
sudo apt update && sudo apt install -y python3 python3-pip adb fastboot git
pip3 install pyserial pyusb --break-system-packages
sudo cp mtk-web.py /usr/local/bin/mtk-web
sudo chmod +x /usr/local/bin/mtk-web
echo "[✔] تم التثبيت بنجاح! لتشغيل الأداة اكتب في الطرفية: sudo mtk-web"
