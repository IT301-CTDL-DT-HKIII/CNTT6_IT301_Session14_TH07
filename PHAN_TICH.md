# Phân tích và thiết kế: tìm vé Vexere

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Tìm chuyến còn chỗ | Điểm đi và điểm đến (chuỗi) | Các mã chuyến còn chỗ theo thứ tự, kèm số chỗ | Không có chuyến phù hợp hoặc mọi chuyến đã hết chỗ thì báo không có chuyến còn chỗ |
| Giữ chỗ | Mã chuyến (chuỗi), số vé (chuỗi số nguyên) | Mã chuyến và số chỗ còn lại | Số vé ngoài 1–5 hoặc không phải số báo “Số vé phải từ 1 đến 5”; mã không có báo “Không có chuyến <MÃ>”; không đủ chỗ báo số chỗ hiện có |
| Chọn giải pháp | 1 hoặc 2 | Đổi đối tượng tìm kiếm và giữ nguyên số chỗ | Lựa chọn khác báo “Lựa chọn không hợp lệ.” |
| Đo hai giải pháp | Không có | Thời gian workload của SearchV1 và SearchV2 với 2.000, 4.000, 8.000 chuyến | Không có dữ liệu nhập sai |
| Thoát | Không có | Đóng quầy bán vé và kết thúc | Lựa chọn menu ngoài 1–5 báo lựa chọn không hợp lệ |

## 2. Luồng chương trình

Tạo quầy mẫu bằng SearchV1. Mỗi lượt menu có thể tìm tuyến, giữ vé, đổi đối tượng tìm kiếm, đo hiệu năng hoặc thoát. Tên điểm được chuẩn hóa bằng route_key để bỏ khoảng trắng và không phân biệt hoa thường. Khi đổi giải pháp, lấy snapshot hiện tại rồi dựng lớp mới từ snapshot đó để giữ mã chuyến, tuyến và số chỗ. Lỗi khi giữ chỗ được in ra, sau đó menu tiếp tục.

## 3. Số đo trên máy của bạn

Phiên bản Python: 3.14.6, Windows 64 bit. Mỗi thời gian đo bằng timeit một lần chạy workload với n chuyến, gồm n lần tìm và n lần giữ một vé.

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---:|---:|---:|
| 2.000 | 271,1 | 5,7 |
| 4.000 | 1000,0 | 10,9 |
| 8.000 | 4052,6 | 26,5 |

## 4. Giải pháp 1

SearchV1 lưu mọi chuyến trong một list theo thứ tự ban đầu. Mỗi lần tìm tuyến hoặc tìm mã chuyến để giữ chỗ, nó duyệt từ đầu tới cuối list. Vì vậy mỗi thao tác tìm và giữ chỗ có thể duyệt n chuyến, còn một lượt workload gồm n lần tìm và n lần giữ chỗ có độ phức tạp O(n²). Dữ liệu lưu là O(n).

## 5. Giải pháp 2

SearchV2 giữ list _order để snapshot theo thứ tự ban đầu, dict _by_route ánh xạ khóa tuyến tới list các bản ghi của tuyến đó, và dict _by_id ánh xạ mã chuyến tới các bản ghi có mã đó. Khi khởi tạo, mỗi chuyến được đưa vào các chỉ mục. Tìm tuyến chỉ duyệt các chuyến thuộc tuyến ấy; giữ chỗ tra dict theo mã chuyến rồi cập nhật trực tiếp bản ghi. Việc giữ chỗ trung bình O(1), tìm tuyến O(k) với k là số chuyến của tuyến đó; bộ nhớ chỉ mục là O(n).

Hình dữ liệu sau khi tạo quầy mẫu:

_by_route có tuyến Hà Nội–Sa Pa với VX101 còn 4 chỗ, VX103 còn 0 chỗ, VX104 còn 12 chỗ; tuyến Hà Nội–Hải Phòng có VX102; tuyến Sa Pa–Hà Nội có VX105; tuyến Hà Nội–Ninh Bình có VX106.

_by_id trỏ VX101, VX102, VX103, VX104, VX105, VX106 tới bản ghi tương ứng. _order lưu sáu bản ghi theo đúng thứ tự VX101 đến VX106 để snapshot không đổi thứ tự.

Với workload có n chuyến trên n/10 tuyến, mỗi lần find chỉ xem khoảng 10 chuyến của tuyến được chọn. Mỗi lần book tra trực tiếp dict mã chuyến và không duyệt list chuyến.

## 6. So sánh 5 tiêu chí và lựa chọn

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | Tìm và giữ chỗ O(n); workload O(n²). Với 8.000 chuyến đo được 4052,6 ms. | Tìm O(k) theo tuyến, giữ chỗ trung bình O(1); workload theo dữ liệu phân tuyến gần O(n). Với 8.000 chuyến đo được 26,5 ms. |
| Bộ nhớ | O(n) cho list chuyến. | O(n) cho các bản ghi và chỉ mục; mỗi bản ghi được tham chiếu từ các cấu trúc chỉ mục. |
| Kết quả đo | Thời gian tăng khoảng 3,7 lần rồi 4,1 lần khi n gấp đôi. | Thời gian tăng khoảng 1,9 lần rồi 2,4 lần khi n gấp đôi. |
| Dễ đọc, dễ bảo trì | Cách duyệt list trực tiếp, ít cấu trúc nên dễ đọc; thao tác tìm kiếm đều quét lại dữ liệu. | Cần hiểu và giữ các chỉ mục đồng bộ; đổi lại tìm tuyến, giữ chỗ và snapshot có phần riêng rõ ràng. |
| Phù hợp bối cảnh | Không phù hợp khi có nhiều chuyến và nhiều lượt tìm/giữ chỗ. | Phù hợp hơn vì giữ chỗ tra mã trực tiếp, tìm chuyến chỉ xét tuyến tương ứng và đạt workload 100.000 chuyến trong giới hạn kiểm tra. |

Chọn SearchV2 cho quầy bán vé. Số đo ở 8.000 chuyến thấp hơn nhiều so với SearchV1, và bài kiểm tra 100.000 chuyến xác nhận workload xong trong 2 giây. Phần bộ nhớ tăng do các chỉ mục, nhưng đổi lại tránh quét toàn bộ chuyến khi giữ chỗ và chỉ quét các chuyến cùng tuyến khi tìm.
