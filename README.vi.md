# Định lý về biên tự chủ

[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

**Kim Phuc Tran** · GEMTEX, ENSAIT, Université de Lille  
[Human-Centered Learning Mechanics](https://arxiv.org/abs/2605.22940) · [Phần mềm HCLM](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE)

Một xe tự lái đang chờ ở giao lộ bị khuất tầm nhìn. Để nhìn thấy đoạn đường phía trước, xe có thể phải tiến đến vị trí rủi ro hơn. Góc nhìn mới giúp cải thiện quyết định đến mức nào và ai tính đến rủi ro khi di chuyển để quan sát?

![Một tòa nhà che khuất dòng xe cắt ngang. Trong bố trí mô phỏng thứ hai, dịch chuyển điểm quan sát giúp tăng tầm nhìn từ 10 lên 39 mét.](figures/sight.png)

*Một trong bốn cấu hình tầm nhìn mô phỏng. Đường nâu biểu thị tầm nhìn ban đầu, đường xanh lá biểu thị tầm nhìn lần hai. Các khoảng cách chỉ áp dụng cho ví dụ hình học này.*

## Ý nghĩa đối với các hệ thống AI

Tác nhân tự chọn đối tượng quan sát có thể làm thay đổi phân phối dữ liệu thu được. Mô hình nhận thức đã hiệu chuẩn trên tập kiểm thử đại diện vẫn có thể ước lượng sai tỷ lệ lỗi trên các trường hợp được chọn để quan sát lần hai. Vấn đề này xuất hiện ở xe tự lái, robot kiểm tra và hệ thống học tự chọn thí nghiệm.

Với AI có thể yêu cầu đo thêm, cần ghi lại từng lần quyết định hành động, thu thập bằng chứng hoặc chờ. Vẫn phải tính chi phí đo dù sau đó tác nhân từ bỏ hành động. Nhật ký chỉ ghi các thao tác hoàn tất sẽ làm mất thông tin này.

Mô hình gộp quan sát từ nhiều góc đường ước tính chi phí 0.0500 cho cả hai giao lộ mô phỏng. Chi phí thực của các lượt quan sát đã chọn lần lượt là 0.00951 và 0.12554. Ước tính gộp có thể cao gấp 5.26 lần hoặc thấp hơn 2.51 lần. Đơn vị tính là chi phí của một quyết định hành động sai. Mô hình tĩnh này không có va chạm.

## Cận sai số trung bình bảo đảm được điều gì?

Xét tập hữu hạn tín hiệu ban đầu. Khi không có xung đột, xác suất nhận tín hiệu thuận lợi trong từng tầng ít nhất bằng a. Với tín hiệu báo đường trống sai, ta chỉ biết cận trên u của xác suất trung bình. Ký hiệu d và j là các xác suất hành động ngay và đo thêm theo từng tín hiệu ban đầu. P và Q là phân phối trong hai trạng thái. Quy hoạch tuyến tính sau cho nghiệm tối ưu trong trường hợp xấu nhất.

    tối đa hóa   P·d + a P·j
    với          Q·d + k Q·j + u max(j) ≤ eta
                 P·j ≤ b0, Q·j ≤ b1
                 d ≥ 0, j ≥ 0, d + j ≤ 1

Số hạng cực đại có thể tính dư chi phí của một chính sách cụ thể. Giá trị tối ưu vẫn chính xác vì bộ điều khiển có thể chặn xác suất yêu cầu đo và thay phần vượt ngưỡng bằng quyết định trực tiếp ngẫu nhiên hóa. Điều này đòi hỏi được phép ngẫu nhiên hóa và phép đo không làm thay đổi trạng thái mục tiêu. [Phép kiểm tra độc lập](robust.py) liệt kê các đỉnh của kênh trên ví dụ nhỏ và giữ mọi lựa chọn sau khi đo. Trên 104 bài toán, chênh lệch lớn nhất giữa hai giá trị tối ưu dưới 3 × 10⁻¹⁴.

## Khi hai lần quan sát phụ thuộc nhau

Giữ cố định chính sách đã khớp, đánh giá trên các cặp gốc rồi hoán vị phép đo thứ hai trong từng trạng thái và đánh giá lại. Tích hai phân phối biên thực nghiệm cho trung bình chính xác trên các hoán vị.

![Chi phí trên các cặp hồ sơ hóa học và ảnh chữ số viết tay với hai hạn mức thu thập.](figures/observations.png)

Với giới hạn chi phí 0.05, quy tắc gộp trên hồ sơ hóa học có chi phí 0.0509 khi hoán vị và 0.1066 trên các cặp quan sát. Với ảnh chữ số, hai mức tương ứng là 0.0491 và 0.0447. Vòng tròn biểu thị trung bình và các thanh biểu thị khoảng biến thiên qua 20 lần chia dữ liệu thành năm phần. Dữ liệu là số đo thực. Thứ tự quan sát, cách che dữ liệu và ngân sách do thí nghiệm quy định. Cả hai tác vụ đều không đo an toàn giao thông thực tế.

## AI công nghiệp và quyền thực hiện kiểm tra

| Hệ thống | Bằng chứng chỉ có sau hành động | Nội dung cần ghi nhận |
| --- | --- | --- |
| Robot di động trong kho | Góc nhìn vào lối đi bị kệ hàng che khuất | Lần đi vào vùng rủi ro, kể cả khi hủy thao tác |
| Trạm kiểm tra bằng robot | Bề mặt bị che khuất chỉ lộ ra khi gắp lại | Hư hỏng hoặc lệch vị trí khi kiểm tra |
| Giám sát tình trạng | Đặc trưng rung khi áp tải chẩn đoán | Tần suất áp tải lên máy đã xuống cấp |

Đây là các ứng dụng đề xuất. Thí nghiệm giao lộ mô phỏng khả năng quan sát đường. Người vận hành cần xác định trạng thái được bảo vệ, hành động cho phép và phép đo tham chiếu độc lập. Nếu an toàn vật lý phụ thuộc vào khóa liên động chuyển động bằng phần cứng, yêu cầu này vẫn phải được bảo đảm riêng.

## Định lý về biên tự chủ với phép đo bổ sung nhị phân

R(s) là xác suất hành động cao nhất khi không có xung đột với điều kiện xác suất hành động khi có xung đột không vượt s. Xác suất nhận quan sát thứ hai thuận lợi lần lượt là a và c ở hai trạng thái này. Chi phí bổ sung khi đo trong trạng thái xung đột bằng k. Với hạn mức đo t ở trạng thái 1, khối xác suất hành động ngay trên biên tương ứng là x = eta − (c + k)t.

    V = max theo t khả thi của R(x) + a × min{ b0, R(x+t) − R(x) }

Công thức áp dụng khi a > c + k và tỷ lệ lỗi của quan sát thứ hai không đổi trong từng trạng thái. Khi a ≤ c + k, giá trị tối ưu là R(eta). Nếu chất lượng phụ thuộc tín hiệu ban đầu, dùng quy hoạch tuyến tính có điều kiện trong [frontier.py](frontier.py). [Thí nghiệm giao lộ](intersection.py) minh họa vì sao cần phân biệt hai trường hợp.

![Đường ROC ban đầu và các vùng hành động ngay, đo thêm và chờ.](figures/prefix.png)

*Độ dốc của đường ROC cho biết mức tăng xác suất trong trạng thái không xung đột trên mỗi đơn vị xác suất tăng thêm trong trạng thái có xung đột. Phép đo hoàn hảo có thể tạo đủ căn cứ để hành động trong khoảng giữa.*

## Thứ hạng cảm biến có thể đảo chiều hai lần

Cả hai thiết bị có khoảng cách biến phân toàn phần 0.40. Với trần hành động sai 0.05 và trần đo khi không xung đột 0.50, khi phép đo có nhiễu, A chỉ tốt hơn B nếu trần đo khi có xung đột nằm giữa 19/128 và 19/72. So sánh riêng hai mức 0.10 và 0.30 sẽ bỏ sót cả khoảng này.

![Hai lần đảo thứ hạng với quan sát bổ sung hoàn hảo và không hoàn hảo.](figures/crossings.png)

*Vùng tô màu có lợi cho A. Trong thí nghiệm có nhiễu, xác suất nhận tín hiệu thuận lợi là 0.9 và 0.1 ở hai trạng thái.*

![Chênh lệch xác suất hành động có ích đạt được theo hai ngân sách đo có điều kiện trong ba thí nghiệm.](figures/regions.png)

*Mỗi ô thay đổi cả hai mức trần. Đường đứt nét đánh dấu lát cắt vừa xét. Mức phơi nhiễm cho phép có thể làm thay đổi lựa chọn thiết bị.*

Trong [học biểu diễn](https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE), cần đánh giá bản cập nhật mô hình tại các điểm vận hành được phép. [Kiểm toán có nhãn](audit.py) so sánh cách dùng trực tiếp tần suất thực nghiệm với biên tin cậy đồng thời. Mẫu nhỏ có thể khiến các biên này làm mất nhiều quyết định có ích.

## So sánh trực tiếp với các nghiên cứu gần đây

[Hua và cộng sự](https://arxiv.org/abs/2507.15886) kết hợp chi phí giám sát và can thiệp. Với một bước giám sát tùy chọn, mô hình thu lại ràng buộc tổng thể chuẩn hóa của họ khi hai trần có điều kiện bằng một. Với phí 0.02 và giới hạn chung 0.05, A tốt hơn (0.6375 so với 0.5961). Thêm trần đo 0.50 và 0.30 khiến B tốt hơn (0.5552 so với 0.5400).

[Rava và Gang](https://arxiv.org/abs/2610.04233) tối ưu hai ngưỡng tỷ số hợp lý với một vùng chưa quyết định. Nếu chuyển các trường hợp này sang phép thử có nhiễu, với sai số có chọn lọc r và tỷ lệ chưa quyết định j trong trạng thái xung đột, tổng chi phí là (1−j)r + (c+k)j.

[Calibrate-Then-Delegate](https://arxiv.org/abs/2604.14251) gợi ý điểm định tuyến dựa trên thay đổi xác suất của lớp đúng. [Bingham](https://arxiv.org/abs/2610.21919) nghiên cứu độ lợi thông tin và chi phí thu thập. Chúng tôi đánh giá các thứ hạng tương ứng trên tổng thể cùng thứ hạng theo độ bất định qua 200 thí nghiệm mô phỏng ghép cặp với bốn cấu hình. Mỗi cách xếp hạng dùng ngưỡng khả thi tốt nhất, ngẫu nhiên hóa tại biên và quyết định trực tiếp tối ưu. Nghiệm chính xác hai ngưỡng dùng cùng phân phối và chi phí.

![Hành động có ích khi xếp theo giá trị, giá, một biên phân số tự do và nghiệm tối ưu chính xác.](figures/comparison.png)

Đường chấm biểu thị trung bình khi chỉ hành động trực tiếp. Với tỷ lệ xung đột 5% và kênh đối xứng, đặt lại tâm xếp hạng theo giá quyết định trực tiếp thu hẹp 85.8% khoảng cách trung bình tới tối ưu. Giá trị, độ bất định và thông tin cho cùng thứ tự. Một đầu mút phân số đạt 0.5920. Hai đầu mút đạt 0.6095, bằng quy hoạch tuyến tính không hạn chế. [Bảng đầy đủ](comparison_summary.csv) so sánh quyết định khi biết phân phối. So sánh này không gồm huấn luyện và hiệu chuẩn các mô hình trích dẫn.

## Kiểm toán cảm biến có tham số ước lượng

[Hiệu chuẩn đồng thời](joint_audit.py) dùng dải tin cậy đồng thời cho các ngưỡng điểm và cận nhị thức chính xác cho phép đo nhị phân đồng nhất. Vẫn có thể chỉ dùng quyết định trực tiếp. Với 10,000 điểm và 1,000 phép đo hiệu chuẩn mỗi trạng thái, phí đo bằng không và mức tin cậy danh nghĩa 95%, cách thay trực tiếp ước lượng vượt giới hạn tổng thể trong 238 trên 500 lần kiểm toán Gaussian. Phương pháp đồng thời không vượt lần nào trong 500 lần, với xác suất hành động có ích trung bình 0.5064. Trong 21 lần kiểm toán, ít nhất một khoảng trên lưới không chứa giá trị tổng thể. Thí nghiệm đòi hỏi mẫu đại diện và mô hình kênh đúng.

## Tái lập kết quả

Chạy tại thư mục này trong bản sao có quyền ghi bằng Python 3.12. Khi tạo lại hình, cần quyền ghi ở thư mục cha.

    python -m pip install -r requirements.txt
    python verify.py
    python audit.py
    python intersection.py
    python figures.py
    python compare.py
    python robust.py
    python joint_audit.py
    python paired.py
    python observations.py
    python -m unittest -v

Các tập lệnh tạo sáu PDF ở thư mục cha và sáu PNG trong figures/. Không cần tải dữ liệu. Hai ví dụ thực nghiệm dùng dữ liệu đi kèm scikit-learn, các ví dụ khác tạo dữ liệu mô phỏng. Nhãn ẩn cố định, đường quan sát tĩnh và sai số giả định. Mô hình không xác định xe có nên di chuyển trên đường thật hay không. Ngân sách và khoảng cách không quy định cách lái xe.

## Nguồn dữ liệu

- S. Aeberhard and M. Forina (1992), [Wine](https://doi.org/10.24432/C5PC7J), UCI Machine Learning Repository. Tập lệnh chia khoảng tổng phenol và đặt ngưỡng flavonoid cho 178 hồ sơ.
- E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository. Tập lệnh chia 1,797 ảnh chữ số thành nửa trái và nửa phải, rồi huấn luyện bộ phân loại chẵn lẻ.
- Cả hai nguồn dùng [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kho chứa bảng tổng hợp, dữ liệu quan sát lấy từ scikit-learn.

## Mã và kết quả

- robust.py giải bài toán cận gộp, kiểm tra bằng liệt kê đỉnh và tạo robust.csv.
- joint_audit.py tạo joint_audit.csv cho cả hai mức phí và bốn thiết kế hiệu chuẩn.
- paired.py tạo paired.csv và digits.csv. observations.py vẽ trung bình, khoảng biến thiên và trung bình hoán vị trong từng trạng thái.

- compare.py tạo comparison_summary.csv và ranking.csv từ thí nghiệm ghép cặp sáu kết quả. Kho đã có tóm tắt và hình. Nhật ký chi tiết được tạo lại cục bộ.
- frontier.py tối ưu các tiền tố theo tỷ số hợp lý, có mô hình thưa HiGHS độc lập và tìm kiếm vô hướng dạng vectơ cho đồ thị và thí nghiệm liên tục. solve trả về giá trị, khối xác suất hành động ngay ở trạng thái 1 và khối xác suất đo ở trạng thái 1. lp trả về hành động có ích, khối xác suất đo ở trạng thái 0 và 1 và hành động sai trước khi cộng phí.
- verify.py tạo lại results.csv, gaussian.csv, comparison.csv và timing.csv, so sánh 900 nghiệm tối ưu trong ba họ, kiểm tra điểm đầu cuối, phân phối suy biến và hai lần đảo chiều. Bảng cảm biến có bảy cặp ngân sách. Thời gian chạy tùy máy. run.txt ghi kiểm tra số.
- audit.py tạo audit.csv, so sánh hai chính sách qua 500 lần lặp mỗi cỡ mẫu với cùng mẫu có nhãn và lưới ngưỡng định trước. Phân phối sinh đã biết dùng để kiểm tra tính khả thi sau khi chọn ngưỡng. audit.txt ghi tóm tắt.
- intersection.py tạo intersection.csv và sight.pdf. Hai bố trí có cùng phân phối quan sát ban đầu. Quan sát thứ hai phụ thuộc góc đường nên tỷ lệ lỗi gộp có thể tính sai chi phí sau lựa chọn. I và II chỉ hai tổng thể khác nhau, không phải trạng thái giao thông ẩn.
- figures.py tạo prefix.pdf, crossings.pdf và regions.pdf. Thang màu giới hạn ở ±0.12. Trong comparison.csv, 0, 1 và 2 tương ứng phép đo hoàn hảo, có nhiễu và có nhiễu kèm phí. Tín hiệu thuận lợi trong mọi tập lệnh đều báo không có xung đột.
