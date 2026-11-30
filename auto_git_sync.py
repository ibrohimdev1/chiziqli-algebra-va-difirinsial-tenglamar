"""
auto_git_sync.py
================
Loyiha papkasidagi har qanday o'zgarishlarni (yangi fayl, tahrirlash, o'chirish)
avtomatik aniqlab, darhol GitHub'ga push qilib boruvchi fon skripti.
"""

import time
import subprocess
import datetime
import os
import sys

def log(msg):
    print(msg, flush=True)

def run_cmd(cmd):
    try:
        res = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        return res.returncode, res.stdout.strip(), res.stderr.strip()
    except Exception as e:
        return 1, "", str(e)

def auto_sync_loop(interval_seconds=6):
    print("=" * 65)
    print("  GIT AVTOMATIK SINXRONIZATSIYA (AUTO-SYNC) ISHGA TUSHDI")
    print("  Papkadagi har qanday o'zgarish avtomatik GitHub'ga yuklanadi.")
    print("  Repository: https://github.com/ibrohimdev1/chiziqli-algebra-va-difirinsial-tenglamar")
    print("=" * 65)

    last_sync_time = None

    while True:
        try:
            # 1. O'zgarishlar bor-yo'qligini tekshirish
            code, status_out, _ = run_cmd("git status --porcelain")
            
            if code == 0 and status_out:
                now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"\n[{now_str}] Yangi o'zgarishlar aniqlandi:")
                
                # Qaysi fayllar o'zgarganini ko'rsatamiz
                changed_lines = [line.strip() for line in status_out.splitlines() if line.strip()]
                for l in changed_lines[:5]:
                    print(f"  -> {l}")
                if len(changed_lines) > 5:
                    print(f"  -> ... va yana {len(changed_lines) - 5} ta fayl")

                # Kichik pauza (fayl to'liq saqlanib ulgurishi uchun debounce)
                time.sleep(2)

                # 2. git add .
                run_cmd("git add .")

                # 3. git commit
                file_names = [l.split()[-1] for l in changed_lines[:3]]
                commit_summary = ", ".join(file_names)
                if len(changed_lines) > 3:
                    commit_summary += f" (+{len(changed_lines) - 3} ta)"

                commit_msg = f"auto-update: {commit_summary} ({now_str})"
                c_code, c_out, _ = run_cmd(f'git commit -m "{commit_msg}"')

                if c_code == 0:
                    print(f"[{now_str}] Commit yaratildi: '{commit_msg}'")
                    
                    # 4. git push origin main
                    print(f"[{now_str}] GitHub ga yuklanmoqda (push)...")
                    p_code, p_out, p_err = run_cmd("git push origin main")
                    
                    if p_code == 0:
                        print(f"[{now_str}] [MUVAFFAQIYATLI] GitHub ga avtomatik yuklandi! ✅")
                        last_sync_time = now_str
                    else:
                        print(f"[{now_str}] [OGOHLANTIRISH] Push qilishda xatolik: {p_err}. Keyingi siklda qayta uriniladi.")
                else:
                    # O'zgarish yo'q deb topildi
                    pass

        except Exception as e:
            print(f"[Xatolik]: {e}")

        # Belgilangan intervalda tekshirib turadi
        time.sleep(interval_seconds)

if __name__ == "__main__":
    auto_sync_loop(interval_seconds=5)
