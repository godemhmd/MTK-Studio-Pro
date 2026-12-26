#!/usr/bin/env python3
import http.server, socketserver, subprocess, urllib.parse, os, webbrowser, threading, time, glob, serial, usb.core, usb.util

PORT = 8899
MTK_DIR = "/home/ali/mtkclient"
BACKUP_DIR = "/home/ali/Desktop/MTK_Backups"
os.makedirs(BACKUP_DIR, exist_ok=True)
current_proc = None

HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="UTF-8"><title>MTK Studio Pro v2.0</title>
<style>
  body { font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; padding: 20px; margin: 0; }
  .box { max-width: 1120px; margin: auto; }
  h1 { color: #38bdf8; text-align: center; background: #1e293b; padding: 15px; border-radius: 10px; margin-bottom: 15px; border-bottom: 3px solid #38bdf8; }
  .sec { font-weight: bold; color: #cbd5e1; margin: 16px 0 8px; border-right: 4px solid #38bdf8; padding-right: 10px; font-size: 1.05rem; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 10px; }
  a.btn, button { display: block; text-align: center; text-decoration: none; padding: 12px; border-radius: 8px; font-weight: bold; color: white; border: none; cursor: pointer; font-size: 0.92rem; transition: 0.2s; }
  a.btn:hover, button:hover { filter: brightness(1.1); transform: translateY(-1px); }
  .b-info { background: #0284c7; } .b-ok { background: #22c55e; } .b-mod { background: #a855f7; }
  .b-warn { background: #f59e0b; color: #000; } .b-err { background: #ef4444; } .b-dark { background: #475569; } .b-fb { background: #0d9488; }
  .row { display: flex; gap: 10px; background: #1e293b; padding: 12px; border-radius: 8px; margin-top: 8px; flex-wrap: wrap; align-items: center; }
  input, select { padding: 10px; border-radius: 6px; border: 1px solid #475569; background: #0f172a; color: white; font-size: 0.95rem; }
  input { flex: 1; min-width: 160px; direction: ltr; }
  iframe { width: 100%; height: 350px; background: #020617; border: 2px solid #38bdf8; border-radius: 10px; margin-top: 15px; }
</style></head><body><div class="box">
  <h1>🛠️ استوديو الصيانة والتحكم الشامل (MTK Studio Pro v2.0)</h1>

  <div class="sec">1. أوضاع الاتصال والتشخيص وحفظ التقارير</div>
  <div class="grid">
    <a class="btn b-ok" target="term" href="/run?a=adb_restart">🔄 تنشيط وفحص ADB</a>
    <a class="btn b-fb" target="term" href="/run?a=adb_diag">📡 تفعيل Diag Mode</a>
    <a class="btn b-fb" target="term" href="/run?a=adb_eng">⚙️ فتح Engineer Mode</a>
    <a class="btn b-warn" target="term" href="/meta_boot">⚡ إدخال META Mode (مطفأ)</a>
    <a class="btn b-info" target="term" href="/run?a=save_report">📄 حفظ تقرير حالة الجهاز</a>
    <a class="btn b-err" target="term" href="/stop">🛑 إيقاف العملية</a>
  </div>

  <div class="sec">2. كاشف نقاط التلامس السريع (Test Point Finder)</div>
  <div class="row">
    <input id="tpModel" placeholder="اكتب اسم الهاتف (مثال: Redmi Note 8 2021 biloba)">
    <button class="b-warn" onclick="window.open('https://google.com' + encodeURIComponent(document.getElementById('tpModel').value + ' test point brom'), '_blank')">🔍 بحث عن صورة Test Point</button>
  </div>

  <div class="sec">3. إصلاح واسترجاع أرقام IMEI1 و IMEI2 الأصلية</div>
  <form class="row" target="term" action="/imei" method="get" onsubmit="return confirm('متابعة إرسال الأرقام للمودم؟')">
    <input name="imei1" maxlength="15" pattern="[0-9]{15}" placeholder="IMEI 1 (15 رقم)">
    <input name="imei2" maxlength="15" pattern="[0-9]{15}" placeholder="IMEI 2 (15 رقم - الأهم للشبكة)">
    <button class="b-mod" type="submit">📡 كتابة وإصلاح IMEI</button>
  </form>

  <div class="sec">4. أدوات BROM والنسخ الاحتياطي و Fastboot</div>
  <div class="grid">
    <a class="btn b-info" target="term" href="/run?a=printgpt">📋 فحص البارتشنات (MTK)</a>
    <a class="btn b-ok" target="term" href="/run?a=backup_nv">💾 سحب الشبكة و Boot</a>
    <a class="btn b-mod" target="term" href="/run?a=disable_verity">🛡️ تعطيل vbmeta</a>
    <a class="btn b-warn" target="term" href="/run?a=unlock" onclick="return confirm('متأكد؟')">🔓 فك البوتلودر</a>
    <a class="btn b-fb" target="term" href="/run?a=fb_info">📱 فحص Fastboot</a>
    <a class="btn b-dark" target="term" href="/run?a=reset">🔄 إعادة تشغيل</a>
  </div>

  <div class="sec">5. سحب أو تفليش بارتشن سريع (قائمة جاهزة)</div>
  <form class="row" target="term" action="/run" method="get">
    <input type="hidden" name="a" value="custom">
    <select name="op">
      <option value="mtk_r">MTK: سحب بارتشن</option>
      <option value="mtk_w">MTK: تفليش بارتشن</option>
      <option value="fb_w">Fastboot: تفليش ملف</option>
    </select>
    <input name="p" list="partsList" placeholder="اختر أو اكتب البارتشن (boot...)" required>
    <datalist id="partsList">
      <option value="boot"><option value="vbmeta"><option value="recovery">
      <option value="nvram"><option value="nvdata"><option value="lk"><option value="preloader">
    </datalist>
    <input name="f" placeholder="مسار الملف للتفليش فقط">
    <button class="b-info" type="submit">تنفيذ</button>
  </form>

  <iframe name="term" src="/welcome"></iframe>
</div></body></html>"""
class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True

def trigger_meta_mode():
    logs = ["[*] بانتظار توصيل الهاتف وهو مطفأ بكابل Type-C (25 ثانية)..."]
    start = time.time()
    dev = None
    while time.time() - start < 25:
        dev = usb.core.find(idVendor=0x0e8d)
        if dev is not None: break
        time.sleep(0.1)
    if dev is None:
        return "\n".join(logs + ["[!] لم يتم اكتشاف جهاز MediaTek."])
    logs.append(f"[+] تم التقاط المعالج (PID: 0x{dev.idProduct:04x})")
    try:
        if dev.is_kernel_driver_active(1): dev.detach_kernel_driver(1)
        dev.set_configuration()
        intf = dev.get_active_configuration()[(1, 0)]
        ep_out = usb.util.find_descriptor(intf, custom_match=lambda e: usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_OUT)
        if ep_out:
            ep_out.write(b"METAMETA")
            subprocess.run(["sudo", "modprobe", "cdc_acm"], check=False)
            logs.append("[✔] تم إرسال أمر META Mode وتفعيل منفذ المودم.")
    except Exception as e:
        logs.append(f"[!] خطأ: {e}")
    return "\n".join(logs)

def write_imei_serial(imei1, imei2):
    subprocess.run(["sudo", "modprobe", "cdc_acm"], check=False)
    time.sleep(0.5)
    logs = ["[*] جاري فحص منافذ المودم التسلسلية (/dev/ttyACM* /dev/ttyUSB*)..."]
    ports = sorted(glob.glob("/dev/ttyACM*") + glob.glob("/dev/ttyUSB*"))
    if not ports:
        return "\n".join(logs + ["[!] لا يوجد منفذ مودم مفتوح!"])
    for port in ports:
        logs.append(f"[*] الاتصال بالمنفذ: {port} ...")
        try:
            ser = serial.Serial(port, baudrate=115200, timeout=2)
            ser.write(b"AT\r\n"); time.sleep(0.3)
            logs.append(f"    رد المودم: {ser.read_all().decode(errors='ignore').strip() or 'لا يوجد رد'}")
            if imei1 and len(imei1) == 15:
                ser.write(f'AT+EGMR=1,7,"{imei1}"\r\n'.encode()); time.sleep(0.5)
                logs.append(f"[>] IMEI 1 ({imei1}): {ser.read_all().decode(errors='ignore').strip()}")
            if imei2 and len(imei2) == 15:
                ser.write(f'AT+EGMR=1,10,"{imei2}"\r\n'.encode()); time.sleep(0.5)
                logs.append(f"[>] IMEI 2 ({imei2}): {ser.read_all().decode(errors='ignore').strip()}")
            ser.close()
        except Exception as e:
            logs.append(f"    [!] خطأ: {e}")
    return "\n".join(logs)

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        global current_proc
        u = urllib.parse.urlparse(self.path)
        if u.path == "/":
            self.send_response(200); self.send_header("Content-type", "text/html; charset=UTF-8"); self.end_headers()
            self.wfile.write(HTML.encode("utf-8"))
        elif u.path == "/welcome":
            self.send_response(200); self.send_header("Content-type", "text/html; charset=UTF-8"); self.end_headers()
            self.wfile.write("<meta charset='UTF-8'><body dir='rtl' style='color:#94a3b8;font-family:sans-serif;padding:20px;'>⚪ الإصدار 2.0 جاهز — تم دمج كاشف Test Point، تقارير الصيانة، وقائمة البارتشنات...</body>".encode("utf-8"))
        elif u.path == "/stop":
            if current_proc: current_proc.terminate()
            self.send_response(200); self.send_header("Content-type", "text/html; charset=UTF-8"); self.end_headers()
            self.wfile.write("<meta charset='UTF-8'><body dir='rtl' style='color:#ef4444;font-family:sans-serif;padding:20px;'>🛑 تم إيقاف العملية.</body>".encode("utf-8"))
        elif u.path == "/meta_boot":
            self.send_response(200); self.send_header("Content-type", "text/html; charset=UTF-8"); self.end_headers()
            self.wfile.write(f"<meta charset='UTF-8'><body style='background:#020617;color:#f59e0b;font-family:monospace;padding:15px;'><pre style='white-space:pre-wrap;'>{trigger_meta_mode()}</pre></body>".encode("utf-8"))
        elif u.path == "/imei":
            q = urllib.parse.parse_qs(u.query)
            self.send_response(200); self.send_header("Content-type", "text/html; charset=UTF-8"); self.end_headers()
            out = write_imei_serial(q.get("imei1", [""])[0].strip(), q.get("imei2", [""])[0].strip())
            self.wfile.write(f"<meta charset='UTF-8'><body style='background:#020617;color:#10b981;font-family:monospace;padding:15px;'><pre style='white-space:pre-wrap;'>{out}</pre></body>".encode("utf-8"))
        elif u.path == "/run":
            q = urllib.parse.parse_qs(u.query)
            a = q.get("a", [""])[0]
            rep_file = f"{BACKUP_DIR}/Device_Report_{int(time.time())}.txt"
            cmds = {
                "adb_restart": ["bash", "-c", "adb kill-server && adb start-server && adb devices"],
                "adb_diag": ["bash", "-c", "adb devices && adb shell am broadcast -a android.provider.Telephony.SECRET_CODE -d android_secret_code://717717 && sudo modprobe cdc_acm && echo '[✔] تم إرسال كود Diag Mode!'"],
                "adb_eng": ["bash", "-c", "adb devices && (adb shell am start -n com.mediatek.engineermode/.EngineerMode || adb shell am broadcast -a android.provider.Telephony.SECRET_CODE -d android_secret_code://3646633) && echo '[✔] تم إرسال أمر EngineerMode!'"],
                "save_report": ["bash", "-c", f"(echo '=== تقرير حالة الجهاز ==='; date; echo '--- USB ---'; lsusb | grep -iE 'MediaTek|Android|Xiaomi|0e8d|18d1'; echo '--- ADB ---'; adb devices -l; adb shell getprop ro.product.model; adb shell getprop ro.board.platform; echo '--- Fastboot ---'; fastboot devices; fastboot getvar product 2>&1; fastboot getvar unlocked 2>&1) | tee {rep_file} && echo '[✔] تم حفظ التقرير في: {rep_file}'"],
                "printgpt": ["python3", "-u", "mtk.py", "printgpt"],
                "backup_nv": ["python3", "-u", "mtk.py", "r", "boot,vbmeta,nvram,nvdata", f"{BACKUP_DIR}/boot.img,{BACKUP_DIR}/vbmeta.img,{BACKUP_DIR}/nvram.bin,{BACKUP_DIR}/nvdata.bin"],
                "disable_verity": ["python3", "-u", "mtk.py", "da", "vbmeta", "3"],
                "unlock": ["python3", "-u", "mtk.py", "da", "seccfg", "unlock"],
                "reset": ["python3", "-u", "mtk.py", "reset"],
                "fb_info": ["bash", "-c", "fastboot devices && fastboot getvar product 2>&1 && fastboot getvar unlocked 2>&1"]
            }
            if a == "custom":
                op, p, f = q.get("op", ["mtk_r"])[0], q.get("p", [""])[0], q.get("f", [""])[0]
                cmd = ["python3", "-u", "mtk.py", "r", p, f"{BACKUP_DIR}/{p}.img"] if op == "mtk_r" else (["python3", "-u", "mtk.py", "w", p, f] if op == "mtk_w" else ["fastboot", "flash", p, f])
            else:
                cmd = cmds.get(a)
            if not cmd: return
            self.send_response(200); self.send_header("Content-type", "text/html; charset=UTF-8"); self.end_headers()
            self.wfile.write("<meta charset='UTF-8'><body style='background:#020617;color:#10b981;font-family:monospace;padding:15px;'><pre style='white-space:pre-wrap;'>".encode("utf-8"))
            if current_proc: current_proc.terminate()
            env = os.environ.copy(); env["PYTHONUNBUFFERED"] = "1"
            current_proc = subprocess.Popen(cmd, cwd=MTK_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, bufsize=0)
            while True:
                chunk = current_proc.stdout.read(32)
                if not chunk: break
                try: self.wfile.write(chunk.decode("utf-8", errors="ignore").replace("<", "&lt;").encode("utf-8")); self.wfile.flush()
                except: current_proc.terminate(); break
            current_proc.wait()
            self.wfile.write("</pre></body></html>".encode("utf-8"))

if __name__ == "__main__":
    threading.Thread(target=lambda: (time.sleep(1), webbrowser.open(f"http://127.0.0.1:{PORT}")), daemon=True).start()
    print(f"[*] يعمل الآن: http://127.0.0.1:{PORT}")
    ReusableTCPServer(("127.0.0.1", PORT), Handler).serve_forever()
