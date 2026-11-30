"""Dữ liệu 20 quán mẫu quanh TDTU (scripts/seed_restaurants_q7.py): kiểm tra tĩnh, không cần chạy hệ thống.
Bắt lỗi nhập liệu (trùng tên, giá / giờ sai, địa chỉ ngoài Quận 7, mã ngân hàng không có trong danh sách)."""
import re
from collections import Counter

from scripts import seed_restaurants_q7 as q7
from services.auth.banks import BANKS

NEAR_TDTU_STREETS = ("Nguyễn Hữu Thọ", "Huỳnh Tấn Phát", "Nguyễn Văn Linh", "Lê Văn Lương", "Nguyễn Thị Thập",
                     "Phạm Hữu Lầu", "Trần Trọng Cung", "Lâm Văn Bền", "Hoàng Quốc Việt")


def test_twenty_restaurants_unique_names_and_valid_owner_index():
    names = [r[1] for r in q7.RESTAURANTS]
    assert len(names) == 20 and len(set(names)) == 20, [n for n, c in Counter(names).items() if c > 1]
    assert {r[0] for r in q7.RESTAURANTS} <= set(range(len(q7.OWNERS)))
    per_owner = Counter(r[0] for r in q7.RESTAURANTS)
    assert all(per_owner[i] == 2 for i in range(len(q7.OWNERS))), per_owner            # 10 chủ quán, mỗi người 2 quán


def test_every_address_is_a_real_street_in_district_7():
    for _, name, address, *_ in q7.RESTAURANTS:
        assert address.endswith("Tân Phong, Q7"), (name, address)
        assert any(street in address for street in NEAR_TDTU_STREETS), (name, address)
        assert 3 <= len(address) <= 300


def test_restaurant_fields_match_api_limits():
    for _, name, address, desc, op, cl, items in q7.RESTAURANTS:
        assert 2 <= len(name) <= 150 and len(desc) <= 1000
        assert re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", op) and re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", cl), name
        assert op < cl, (name, op, cl)


def test_menus_are_complete_and_valid():
    categories = {q7.MAIN, q7.SIDE, q7.DRINK, q7.SWEET}
    for _, name, _, _, _, _, items in q7.RESTAURANTS:
        assert 8 <= len(items) <= 9, (name, len(items))
        item_names = [i[0] for i in items]
        assert len(set(item_names)) == len(item_names), (name, "trùng tên món")
        for item, price, category, desc in items:
            assert 1 <= len(item) <= 150 and category in categories, (name, item, category)
            assert isinstance(price, int) and 3000 <= price <= 200000 and price % 1000 == 0, (name, item, price)
            assert desc is None or 0 < len(desc) <= 1000


def test_sold_out_items_exist_in_the_menus():
    menus = {r[1]: {i[0] for i in r[6]} for r in q7.RESTAURANTS}
    for rest, item in q7.SOLD_OUT:
        assert item in menus[rest], (rest, item)
    assert len(q7.SOLD_OUT) == 3


def test_owner_accounts_are_demo_only_and_unique():
    bins = {b["bin"] for b in BANKS}
    emails = [o[0] for o in q7.OWNERS]
    assert len(set(emails)) == len(emails) and all(e.endswith("@demo.tdtu.vn") for e in emails)
    assert len({o[4] for o in q7.OWNERS}) == len(q7.OWNERS)                               # số tài khoản DEMO không trùng
    assert len({o[2] for o in q7.OWNERS}) == len(q7.OWNERS)
    for email, name, phone, bank_bin, account in q7.OWNERS:
        assert re.fullmatch(r"0\d{9}", phone) and re.fullmatch(r"\d{6,19}", account), email
        assert bank_bin in bins, (email, bank_bin)
        assert 2 <= len(name) <= 100
    # không trùng email với tài khoản của seed_data.py (chuquan1, chuquan2)
    from scripts import seed_data
    assert not set(emails) & {u[0] for u in seed_data.USERS}
    # không trùng tên với 4 quán demo của seed_data.py
    assert not {r[1] for r in q7.RESTAURANTS} & {r[2] for r in seed_data.RESTAURANTS}
