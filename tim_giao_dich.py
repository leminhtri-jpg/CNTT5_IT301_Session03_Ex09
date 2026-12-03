"""Tra cứu giao dịch theo mã cho tổng đài chăm sóc khách hàng ví MoMo."""


def normalize(code):
    """Có sẵn. Chuẩn hóa mã giao dịch: bỏ khoảng trắng hai đầu, đổi sang chữ in hoa."""
    return code.strip().upper()


def find_transaction(codes, target, index=0):
    # Cơ sở: đã ra ngoài phạm vi tìm kiếm.
    if not 0 <= index < len(codes):
        return -1

    if normalize(codes[index]) == normalize(target):
        return index

    # Dòng hiện tại không khớp, trả lại kết quả từ dòng kế tiếp.
    return find_transaction(codes, target, index + 1)


def count_matches(codes, target, index=0):
    # Cơ sở: không còn dòng nào để đếm.
    if not 0 <= index < len(codes):
        return 0

    # Mỗi dòng khớp đóng góp 1 vào số lần xuất hiện.
    match = 1 if normalize(codes[index]) == normalize(target) else 0
    return match + count_matches(codes, target, index + 1)


def search_message(codes, target):
    code = normalize(target)
    if not code:
        return "Mã giao dịch trống, vui lòng nhập lại."

    first_index = find_transaction(codes, code)
    if first_index == -1:
        return f"Không tìm thấy giao dịch {code}."

    line = first_index + 1
    total = count_matches(codes, code)

    if total > 1:
        return (
            f"Tìm thấy {code} ở dòng {line} "
            f"(mã xuất hiện {total} lần, cần kiểm tra trùng)."
        )

    return f"Tìm thấy {code} ở dòng {line}."


if __name__ == "__main__":
    codes = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]
    print(search_message(codes, "MM2403"))
    print(search_message(codes, "mm2405 "))
    print(search_message(codes, "MM2402"))
    print(search_message(codes, "MM9999"))
    print(search_message([], "MM2401"))
    print(search_message(codes, "   "))