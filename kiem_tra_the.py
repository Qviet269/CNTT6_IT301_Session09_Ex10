"""Kiểm tra thẻ định dạng trong mô tả sản phẩm người bán đăng lên Tiki."""


def find_tags(text):
    """Có sẵn. List các bộ (vị trí, thẻ) theo thứ tự xuất hiện; thẻ là chuỗi dạng <ten>, </ten> hoặc <ten/> với ten chỉ gồm chữ cái."""
    tags = []
    i = 0
    while i < len(text):
        if text[i] == "<":
            end = text.find(">", i)
            if end != -1:
                inner = text[i + 1:end]
                core = inner[1:] if inner.startswith("/") else inner
                core = core[:-1] if core.endswith("/") and not inner.startswith("/") else core
                if core.isalpha():
                    tags.append((i, text[i:end + 1]))
                    i = end + 1
                    continue
        i += 1
    return tags


def check_tags(text):
    """None nếu mọi thẻ mở, đóng đúng cặp và đúng thứ tự lồng; ngược lại là dòng mô tả lỗi đầu tiên."""
    tags = find_tags(text)
    open_stack = []  # Ngăn xếp lưu (tên_thẻ_viết_thường, vị_trí_mở); push/pop tốn O(1)

    for pos, raw_tag in tags:  # Duyệt qua t thẻ, tổng thời gian O(t)
        if raw_tag.endswith("/>"):
            # Thẻ tự đóng (ví dụ <br/>) không cần ghép cặp với thẻ khác
            continue

        if raw_tag.startswith("</"):
            close_name = raw_tag[2:-1].lower()
            if not open_stack:
                return f"Thẻ {raw_tag} ở vị trí {pos} không có thẻ mở"

            open_name, open_pos = open_stack.pop()
            if open_name != close_name:
                return f"Thẻ {raw_tag} ở vị trí {pos} không khớp với <{open_name}> ở vị trí {open_pos}"
        else:
            open_name = raw_tag[1:-1].lower()
            open_stack.append((open_name, pos))

    if open_stack:
        last_open_name, last_open_pos = open_stack[-1]
        return f"Thẻ <{last_open_name}> ở vị trí {last_open_pos} chưa đóng"

    return None


def review_message(text):
    """Dòng kết quả duyệt mô tả."""
    error = check_tags(text)
    if error is not None:
        return f"Từ chối: {error}"
    total_tags = len(find_tags(text))
    return f"Hợp lệ ({total_tags} thẻ)."


if __name__ == "__main__":
    samples = [
        "<b>Tai nghe</b> <i>chống ồn</i><br/>Pin <b>30 giờ</b>",
        "<b>Giảm <i>50%</b></i>",
        "Giá < 100k, </u>bảo hành 12 tháng",
        "<B>Hàng chính hãng</b>",
        "<ul><li>Màu đen<li>Màu trắng</ul>",
        "Không có thẻ nào",
    ]
    for text in samples:
        print(review_message(text))