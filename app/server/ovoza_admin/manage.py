"""Ovoza boshqaruv buyruqlari:  python -m ovoza_admin.manage <buyruq>
  add-admin <email>                 — administrator qoʻshish / parolini almashtirish
  totp-reset <email>                — administratorning TOTP 2FA sini oʻchirish (autentifikator yoʻqolganda)
  backup-mail                       — shifrlangan zaxira (ovoza.db + grant_ec.pem) ni OVOZA_SUPERADMIN emailiga yuborish
                                      (kalit: OVOZA_BACKUP_KEY; SMTP: OVOZA_SMTP_*)
  backup-restore <fayl> [parol]     — shifrlangan zaxirani OVOZA_DATA ga tiklash (parol berilmasa OVOZA_BACKUP_KEY)
Bosh administrator: texnopharm@gmail.com (OVOZA_SUPERADMIN)."""
import getpass, os, sys, time
from .app import db, hash_pw, init_db, audit


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    init_db()
    if cmd == "add-admin" and len(sys.argv) >= 3:
        u = sys.argv[2].strip().lower(); pw = getpass.getpass("Parol (kamida 12 belgi): ")
        if len(pw) < 12 or pw != getpass.getpass("Takrorlang: "):
            print("Parol qisqa yoki mos emas"); sys.exit(1)
        with db() as c:
            r = c.execute("SELECT 1 FROM admins WHERE user=?", (u,)).fetchone()
            if r:
                c.execute("UPDATE admins SET pw=? WHERE user=?", (hash_pw(pw), u))
            else:
                c.execute("INSERT INTO admins(user,pw,created) VALUES(?,?,?)", (u, hash_pw(pw), int(time.time())))
        audit("cli", f"administrator {u} saqlandi"); print("Saqlandi:", u)
    elif cmd == "totp-reset" and len(sys.argv) >= 3:
        u = sys.argv[2].strip().lower()
        with db() as c:
            c.execute("UPDATE admins SET totp=NULL, totp_on=0, backup=NULL, totp_last=0 WHERE lower(user)=?", (u,))
        audit("cli", f"TOTP oʻchirildi {u}"); print("TOTP oʻchirildi:", u)
    elif cmd == "backup-mail":
        from .security import backup_mail
        r = backup_mail(); print("Yuborildi:", r)
    elif cmd == "backup-restore" and len(sys.argv) >= 3:
        from .security import backup_restore
        pw = sys.argv[3] if len(sys.argv) > 3 else os.environ.get("OVOZA_BACKUP_KEY") or getpass.getpass("Zaxira paroli: ")
        done = backup_restore(sys.argv[2], pw); print("Tiklandi:", ", ".join(done) or "hech narsa")
        print("Xizmatni qayta ishga tushiring: systemctl restart ovoza")
    else:
        print(__doc__); sys.exit(1)


if __name__ == "__main__":
    main()
