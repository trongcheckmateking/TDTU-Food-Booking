"""20 quán ăn MẪU quanh Đại học Tôn Đức Thắng (19 Nguyễn Hữu Thọ, Tân Phong, Quận 7), nạp QUA REST API.

LƯU Ý VỀ DỮ LIỆU: đây là dữ liệu HƯ CẤU để demo. Tên quán, số nhà, thực đơn, giá và chủ quán đều do nhóm tự đặt; chỉ tên
ĐƯỜNG là có thật ở Quận 7 (Nguyễn Hữu Thọ, Huỳnh Tấn Phát, Nguyễn Văn Linh, Lê Văn Lương...). Không lấy từ Google Maps,
không phải quán có thật; không dùng tên / số điện thoại / tài khoản ngân hàng của ai. Chủ quán dùng tài khoản nhận tiền DEMO
(chủ tài khoản ghi "TAI KHOAN DEMO", giao diện cảnh báo không chuyển tiền thật).

Gồm 10 tài khoản chủ quán (mỗi người 2 quán), 20 quán đã được admin duyệt (hiện ra ở trang sinh viên), 8-9 món mỗi quán
chia theo danh mục, và một ảnh đại diện cho mỗi quán trong scripts/q7_images/ (ảnh chụp thật của món tương ứng, lấy từ Wikimedia
Commons theo giấy phép mở, nguồn và tác giả ghi trong scripts/q7_images/CREDITS.md; chỉ minh họa loại món, không phải ảnh của quán).
Chạy lại không tạo trùng (quán, món và ảnh đã có được giữ nguyên); seed(refresh_images=True) tải ảnh mới thay ảnh cũ.

    python scripts/seed_restaurants_q7.py                    # hệ thống chạy bằng manage.py (đọc .env)
    docker compose cp scripts auth:/app/                     # Docker: chạy TRONG container auth
    docker compose exec auth python -c "from scripts.seed_restaurants_q7 import seed; print(seed())"
"""
from __future__ import annotations

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.seed_data import ADMIN, ADMIN_PASSWORD, DEMO_PASSWORD, Api  # noqa: E402

AREA = "Tân Phong, Q7"
IMAGES = Path(__file__).resolve().parent / "q7_images"      # 01.jpg ... 20.jpg (1600x900) theo thứ tự RESTAURANTS; nguồn: CREDITS.md

# email, họ tên, số điện thoại, mã ngân hàng (có trong GET /api/banks), số tài khoản DEMO
OWNERS = [
    ("chuquan03@demo.tdtu.vn", "Nguyễn Thị Lan", "0901000031", "970436", "0000000000031"),
    ("chuquan04@demo.tdtu.vn", "Trần Văn Hậu", "0901000032", "970422", "0000000000032"),
    ("chuquan05@demo.tdtu.vn", "Lê Thị Mai", "0901000033", "970415", "0000000000033"),
    ("chuquan06@demo.tdtu.vn", "Phạm Quốc Bảo", "0901000034", "970418", "0000000000034"),
    ("chuquan07@demo.tdtu.vn", "Võ Thị Hạnh", "0901000035", "970407", "0000000000035"),
    ("chuquan08@demo.tdtu.vn", "Đặng Minh Tâm", "0901000036", "970432", "0000000000036"),
    ("chuquan09@demo.tdtu.vn", "Bùi Thị Thu", "0901000037", "970423", "0000000000037"),
    ("chuquan10@demo.tdtu.vn", "Hoàng Gia Huy", "0901000038", "970436", "0000000000038"),
    ("chuquan11@demo.tdtu.vn", "Ngô Thị Yến", "0901000039", "970422", "0000000000039"),
    ("chuquan12@demo.tdtu.vn", "Đỗ Văn Khoa", "0901000040", "970415", "0000000000040"),
]

MAIN, SIDE, DRINK, SWEET = "Món chính", "Món ăn kèm", "Đồ uống", "Tráng miệng"

# (chủ quán 0-9, tên, địa chỉ, mô tả, giờ mở, giờ đóng, [(món, giá, danh mục, mô tả hoặc None)])
RESTAURANTS = [
    (0, "Cơm Tấm Sườn Cây Me", f"45 Nguyễn Hữu Thọ, {AREA}", "Cơm tấm sườn nướng than, bì, chả trứng hấp", "06:00", "20:30", [
        ("Cơm tấm sườn nướng", 38000, MAIN, "Sườn cọng nướng than, mỡ hành"),
        ("Cơm tấm sườn bì chả", 45000, MAIN, "Đủ bộ sườn, bì, chả trứng"),
        ("Cơm tấm sườn trứng ốp la", 42000, MAIN, None),
        ("Cơm tấm bì chả", 32000, MAIN, None),
        ("Cơm gà nướng", 40000, MAIN, None),
        ("Canh khổ qua dồn thịt", 15000, SIDE, None),
        ("Trứng ốp la thêm", 8000, SIDE, None),
        ("Trà đá", 3000, DRINK, None),
        ("Nước ngọt lon", 12000, DRINK, None)]),
    (0, "Phở Bắc Hà Nội Xưa", f"112 Nguyễn Hữu Thọ, {AREA}", "Phở bò tái, chín, gầu; nước dùng hầm xương 12 tiếng", "05:30", "22:00", [
        ("Phở tái", 45000, MAIN, None),
        ("Phở chín", 45000, MAIN, None),
        ("Phở tái gầu", 50000, MAIN, "Thịt tái và gầu giòn"),
        ("Phở đặc biệt", 60000, MAIN, "Tái, chín, gầu, nạm, gân"),
        ("Phở gà", 42000, MAIN, None),
        ("Quẩy giòn", 6000, SIDE, "Một cặp"),
        ("Trứng chần nước dùng", 7000, SIDE, None),
        ("Trà đá", 3000, DRINK, None),
        ("Trà chanh", 12000, DRINK, None)]),
    (1, "Bánh Mì Hẻm Nhỏ", f"Hẻm 23 Nguyễn Hữu Thọ, {AREA}", "Bánh mì nóng giòn, pate tự làm", "05:00", "13:00", [
        ("Bánh mì thịt nguội", 22000, MAIN, None),
        ("Bánh mì chả lụa", 20000, MAIN, None),
        ("Bánh mì xíu mại", 25000, MAIN, "Xíu mại sốt cà"),
        ("Bánh mì ốp la", 20000, MAIN, "Hai trứng ốp la"),
        ("Bánh mì thập cẩm", 30000, MAIN, "Đủ loại nhân"),
        ("Bánh mì chay", 18000, MAIN, None),
        ("Sữa đậu nành", 10000, DRINK, None),
        ("Cà phê sữa đá", 18000, DRINK, None),
        ("Trà đào", 20000, DRINK, None)]),
    (1, "Bún Đậu Mắm Tôm Cô Sen", f"8 Huỳnh Tấn Phát, {AREA}", "Bún đậu mắm tôm, chả cốm, nem chua rán", "10:00", "21:30", [
        ("Mẹt bún đậu 1 người", 55000, MAIN, "Đậu rán, chả cốm, thịt luộc, bún lá"),
        ("Mẹt bún đậu 2 người", 105000, MAIN, "Mẹt lớn cho hai người"),
        ("Bún đậu đậu hũ rán", 38000, MAIN, None),
        ("Bún đậu thịt luộc", 45000, MAIN, None),
        ("Chả cốm chiên", 30000, SIDE, None),
        ("Nem chua rán", 28000, SIDE, None),
        ("Đậu hũ rán thêm", 15000, SIDE, None),
        ("Trà tắc", 10000, DRINK, None),
        ("Nước sâm", 10000, DRINK, None)]),
    (2, "Mì Quảng Bà Nam", f"210 Nguyễn Văn Linh, {AREA}", "Mì Quảng gà, tôm thịt, ếch; bánh tráng mè nướng", "06:30", "14:00", [
        ("Mì Quảng tôm thịt", 42000, MAIN, None),
        ("Mì Quảng gà", 45000, MAIN, None),
        ("Mì Quảng ếch", 55000, MAIN, "Ếch xào nghệ"),
        ("Mì Quảng đặc biệt", 58000, MAIN, "Tôm, thịt, trứng cút"),
        ("Bánh tráng mè nướng", 5000, SIDE, None),
        ("Chả giò", 25000, SIDE, "Ba cuốn"),
        ("Trà đá", 3000, DRINK, None),
        ("Nước mía", 12000, DRINK, None)]),
    (2, "Hủ Tiếu Nam Vang Cô Bảy", f"77 Lê Văn Lương, {AREA}", "Hủ tiếu Nam Vang nước và khô, tôm thịt, bao tử", "06:00", "14:30", [
        ("Hủ tiếu Nam Vang nước", 45000, MAIN, None),
        ("Hủ tiếu Nam Vang khô", 47000, MAIN, "Kèm chén nước lèo"),
        ("Hủ tiếu bò kho", 48000, MAIN, None),
        ("Mì Nam Vang", 45000, MAIN, None),
        ("Hủ tiếu đặc biệt", 60000, MAIN, "Tôm, thịt, gan, bao tử"),
        ("Bánh bao nhân thịt", 15000, SIDE, None),
        ("Trứng cút luộc", 6000, SIDE, None),
        ("Trà đá", 3000, DRINK, None),
        ("Nước đá chanh", 10000, DRINK, None)]),
    (3, "Cơm Gà Hội An Chị Hai", f"15 Nguyễn Thị Thập, {AREA}", "Cơm gà xé phay, gà ta luộc, cơm nấu nước luộc gà", "10:00", "21:00", [
        ("Cơm gà xé", 40000, MAIN, "Gà ta xé, hành tây, rau răm"),
        ("Cơm gà đùi", 45000, MAIN, None),
        ("Cơm gà đặc biệt", 52000, MAIN, "Đùi, lòng, trứng non"),
        ("Cơm gà xối mỡ", 42000, MAIN, None),
        ("Gỏi gà bắp cải", 35000, SIDE, None),
        ("Canh rau củ", 12000, SIDE, None),
        ("Trà đá", 3000, DRINK, None),
        ("Trà quất", 12000, DRINK, None)]),
    (3, "Bún Chả Hà Thành 7", f"60 Huỳnh Tấn Phát, {AREA}", "Bún chả than hoa, nem cua bể", "10:30", "20:30", [
        ("Bún chả 1 người", 42000, MAIN, "Chả viên, chả miếng nướng than"),
        ("Bún chả đặc biệt", 55000, MAIN, "Thêm nem cua bể"),
        ("Bún chả nem", 48000, MAIN, None),
        ("Bún nem cua bể", 45000, MAIN, None),
        ("Nem cua bể", 30000, SIDE, "Hai cuốn"),
        ("Rau sống thêm", 5000, SIDE, None),
        ("Trà đá", 3000, DRINK, None),
        ("Nước chanh", 12000, DRINK, None)]),
    (4, "Cháo Sườn Sụn Bà Chín", f"33 Phạm Hữu Lầu, {AREA}", "Cháo sườn sụn nấu nhừ, ăn sáng và khuya", "05:30", "23:00", [
        ("Cháo sườn sụn", 32000, MAIN, None),
        ("Cháo lòng", 35000, MAIN, None),
        ("Cháo sườn thêm trứng", 38000, MAIN, None),
        ("Cháo gà", 35000, MAIN, None),
        ("Cháo thịt bằm", 28000, MAIN, "Dành cho người ăn ít"),
        ("Quẩy giòn", 6000, SIDE, None),
        ("Trứng muối", 8000, SIDE, None),
        ("Trà đá", 3000, DRINK, None)]),
    (4, "Bánh Cuốn Nóng Dì Tám", f"19 Trần Trọng Cung, {AREA}", "Bánh cuốn tráng tại chỗ, nhân thịt nấm mộc nhĩ", "06:00", "11:30", [
        ("Bánh cuốn nhân thịt", 30000, MAIN, "Mười cuốn nhỏ"),
        ("Bánh cuốn chả lụa", 35000, MAIN, None),
        ("Bánh cuốn trứng", 32000, MAIN, None),
        ("Bánh cuốn đặc biệt", 42000, MAIN, "Nhân thịt, chả, trứng"),
        ("Chả lụa thêm", 10000, SIDE, None),
        ("Nem chua", 15000, SIDE, None),
        ("Trà đá", 3000, DRINK, None),
        ("Sữa đậu nành", 10000, DRINK, None)]),
    (5, "Mì Cay Seoul Góc Phố", f"57 Nguyễn Văn Linh, {AREA}", "Mì cay 7 cấp độ, tokbokki, kimbap", "10:00", "22:00", [
        ("Mì cay hải sản", 45000, MAIN, "Chọn cấp độ cay 1-7"),
        ("Mì cay bò", 48000, MAIN, None),
        ("Mì cay kim chi", 42000, MAIN, None),
        ("Mì cay phô mai", 50000, MAIN, None),
        ("Tokbokki phô mai", 40000, SIDE, None),
        ("Kimbap chiên", 30000, SIDE, None),
        ("Chả cá Hàn Quốc", 25000, SIDE, None),
        ("Trà đào cam sả", 25000, DRINK, None),
        ("Soda việt quất", 25000, DRINK, None)]),
    (5, "Cơm Chay Hoa Sen", f"28 Lê Văn Lương, {AREA}", "Cơm chay thanh đạm, đậu hũ, nấm, rau củ theo mùa", "09:30", "19:30", [
        ("Cơm chay phần 3 món", 30000, MAIN, "Chọn 3 món từ tủ"),
        ("Cơm chay phần 4 món", 38000, MAIN, None),
        ("Bún chay", 32000, MAIN, None),
        ("Mì xào chay", 30000, MAIN, None),
        ("Đậu hũ sốt nấm", 25000, SIDE, None),
        ("Canh nấm rơm", 15000, SIDE, None),
        ("Trà lài", 8000, DRINK, None),
        ("Nước ép cà rốt", 20000, DRINK, None)]),
    (6, "Gà Rán Giòn Tan 7", f"90 Nguyễn Hữu Thọ, {AREA}", "Gà rán giòn, khoai chiên, burger gà", "10:00", "22:00", [
        ("Gà rán 1 miếng", 25000, MAIN, None),
        ("Combo 2 miếng + khoai + nước", 69000, MAIN, "Gà rán, khoai chiên vừa, nước ngọt"),
        ("Combo 3 miếng + khoai + nước", 95000, MAIN, None),
        ("Burger gà giòn", 39000, MAIN, None),
        ("Cơm gà rán", 40000, MAIN, None),
        ("Khoai tây chiên", 20000, SIDE, None),
        ("Gà viên popcorn", 30000, SIDE, None),
        ("Nước ngọt ly", 12000, DRINK, None),
        ("Trà đào", 22000, DRINK, None)]),
    (6, "Pizza Lò Củi Nhà Ý", f"144 Huỳnh Tấn Phát, {AREA}", "Pizza đế mỏng nướng lò củi, mì Ý, salad", "10:30", "22:00", [
        ("Pizza phô mai 20cm", 79000, MAIN, None),
        ("Pizza xúc xích 20cm", 89000, MAIN, None),
        ("Pizza hải sản 20cm", 109000, MAIN, None),
        ("Mì Ý bò bằm", 65000, MAIN, "Sốt cà bò bằm"),
        ("Mì Ý kem nấm", 69000, MAIN, None),
        ("Salad Caesar", 45000, SIDE, None),
        ("Bánh mì bơ tỏi", 25000, SIDE, None),
        ("Nước ngọt lon", 15000, DRINK, None)]),
    (7, "Trà Sữa Nắng Sài Gòn", f"2 Nguyễn Hữu Thọ, {AREA}", "Trà sữa, trà trái cây, topping tự nấu", "09:00", "22:30", [
        ("Trà sữa trân châu đen", 28000, DRINK, "Size M, 70% đường"),
        ("Trà sữa matcha", 35000, DRINK, None),
        ("Trà sữa khoai môn", 35000, DRINK, None),
        ("Hồng trà sữa", 26000, DRINK, None),
        ("Trà đào cam sả", 30000, DRINK, None),
        ("Trà vải", 30000, DRINK, None),
        ("Trà sữa thêm thạch", 5000, SIDE, "Topping thêm"),
        ("Bánh flan", 15000, SWEET, None),
        ("Pudding trứng", 15000, SWEET, None)]),
    (7, "Cà Phê Sách Góc Nhỏ", f"5 Hoàng Quốc Việt, {AREA}", "Cà phê rang xay, không gian yên tĩnh có wifi để học bài", "07:00", "22:00", [
        ("Cà phê đen đá", 18000, DRINK, None),
        ("Cà phê sữa đá", 20000, DRINK, None),
        ("Bạc xỉu", 25000, DRINK, None),
        ("Cappuccino", 35000, DRINK, None),
        ("Cà phê muối", 28000, DRINK, None),
        ("Trà gừng mật ong", 25000, DRINK, None),
        ("Bánh croissant", 25000, SWEET, None),
        ("Tiramisu", 38000, SWEET, None)]),
    (8, "Chè Khúc Bạch Dì Út", f"18 Nguyễn Thị Thập, {AREA}", "Chè khúc bạch, chè thái, chè dưỡng nhan", "12:00", "22:30", [
        ("Chè khúc bạch", 25000, SWEET, "Khúc bạch, nhãn, hạnh nhân"),
        ("Chè thái", 25000, SWEET, None),
        ("Chè dưỡng nhan", 30000, SWEET, None),
        ("Chè bắp", 18000, SWEET, None),
        ("Chè thập cẩm", 22000, SWEET, None),
        ("Sương sa hạt lựu", 25000, SWEET, None),
        ("Rau câu dừa", 20000, SWEET, None),
        ("Trà đá", 3000, DRINK, None)]),
    (8, "Sinh Tố & Nước Ép Vườn Xanh", f"70 Phạm Hữu Lầu, {AREA}", "Sinh tố, nước ép trái cây tươi, không đường hóa học", "07:00", "21:30", [
        ("Sinh tố bơ", 35000, DRINK, None),
        ("Sinh tố xoài", 30000, DRINK, None),
        ("Sinh tố dâu", 32000, DRINK, None),
        ("Nước ép cam", 28000, DRINK, None),
        ("Nước ép dưa hấu", 25000, DRINK, None),
        ("Nước ép cà rốt táo", 28000, DRINK, None),
        ("Sữa chua trái cây", 30000, SWEET, None),
        ("Salad trái cây", 30000, SWEET, None)]),
    (9, "Ăn Vặt Tụ Điểm Cổng Trường", f"Đối diện cổng Nguyễn Hữu Thọ, {AREA}", "Bánh tráng trộn, xiên que, cá viên chiên, trà tắc", "14:00", "22:00", [
        ("Bánh tráng trộn", 20000, MAIN, None),
        ("Bánh tráng nướng", 22000, MAIN, "Trứng, hành, xúc xích"),
        ("Cá viên chiên (10 viên)", 20000, SIDE, None),
        ("Xiên bò viên", 15000, SIDE, None),
        ("Xiên phô mai que", 18000, SIDE, None),
        ("Khoai lang kén", 20000, SIDE, None),
        ("Trà tắc", 10000, DRINK, None),
        ("Nước ngọt lon", 12000, DRINK, None)]),
    (9, "Bún Riêu Cua Đồng Bà Hạnh", f"40 Lâm Văn Bền, {AREA}", "Bún riêu cua đồng, gạch cua, đậu hũ chiên, huyết", "06:00", "13:30", [
        ("Bún riêu cua", 40000, MAIN, None),
        ("Bún riêu đặc biệt", 52000, MAIN, "Thêm giò, chả, huyết"),
        ("Bún riêu chả", 45000, MAIN, None),
        ("Bún mọc", 42000, MAIN, None),
        ("Bún riêu ốc", 45000, MAIN, None),
        ("Đậu hũ chiên thêm", 8000, SIDE, None),
        ("Giò thêm", 12000, SIDE, None),
        ("Trà đá", 3000, DRINK, None)]),
]

# ảnh cho 3 quán demo có sẵn của seed_data.py (chỉ gắn khi quán đã có trong hệ thống): (tên quán, chủ quán, tệp ảnh)
DEMO_IMAGES = [("Bún Bò Huế O Hà", "chuquan2@demo.tdtu.vn", "demo-bun-bo-hue.jpg"),
               ("Cơm Tấm Cô Ba", "chuquan1@demo.tdtu.vn", "demo-com-tam-co-ba.jpg"),
               ("Bánh Mì 24h", "chuquan2@demo.tdtu.vn", "demo-banh-mi-24h.jpg")]

# món đang hết (hiện nhưng không đặt được) để demo trạng thái
SOLD_OUT = {("Phở Bắc Hà Nội Xưa", "Phở đặc biệt"), ("Mì Quảng Bà Nam", "Mì Quảng ếch"),
            ("Gà Rán Giòn Tan 7", "Combo 3 miếng + khoai + nước")}


def seed(refresh_images: bool = False) -> dict:
    from services.auth.admin_tools import create_admin, mark_email_verified
    api = Api()
    counts = {"owners": 0, "restaurants": 0, "menu_items": 0, "approved": 0, "images": 0}
    create_admin(ADMIN[0], ADMIN[1], ADMIN_PASSWORD)
    admin = api.login(ADMIN[0], ADMIN_PASSWORD)

    owners = []
    for email, name, phone, bin_, account in OWNERS:
        bank = {"bank_bin": bin_, "bank_account": account, "bank_holder": "TAI KHOAN DEMO"}
        r = api.s.post(api.url["auth"] + "/api/users/register", timeout=30, json={
            "name": name, "email": email, "password": DEMO_PASSWORD, "role": "chu_quan", "phone": phone,
            "accept_terms": True, **bank})
        if r.status_code == 201:
            counts["owners"] += 1
        elif r.status_code != 409:
            raise RuntimeError(f"Đăng ký {email}: {r.status_code} {r.text[:200]}")
        mark_email_verified(email)                  # tài khoản mẫu không cần nhập mã OTP (ghi thẳng DB của Auth như seed_data)
        token = api.login(email, DEMO_PASSWORD)
        me = api.call("GET", "auth", "/api/users/me", token)
        if not me.get("bank_account"):
            api.call("PUT", "auth", "/api/users/me/payout", token, json={**bank, "password": DEMO_PASSWORD})
        owners.append(token)

    for index, (owner, name, address, desc, op, cl, items) in enumerate(RESTAURANTS, start=1):
        token = owners[owner]
        mine = {r["name"]: r for r in api.call("GET", "restaurant", "/api/restaurants/mine", token)}
        if name in mine:
            rest = mine[name]
        else:
            rest = api.call("POST", "restaurant", "/api/restaurants", token,
                            json={"name": name, "address": address, "description": desc, "open_time": op, "close_time": cl})
            counts["restaurants"] += 1
        image = IMAGES / f"{index:02d}.jpg"
        if image.is_file() and (refresh_images or not rest.get("image_url")):   # quán đã có ảnh thì giữ nguyên, trừ khi refresh
            up = api.s.post(api.url["restaurant"] + "/api/uploads", data=image.read_bytes(), timeout=60,
                            headers={**token, "Content-Type": "image/jpeg"})
            if up.status_code != 201:
                raise RuntimeError(f"Tải ảnh {image.name}: {up.status_code} {up.text[:200]}")
            api.call("PATCH", "restaurant", f"/api/restaurants/{rest['id']}", token, json={"image_url": up.json()["url"]})
            counts["images"] += 1
        existing = {m["name"]: m for m in api.call("GET", "restaurant", f"/api/restaurants/{rest['id']}/menu", token,
                                                   params={"all": "true"})}
        for item, price, category, idesc in items:
            if item in existing:
                continue
            body = {"name": item, "price": price, "category": category, "status": "available"}
            if idesc:
                body["description"] = idesc
            existing[item] = api.call("POST", "restaurant", f"/api/restaurants/{rest['id']}/menu", token, json=body)
            counts["menu_items"] += 1
        if rest["status"] != "active":
            api.call("PATCH", "restaurant", f"/api/admin/restaurants/{rest['id']}/status", admin, json={"status": "active"})
            counts["approved"] += 1
        for item, m in existing.items():
            if (name, item) in SOLD_OUT and m["status"] != "sold_out":
                api.call("PATCH", "restaurant", f"/api/menu-items/{m['id']}", token, json={"status": "sold_out"})
    for rname, email, filename in DEMO_IMAGES:
        image = IMAGES / filename
        try:
            token = api.login(email, DEMO_PASSWORD)
        except RuntimeError:                                    # tài khoản demo chưa có (chưa chạy manage.py seed): bỏ qua
            continue
        rest = {r["name"]: r for r in api.call("GET", "restaurant", "/api/restaurants/mine", token)}.get(rname)
        if rest and image.is_file() and (refresh_images or not rest.get("image_url")):
            up = api.s.post(api.url["restaurant"] + "/api/uploads", data=image.read_bytes(), timeout=60,
                            headers={**token, "Content-Type": "image/jpeg"})
            if up.status_code != 201:
                raise RuntimeError(f"Tải ảnh {filename}: {up.status_code} {up.text[:200]}")
            api.call("PATCH", "restaurant", f"/api/restaurants/{rest['id']}", token, json={"image_url": up.json()["url"]})
            counts["images"] += 1
    return counts


if __name__ == "__main__":
    print("Đã nạp quán mẫu quanh TDTU:", seed(refresh_images="--refresh-images" in sys.argv))
