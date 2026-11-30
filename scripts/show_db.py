"""Xem nhanh dữ liệu của cả 5 CSDL để trình bày (CHỈ ĐỌC, không sửa gì):

    python -X utf8 scripts/show_db.py [restaurant|auth|review|notification|order|all]

- CSDL lưu sẵn giờ Việt Nam (2026-11-30T16:21:45+07:00) nên in nguyên giá trị; dữ liệu cũ dạng UTC (...Z) nếu còn
  thì được đổi sang giờ Việt Nam khi in.
- Dòng mới nhất lên đầu (sắp theo created_at giảm dần).
- Không in cột nhạy cảm: mật khẩu băm, mã OTP băm, token, email người nhận.
- Notification (PostgreSQL) đọc qua `docker exec` vào container notification-postgres-1.
- Order (H2) bị Windows khóa cả tệp khi đang chạy, nên script xin Order một bản sao nhất quán qua GET /internal/backup
  (lệnh BACKUP TO, cùng cơ chế với `python manage.py backup`), rồi đọc bản sao đó. Order đang tắt thì đọc thẳng tệp."""
import glob
import io
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from common import config  # noqa: E402  (đọc DATA_DIR, ORDER_URL, INTERNAL_KEY từ .env như các script khác)

DATA = config.data_dir()
VN = timezone(timedelta(hours=7))
HIDE = ("password", "hash", "token", "secret", "code", "salt", "email_to", "to_email")
TIME_PREF = ("created_at", "used_at", "expires_at", "updated_at", "read_at", "sent_at", "paid_at", "deleted_at")
LIMIT = 5
PG_CONTAINER = "notification-postgres-1"
ISO_UTC = re.compile(r"\b(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d:\d\d)(?:\.\d+)?Z\b")


def vn(value):
    """'2026-11-30T08:55:34Z' -> '2026-11-30 15:55:34 (VN)'. Giá trị không phải giờ UTC thì giữ nguyên."""
    if not isinstance(value, str):
        return value
    m = ISO_UTC.fullmatch(value.strip())
    if not m:
        return value
    t = datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}+00:00").astimezone(VN)
    return t.strftime("%Y-%m-%d %H:%M:%S") + " (VN)"


def vn_text(text: str) -> str:
    """Đổi mọi giờ UTC dạng ISO trong một đoạn văn bản sang giờ Việt Nam."""
    return ISO_UTC.sub(lambda m: vn(m.group(0)), text)


def header(title: str) -> None:
    print("\n" + "=" * 100 + f"\n{title}\n" + "=" * 100)


# ---------------------------------------------------------------- SQLite: Restaurant, Auth, Review
def show_sqlite(name: str) -> None:
    path = DATA / f"{name}.db"
    header(f"{name.upper()}  ·  SQLite  ·  {path}")
    if not path.is_file():
        print("  (chưa có tệp, hãy chạy: python manage.py start)")
        return
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    tables = [r[0] for r in con.execute(
        "select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name")]
    for t in tables:
        total = con.execute(f'select count(*) from "{t}"').fetchone()[0]
        cols = [r[1] for r in con.execute(f'pragma table_info("{t}")')]
        safe = [c for c in cols if not any(h in c.lower() for h in HIDE)]
        readable = [c for c in safe if c != "id" and not c.endswith(("_id", "_at", "_url"))
                    and c not in ("description", "status_reason", "hidden_reason")][:5]
        times = [c for c in TIME_PREF if c in safe][:3]
        shown = (readable + times) or cols[:6]
        order = ' order by "created_at" desc' if "created_at" in cols else ""
        print(f"\n-- bảng {t}: {total} dòng")
        print(f"   cột: {', '.join(cols)}")
        if not total:
            continue
        print("   hiển thị: " + " | ".join(c + (" (giờ VN)" if c in times else "") for c in shown))
        sql = f'select {", ".join(chr(34) + c + chr(34) for c in shown)} from "{t}"{order} limit {LIMIT}'
        for row in con.execute(sql):
            print("   ", tuple(vn(v) for v in row))
    con.close()


# ---------------------------------------------------------------- PostgreSQL: Notification
PG_SQL = """
SELECT 'notifications' AS bang, count(*) AS so_dong FROM notifications
UNION ALL SELECT 'email_logs', count(*) FROM email_logs;
SELECT type, status, left(message, 60) AS message,
       to_char(created_at AT TIME ZONE 'Asia/Ho_Chi_Minh', 'YYYY-MM-DD HH24:MI:SS') AS tao_luc_vn,
       to_char(read_at    AT TIME ZONE 'Asia/Ho_Chi_Minh', 'YYYY-MM-DD HH24:MI:SS') AS doc_luc_vn
FROM notifications ORDER BY created_at DESC LIMIT 5;
SELECT template, status, last_error,
       to_char(created_at AT TIME ZONE 'Asia/Ho_Chi_Minh', 'YYYY-MM-DD HH24:MI:SS') AS tao_luc_vn,
       to_char(updated_at AT TIME ZONE 'Asia/Ho_Chi_Minh', 'YYYY-MM-DD HH24:MI:SS') AS cap_nhat_vn
FROM email_logs ORDER BY created_at DESC LIMIT 5;
"""


def show_notification() -> None:
    header(f"NOTIFICATION  ·  PostgreSQL (Docker: {PG_CONTAINER})  ·  database tdtu_notification")
    try:
        r = subprocess.run(["docker", "exec", PG_CONTAINER, "psql", "-U", "tdtu_food", "-d", "tdtu_notification",
                            "-P", "pager=off", "-c", PG_SQL],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    except FileNotFoundError:
        print("  Không tìm thấy lệnh docker. Hãy mở Docker Desktop.")
        return
    except subprocess.TimeoutExpired:
        print("  Docker không phản hồi sau 30 giây. Hãy kiểm tra Docker Desktop.")
        return
    if r.returncode != 0:
        print("  Không đọc được PostgreSQL. Hãy mở Docker Desktop và kiểm tra container đang chạy:")
        print(f"    docker ps   (cần thấy {PG_CONTAINER})")
        print("  Lỗi:", (r.stderr or r.stdout).strip()[:300])
        return
    print(r.stdout.rstrip())


# ---------------------------------------------------------------- H2: Order
H2_SQL = ("SELECT 'orders' AS BANG, COUNT(*) AS SO_DONG FROM ORDERS "
          "UNION ALL SELECT 'order_items', COUNT(*) FROM ORDER_ITEMS "
          "UNION ALL SELECT 'carts', COUNT(*) FROM CARTS "
          "UNION ALL SELECT 'cart_items', COUNT(*) FROM CART_ITEMS "
          "UNION ALL SELECT 'notification_outbox', COUNT(*) FROM NOTIFICATION_OUTBOX "
          "UNION ALL SELECT 'pickup_counters', COUNT(*) FROM PICKUP_COUNTERS;"
          "SELECT CUSTOMER_NAME, RESTAURANT_NAME, STATUS, TOTAL_PRICE, PAYMENT_STATUS, CREATED_AT "
          "FROM ORDERS ORDER BY CREATED_AT DESC LIMIT 5;"
          "SELECT STATUS, ATTEMPTS, LAST_ERROR, CREATED_AT, SENT_AT "
          "FROM NOTIFICATION_OUTBOX ORDER BY CREATED_AT DESC LIMIT 5")


def find_h2_jar() -> str | None:
    jars = sorted(glob.glob(str(Path.home() / ".m2/repository/com/h2database/h2/*/h2-*.jar")))
    jars = [j for j in jars if not j.endswith(("-sources.jar", "-javadoc.jar"))]
    return jars[-1] if jars else None


def snapshot_order(dest: Path) -> str:
    """Ghi bản sao order.mv.db vào dest. Trả về câu mô tả nguồn của bản sao."""
    req = urllib.request.Request(config.service_url("ORDER") + "/internal/backup",
                                 headers={"X-Internal-Key": config.internal_key()})
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # gọi thẳng 127.0.0.1, bỏ proxy hệ thống
        with opener.open(req, timeout=60) as r:
            data = r.read()
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            name = next(n for n in z.namelist() if n.endswith(".mv.db"))
            dest.write_bytes(z.read(name))
        return "bản sao nhất quán do Order đang chạy tạo ra (GET /internal/backup, lệnh BACKUP TO)"
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Order từ chối tạo bản sao (HTTP {e.code}); kiểm tra INTERNAL_KEY trong .env") from e
    except (urllib.error.URLError, OSError):
        src = DATA / "order.mv.db"                                          # Order đang tắt: tệp không bị khóa
        if not src.is_file():
            raise RuntimeError("Order không chạy và không thấy data/order.mv.db") from None
        shutil.copy2(src, dest)
        return "đọc thẳng tệp (Order đang tắt)"


def show_order() -> None:
    header(f"ORDER  ·  H2 (Java)  ·  {DATA / 'order.mv.db'}")
    jar = find_h2_jar()
    if not jar or not shutil.which("java"):
        print("  Thiếu Java hoặc thư viện H2 (build Order một lần bằng mvnw để Maven tải về).")
        return
    with tempfile.TemporaryDirectory(prefix="show_db_order_") as tmp:
        try:
            how = snapshot_order(Path(tmp) / "order.mv.db")
        except RuntimeError as e:
            print("  " + str(e))
            return
        print(f"  (nguồn: {how})")
        url = f"jdbc:h2:file:{(Path(tmp) / 'order').as_posix()};IFEXISTS=TRUE;ACCESS_MODE_DATA=r"
        try:
            r = subprocess.run(["java", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "-Dfile.encoding=UTF-8",
                                "-cp", jar, "org.h2.tools.Shell", "-url", url, "-user", "sa",
                                "-password", "", "-sql", H2_SQL],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        except subprocess.TimeoutExpired:
            print("  Java không phản hồi sau 60 giây.")
            return
    if r.returncode != 0:
        print("  Không đọc được H2. Lỗi:", (r.stderr or r.stdout).strip()[:400])
        return
    print(vn_text(r.stdout.rstrip()))
    print("  (cột CREATED_AT / SENT_AT đã đổi sang giờ Việt Nam)")


SHOW = {"restaurant": lambda: show_sqlite("restaurant"), "auth": lambda: show_sqlite("auth"),
        "review": lambda: show_sqlite("review"), "notification": show_notification, "order": show_order}

if __name__ == "__main__":
    which = sys.argv[1].lower() if len(sys.argv) > 1 else "all"
    if which != "all" and which not in SHOW:
        sys.exit("Dùng: python -X utf8 scripts/show_db.py [restaurant|auth|review|notification|order|all]")
    print(f"Giờ hiện tại (Việt Nam): {datetime.now(VN):%Y-%m-%d %H:%M:%S}")
    for name in (SHOW if which == "all" else [which]):
        SHOW[name]()
