# Phân tích và thiết kế tra cứu giao dịch MoMo

## 1. Input và Output

Mỗi mã giao dịch là một chuỗi. Hàm `normalize` bỏ khoảng trắng ở hai đầu và đổi chuỗi sang chữ hoa. Ví dụ, `" mm2402 "` trở thành `"MM2402"`.

| Hàm | Đầu vào | Giá trị trả về |
|---|---|---|
| `find_transaction(codes, target, index=0)` | `codes` là list chuỗi, `target` là chuỗi, `index` là số nguyên chỉ vị trí bắt đầu. | Trả về chỉ số của mã khớp đầu tiên kể từ `index`, tính theo list gốc. Nếu danh sách rỗng hoặc không tìm thấy thì trả `-1`. |
| `count_matches(codes, target, index=0)` | Cùng kiểu đầu vào với hàm tìm kiếm. | Trả về số dòng khớp kể từ `index`. Nếu không có dòng khớp hoặc danh sách rỗng thì trả `0`. |
| `search_message(codes, target)` | Danh sách mã và chuỗi mã do nhân viên nhập. | Trả về thông báo chứa mã đã chuẩn hóa. Khi tìm thấy, số dòng bằng chỉ số đầu tiên cộng 1. Nếu mã bị trùng, thông báo có thêm số lần xuất hiện. |

Các trường hợp đặc biệt:

- Mã viết thường hoặc có khoảng trắng vẫn khớp vì cả hai phía đều được chuẩn hóa trước khi so sánh.
- Khi mã bị trùng, hàm tìm dừng ở lần khớp đầu tiên. Hàm đếm tiếp tục xét đến hết danh sách.
- Với danh sách rỗng và mã `"MM2401"`, thông báo là `Không tìm thấy giao dịch MM2401.`
- Khi mã nhập chỉ có khoảng trắng, `search_message` trả ngay `Mã giao dịch trống, vui lòng nhập lại.`
- `index` được đánh số từ 0. Bản triển khai xem chỉ số âm hoặc chỉ số từ `len(codes)` trở lên là ngoài phạm vi. Hai hàm lần lượt trả `-1` và `0`.
- Trong suốt quá trình tra cứu, mọi lời gọi đều đọc cùng một list. Nội dung và thứ tự giao dịch được giữ nguyên.

## 2. Ba câu hỏi kiểm tra cho mỗi hàm đệ quy

| Câu hỏi | `find_transaction` | `count_matches` |
|---|---|---|
| Trường hợp cơ sở là gì? | Ra ngoài phạm vi thì trả `-1`. Nếu mã ở vị trí hiện tại khớp thì trả `index` ngay. | Ra ngoài phạm vi thì trả `0` vì không còn dòng nào để đếm. |
| Ghép kết quả nhỏ hơn thế nào? | Nếu dòng hiện tại không khớp, trả nguyên kết quả của lời gọi xét từ `index + 1`. Chỉ số đó đã là vị trí trong list gốc. | Dòng hiện tại đóng góp `1` nếu khớp hoặc `0` nếu khác. Cộng giá trị này với số lần khớp ở phần phía sau. |
| Vì sao tiến về cơ sở? | Mỗi lần gọi tăng `index` lên 1. Hàm sẽ gặp mã cần tìm hoặc đến cuối list. | Mỗi lần gọi tăng `index` lên 1. Khi `index == len(codes)`, hàm dừng. |

## 3. So sánh cắt list và truyền vị trí

Xét trường hợp phải duyệt hết n giao dịch từ vị trí 0.

| Cách làm | Tổng số phần tử được sao chép |
|---|---:|
| Mỗi lần gọi tạo `codes[1:]` | `(n - 1) + (n - 2) + ... + 1 + 0 = n(n - 1)/2` |
| Truyền cùng list và tăng `index` | `0` |

Với 600 giao dịch, cách cắt list sao chép tổng cộng `600 × 599 / 2 = 179.700` tham chiếu đến phần tử. Truyền `index` tránh toàn bộ số lần sao chép này. Các khung gọi đệ quy vẫn chiếm bộ nhớ.

## 4. Chạy tay find_transaction(["A", "B", "C"], "C")

| `index` | Mã đang xét | Việc thực hiện | Giá trị trả về khi quay lên |
|---:|---|---|---:|
| 0 | `"A"` | Khác `"C"`, gọi với `index = 1` | 2 |
| 1 | `"B"` | Khác `"C"`, gọi với `index = 2` | 2 |
| 2 | `"C"` | Khớp, trả ngay vị trí hiện tại | 2 |

Thứ tự gọi là `0 → 1 → 2`. Khung có `index = 2` trả về trước. Hai khung đang chờ đều trả tiếp giá trị `2`. Hàm tìm trả chỉ số `2`, còn thông báo cho nhân viên hiển thị **dòng 3**.

## 5. Call stack ở dòng 600 và trường hợp 5.000 giao dịch

Nếu mã khớp lần đầu tại dòng 600, hàm xét các chỉ số từ 0 đến 599. Ngay khi tìm thấy mã, có **600 khung `find_transaction`** trên call stack. Hàm dừng ngay tại `index = 599`.

```mermaid
flowchart BT
    A["Đáy stack · index = 0"] --> B["index = 1"]
    B --> C["index từ 2 đến 597 · 596 khung"]
    C --> D["index = 598"]
    D --> E["Đỉnh stack · index = 599 · tìm thấy"]
```

Hàm `count_matches` trên cùng danh sách cần thêm một lời gọi tại `index = 600` để trả về `0`. Vì vậy lượt đếm có **601 khung** ở thời điểm sâu nhất.

Nếu danh sách có 5.000 giao dịch, việc tìm mã gần cuối hoặc đếm hết danh sách có thể vượt giới hạn độ sâu đệ quy của Python và báo `RecursionError`. Với hệ thống cần hỗ trợ kích thước đó, có thể duyệt bằng vòng lặp, giữ chỉ số đầu tiên và một biến đếm. Cách này đọc cùng list một lần, tốn O(n) thời gian và O(1) bộ nhớ phụ khi độ dài mã được xem là cố định.

## 6. Độ phức tạp và số lời gọi

Gọi n là số giao dịch. Phân tích dưới đây tính theo n, xem độ dài mỗi mã là có giới hạn và tính cả bộ nhớ call stack.

| Hàm | Thời gian xấu nhất | Bộ nhớ phụ xấu nhất | Giải thích |
|---|---|---|---|
| `find_transaction` | O(n) | O(n) | Có thể phải xét đến cuối danh sách. Nếu khớp ngay dòng đầu thì chỉ cần O(1) thời gian và bộ nhớ. |
| `count_matches` | O(n) | O(n) | Xét toàn bộ phần danh sách từ chỉ số bắt đầu rồi cộng kết quả khi quay lên. |
| `search_message` | O(n) | O(n) | Tìm vị trí trước, sau đó đếm nếu đã tìm thấy. Hai lượt chạy nối tiếp. |

Số lời gọi dưới đây chỉ đếm `find_transaction` và `count_matches`, kể cả lần gọi đầu và lần chạm cơ sở. Gọi `j` là số dòng khớp đầu tiên, đánh số từ 1.

| Tình huống | Lời gọi tìm | Lời gọi đếm | Tổng |
|---|---:|---:|---:|
| Mã nhập trống | 0 | 0 | 0 |
| Mã không tồn tại | n + 1 | 0 | n + 1 |
| Khớp lần đầu ở dòng j | j | n + 1 | j + n + 1 |
| Khớp lần đầu ở dòng cuối | n | n + 1 | 2n + 1 |

Ví dụ, mã ở dòng cuối của 600 giao dịch cần `600 + 601 = 1.201` lời gọi trong cả hai lượt. Lúc sâu nhất chỉ có **601 khung của hàm đệ quy** vì lượt tìm đã trả về xong trước khi lượt đếm bắt đầu.

## 7. Bộ dữ liệu thử và kết quả chạy thật

Dùng hai danh sách:

```python
S = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]
L = [f"MM{k:05d}" for k in range(600)]
```

Ở các dòng ghi “tìm và đếm”, kết quả là cặp gồm giá trị của `find_transaction` và giá trị của `count_matches`, theo thứ tự đó.

| Đầu vào và thao tác | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `search_message(S, "mm2405 ")` | Tìm thấy MM2405 ở dòng 5. | Tìm thấy MM2405 ở dòng 5. |
| `search_message(S, " MM2402 ")` | Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng). | Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng). |
| Tìm và đếm `"MM9999"` trong `S` | `(-1, 0)` | `(-1, 0)` |
| Tìm và đếm `"MM2401"` trong `[]` | `(-1, 0)` | `(-1, 0)` |
| `search_message(S, "   ")` | Mã giao dịch trống, vui lòng nhập lại. | Mã giao dịch trống, vui lòng nhập lại. |
| Tìm và đếm `"MM00599"` trong `L` | `(599, 1)` | `(599, 1)` |
| Tìm và đếm `" mm2402 "` trong `S`, bắt đầu ở `index = 2` | `(3, 1)` | `(3, 1)` |
| Tìm và đếm `"MM2401"` trong `S`, bắt đầu ở `index = 5` | `(-1, 0)` | `(-1, 0)` |