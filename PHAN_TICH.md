# Phân tích và thiết kế: kiểm tra thẻ định dạng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `check_tags` | `text` (`str`): chuỗi mô tả sản phẩm chứa văn bản thường và các thẻ HTML đơn giản (`<ten>`, `</ten>`, `<ten/>`) | `None` (bao gồm cả chuỗi rỗng `""`, chuỗi không có thẻ, ký tự `<` như `Giá < 100k`, thẻ tự đóng `<br/>`, thẻ khác hoa/thường `<B>...</b>`, và 20.000 thẻ lồng sâu) | Chuỗi (`str`) mô tả lỗi đầu tiên:<br>- **Bẫy 1 (Lồng sai thứ tự):** `"Thẻ </b> ở vị trí 14 không khớp với <i> ở vị trí 8"`<br>- **Bẫy 2 (Thừa thẻ đóng):** `"Thẻ </u> ở vị trí 12 không có thẻ mở"`<br>- **Bẫy 3 (Thiếu thẻ đóng giữa chừng):** `"Thẻ </ul> ở vị trí 28 không khớp với <li> ở vị trí 15"`<br>- **Bẫy 3 (Thiếu thẻ đóng tới cuối chuỗi):** `"Thẻ <i> ở vị trí 8 chưa đóng"` |
| `review_message` | `text` (`str`): chuỗi mô tả sản phẩm cần duyệt | `f"Hợp lệ ({t} thẻ)."` với `t` là tổng số thẻ hợp lệ tìm được (kể cả thẻ tự đóng như `<br/>`) | `f"Từ chối: {dòng_lỗi}"` (ghép tiền tố `"Từ chối: "` trước chuỗi lỗi do `check_tags(text)` trả về) |

## 2. Ngăn xếp lưu gì; chạy tay

* **Ngăn xếp cần lưu gì cho mỗi thẻ mở:**
  * Mỗi phần tử đưa vào ngăn xếp là một bộ `(ten_the_thuong, vi_tri_mo)`:
    * `ten_the_thuong`: tên thẻ đã chuyển về chữ thường (ví dụ `<B>` lưu thành `"b"`) để so sánh không phân biệt hoa/thường với thẻ đóng và in đúng định dạng `<ten>` viết thường trong thông báo lỗi.
    * `vi_tri_mo`: chỉ số nguyên vị trí dấu `<` của thẻ mở trong `text` để báo chính xác vị trí khi thẻ không khớp hoặc chưa đóng.

* **Chạy tay chuỗi `"<b>Giảm <i>50%</b></i>"`:**

| Thẻ (vị trí) | Ngăn xếp sau thẻ | Hành động / Kết quả |
|---|---|---|
| `<b>` (vị trí `0`) | `[('b', 0)]` | Thẻ mở $\rightarrow$ đẩy `('b', 0)` vào ngăn xếp |
| `<i>` (vị trí `8`) | `[('b', 0), ('i', 8)]` | Thẻ mở $\rightarrow$ đẩy `('i', 8)` vào ngăn xếp |
| `</b>` (vị trí `14`) | `[('b', 0)]` *(dừng ngay)* | Thẻ đóng `"b"`, lấy đỉnh ngăn xếp là `('i', 8)`. Vì `"i" != "b"` $\rightarrow$ dừng và trả về: `"Thẻ </b> ở vị trí 14 không khớp với <i> ở vị trí 8"` |
| `</i>` (vị trí `18`) | *(không xét tới)* | Chương trình đã báo lỗi đầu tiên tại vị trí `14` nên không duyệt tiếp |

## 3. Ba kiểu sai và ba thông báo

* **So sánh với kiểm tra dấu ngoặc ở Lesson 02:**
  1. **Gặp dấu đóng nhưng không khớp với dấu mở trên đỉnh ngăn xếp** (ví dụ `([)]`):
     * Tương ứng thông báo: `"Thẻ </y> ở vị trí p2 không khớp với <x> ở vị trí p1"` (bao gồm cả trường hợp thẻ bên trong chưa đóng mà đã gặp thẻ đóng của thẻ bao ngoài như `<ul><li>...</ul>`).
  2. **Gặp dấu đóng nhưng ngăn xếp đang rỗng** (ví dụ `())`):
     * Tương ứng thông báo: `"Thẻ </y> ở vị trí p không có thẻ mở"`.
  3. **Duyệt hết chuỗi nhưng ngăn xếp vẫn còn dấu mở chưa được đóng** (ví dụ `(()`):
     * Tương ứng thông báo: `"Thẻ <x> ở vị trí p chưa đóng"`.

## 4. Thẻ chưa đóng: báo thẻ nào

* **Khi còn nhiều thẻ chưa đóng, vì sao thẻ mở sau cùng (đỉnh ngăn xếp) là thẻ nên báo:**
  * Các thẻ định dạng lồng nhau theo nguyên tắc LIFO (mở sau cùng phải đóng trước tiên). Trong `"<b>Hàng <i>mới"`, thẻ `<b>` chưa đóng là vì thẻ `<i>` nằm bên trong nó chưa được đóng trước; người bán phải thêm `</i>` rồi mới thêm `</b>`. Do đó, chỉ ra thẻ mở sau cùng (`<i>` ở đỉnh ngăn xếp) giúp người bán sửa đúng thẻ trong cùng bị thiếu trước.
* **Phản ví dụ chứng minh cách "chỉ đếm số thẻ mở và số thẻ đóng theo từng tên" là sai:**
  * Mô tả: `"<b><i></b></i>"` (hoặc `"</b><b>"`).
  * Theo cách đếm số lượng: có `1` thẻ `<b>`, `1` thẻ `</b>`, `1` thẻ `<i>`, `1` thẻ `</i>` nên kết luận nhầm là hợp lệ, trong khi thực tế các thẻ bị đan chéo sai thứ tự lồng (hoặc đóng trước khi mở).
* **Nếu sau này cho phép thuộc tính trong thẻ (ví dụ `<a href="...">`):**
  * **Phần phải đổi:** Hàm tách thẻ `find_tags(text)` (điều kiện `core.isalpha()` hiện tại sẽ loại bỏ thẻ có khoảng trắng, dấu `=`, dấu nháy) và bước trích xuất tên thẻ mở trong `check_tags` (cần lấy phần tên thẻ trước khoảng trắng đầu tiên, ví dụ `"a"` từ `<a href="...">`, thay vì `raw_tag[1:-1]`).
  * **Phần giữ nguyên:** Toàn bộ logic xử lý ngăn xếp (`push` thẻ mở, bỏ qua thẻ tự đóng `/>`, `pop` và đối chiếu tên thẻ khi gặp thẻ đóng `</ten>`, kiểm tra rỗng ở cuối) và định dạng 3 thông báo lỗi giữ nguyên hoàn toàn.

## 5. Bộ dữ liệu thử

| Mô tả | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `"<b>Tai nghe</b> <i>chống ồn</i><br/>Pin <b>30 giờ</b>"` | `Hợp lệ (7 thẻ).` | `Hợp lệ (7 thẻ).` |
| `"<b>Giảm <i>50%</b></i>"` *(Bẫy 1 — lồng sai thứ tự)* | `Từ chối: Thẻ </b> ở vị trí 14 không khớp với <i> ở vị trí 8` | `Từ chối: Thẻ </b> ở vị trí 14 không khớp với <i> ở vị trí 8` |
| `"Giá < 100k, </u>bảo hành 12 tháng"` *(Bẫy 2 — thừa thẻ đóng, bỏ qua `<` thường)* | `Từ chối: Thẻ </u> ở vị trí 12 không có thẻ mở` | `Từ chối: Thẻ </u> ở vị trí 12 không có thẻ mở` |
| `"<ul><li>Màu đen<li>Màu trắng</ul>"` *(Bẫy 3 — thiếu thẻ đóng `</li>`)* | `Từ chối: Thẻ </ul> ở vị trí 28 không khớp với <li> ở vị trí 15` | `Từ chối: Thẻ </ul> ở vị trí 28 không khớp với <li> ở vị trí 15` |
| `"<b>Hàng <i>mới"` *(Bẫy 3 — còn nhiều thẻ chưa đóng tới cuối chuỗi)* | `Từ chối: Thẻ <i> ở vị trí 8 chưa đóng` | `Từ chối: Thẻ <i> ở vị trí 8 chưa đóng` |
| `"<B>Hàng chính hãng</b>"` *(Bẫy 4 — thẻ tự đóng / không phân biệt hoa thường)* | `Hợp lệ (2 thẻ).` | `Hợp lệ (2 thẻ).` |
| `"<b>" * 20000 + "x" + "</b>" * 20000` *(Bẫy 5 — 20.000 thẻ lồng sâu)* | `Hợp lệ (40000 thẻ).` | `Hợp lệ (40000 thẻ).` |

## 6. Độ phức tạp

Gọi $n$ là độ dài chuỗi mô tả `text` và $t$ là số thẻ tìm được trong chuỗi ($t \le n / 3$):

* **Thời gian:** **$O(n + t)$** (tương đương **$O(n)$**).
  * Hàm `find_tags(text)` duyệt qua chuỗi độ dài $n$ một lần (với mỗi ký tự `<`, `text.find(">", i)` chỉ quét tới dấu `>` gần nhất nên tổng số ký tự quét qua không vượt quá $O(n)$).
  * Vòng lặp kiểm tra trong `check_tags` duyệt qua $t$ thẻ; tại mỗi thẻ chỉ thực hiện các thao tác `append`, `pop` trên ngăn xếp và cắt chuỗi tên thẻ tốn $O(1)$, tổng cộng $O(t)$.
* **Bộ nhớ phụ:** **$O(t)$** (trường hợp xấu nhất toàn bộ $t$ thẻ đều là thẻ mở lồng nhau, ngăn xếp lưu tối đa $t$ phần tử; tương đương $O(n)$ theo độ dài chuỗi).
````[cite: 8, 9, 10]