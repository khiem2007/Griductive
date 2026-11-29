# Griductive Solver

Đồ án 2 môn Cơ sở Trí tuệ nhân tạo (CSC14003), xây dựng trò chơi Griductive bằng Python và Pygame. Hệ thống sử dụng logic mệnh đề, mã hóa CNF và thuật toán DPLL tự cài đặt để chứng minh trạng thái nhân vật từ các dữ kiện đã mở.

## Cài đặt và chạy

Yêu cầu Python **3.10 trở lên**. Thư viện giao diện được khai báo trong `requirements.txt` là `pygame-ce>=2.5,<3`, import bằng tên `pygame`.

Từ thư mục chứa `Report.pdf`, chạy các lệnh sau.

```powershell
cd Source
python -m pip install -r requirements.txt
python main.py
```

Trên Windows có nhiều Python, có thể thay `python` bằng `py -3.12` trong cả lệnh cài đặt và chạy. Mở trực tiếp một màn từ thư mục `Source/` bằng lệnh sau.

```powershell
python main.py puzzles/3x3_01_easy.json
```

Có thể chạy từ thư mục chứa báo cáo.

```powershell
python Source/main.py
python Source/main.py Source/puzzles/3x3_01_easy.json
```

Danh sách màn được tìm theo vị trí `main.py`. Đường dẫn JSON truyền trên dòng lệnh được tính theo thư mục làm việc hiện tại. Đặt đường dẫn trong dấu ngoặc kép nếu có khoảng trắng.

## Cách chơi và điều khiển

Bàn cờ có kích thước 3×3, 4×4 hoặc 5×5. Cột bắt đầu từ `A`, hàng bắt đầu từ `1` theo chiều từ trên xuống. Mỗi ô có tên nhân vật, nghề nghiệp, trạng thái `CRIMINAL` hoặc `INNOCENT` và một manh mối. Các thẻ đánh dấu `revealed=true` được mở từ đầu. Mọi manh mối đều đúng theo đáp án, kể cả manh mối của tội phạm.

1. Chọn tên màn và bấm **Chơi** hoặc nhấn `Enter`.
2. Bấm thẻ đã mở để xem manh mối và tô sáng các ô liên quan. Cuộn để đọc chi tiết dài, nhấn `Esc` để bỏ chọn.
3. Bấm thẻ úp và chọn **CRIMINAL** hoặc **INNOCENT**. Hệ thống kiểm chứng bằng tri thức công khai.
4. Kết luận được chứng minh sẽ mở thẻ cùng manh mối mới. Tiếp tục đến khi toàn bộ thẻ được mở.

| Phản hồi | Ý nghĩa |
| --- | --- |
| `ACCEPTED` | Kết luận được chứng minh và thẻ được mở |
| `NOT_PROVABLE` | Cả hai trạng thái vẫn có thể xảy ra |
| `CONTRADICTED` | Tri thức công khai chứng minh trạng thái ngược lại |
| `ALREADY_REVEALED` | Thẻ đã mở |
| `INCONSISTENT` | Tri thức công khai mâu thuẫn |
| `TIMEOUT` | Truy vấn vượt thời hạn suy luận |

| Điều khiển | Chức năng |
| --- | --- |
| Chọn màn | Quay về danh sách và quét lại thư mục puzzle |
| Chơi / Enter | Nạp màn đang chọn |
| Trang trước / Trang sau | Chuyển trang; hỗ trợ cuộn chuột, phím trái/phải và Page Up/Page Down |
| Tiếp tục ván | Quay về ván đang chơi từ danh sách màn |
| Restart | Khôi phục tập thẻ mở ban đầu của màn hiện tại |
| Hint | Chỉ ra một thẻ có trạng thái chứng minh được |
| Auto Solve / Dừng giải | Tự động suy luận từng bước hoặc dừng tiến trình |
| Xem trace | Xem các bước suy luận, giả định SAT và manh mối mới |
| Sáng / Tối | Chuyển giao diện sáng và tối |

Danh sách tự liệt kê các file `.json` trực tiếp trong `Source/puzzles/`, sắp xếp theo tên file và hiển thị tên bỏ phần mở rộng. Nội dung được kiểm tra khi nạp. File lỗi hoặc đã xóa sẽ được báo lỗi; ván đang chơi được giữ để tiếp tục.

Khi thư mục thiếu hoặc rỗng, giao diện hiển thị “Chưa có màn chơi. Hãy thêm file JSON vào thư mục puzzles/.” Thêm file và mở lại **Chọn màn** để cập nhật.

## Cấu trúc dự án

```text
Griductive/
├── Source/
│   ├── main.py
│   ├── README.md
│   ├── requirements.txt
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── regions.py
│   │   └── engine.py
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── avatars.py
│   │   └── trace.py
│   ├── solver/
│   │   ├── __init__.py
│   │   ├── dpll.py
│   │   ├── encoder.py
│   │   └── agent.py
│   └── puzzles/
│       ├── *.json
│       └── SOURCES.txt
└── Report.pdf
```

| Thành phần | Vai trò |
| --- | --- |
| `main.py` | Tham số dòng lệnh, khám phá tên màn và kết nối loader với GUI |
| `core/models.py` | Kiểu dữ liệu, enum, protocol, đọc và kiểm tra JSON |
| `core/regions.py` | Tọa độ, vùng, đánh giá ngữ nghĩa và mô tả manh mối |
| `core/engine.py` | Sở hữu puzzle đầy đủ và cập nhật trạng thái sau khi trọng tài chấp nhận kết luận |
| `gui/app.py` | Giao diện Pygame và các thao tác chơi |
| `gui/avatars.py` | Vẽ nhân vật |
| `gui/trace.py` | Thu thập truy vấn để hiển thị truy vết |
| `solver/encoder.py` | Mã hóa manh mối và tri thức công khai thành CNF |
| `solver/dpll.py` | Giải SAT, hỗ trợ giả định, deadline và thống kê |
| `solver/agent.py` | Phân loại, kiểm chứng, gợi ý, tự giải và kiểm tra nghiệm duy nhất |

## Định dạng puzzle JSON

Mỗi file UTF-8 chứa `size` và mảng `cells` có đúng `size × size` bản ghi, mỗi tọa độ xuất hiện một lần. Tham khảo bàn hoàn chỉnh tại [puzzles/3x3_01_easy.json](puzzles/3x3_01_easy.json).

Ví dụ sau là **một bản ghi ô** trong `cells`. Một bàn 3×3 cần đủ chín bản ghi từ `A1` đến `C3`.

```json
{
  "id": "A1",
  "name": "Abel",
  "job": "Astronaut",
  "status": "INNOCENT",
  "revealed": true,
  "clue": {
    "id": "clue_A1",
    "type": "FACT",
    "cell": "B1",
    "status": "CRIMINAL"
  }
}
```

Mỗi ô cần đủ `id`, `name`, `job`, `status`, `revealed`, `clue`. Tên/nghề là chuỗi có nội dung, `revealed` là Boolean và trạng thái thuộc `CRIMINAL` hoặc `INNOCENT`. Mỗi manh mối có `id` duy nhất trong bàn và trường `type`.

| Loại manh mối | Trường bổ sung | Ý nghĩa |
| --- | --- | --- |
| `FACT` | `cell`, `status` | Trạng thái một ô |
| `SAME` | `cells` gồm hai ô khác nhau | Cùng trạng thái |
| `DIFFERENT` | `cells` gồm hai ô khác nhau | Khác trạng thái |
| `EXACTLY` | `region`, `k` | Đúng `k` tội phạm trong vùng |
| `AT_LEAST` | `region`, `k` | Ít nhất `k` tội phạm trong vùng |
| `AT_MOST` | `region`, `k` | Nhiều nhất `k` tội phạm trong vùng |
| `PARITY` | `region`, `parity` | Số tội phạm chẵn (`EVEN`) hoặc lẻ (`ODD`) |
| `COMPARE` | `left`, `right`, `op` | So sánh số tội phạm hai vùng bằng `>`, `>=`, `=`, `<=`, `<` |

Với manh mối đếm, `k` là số nguyên từ `0` đến số ô trong vùng.

| Loại vùng | Ví dụ |
| --- | --- |
| Hàng | `{"type":"ROW","index":2}` |
| Cột | `{"type":"COL","col":"B"}` |
| Lân cận | `{"type":"NEIGHBORS","of":"B2"}` |
| Danh sách ô | `{"type":"EXPLICIT","cells":["A1","C3"]}` |
| Biên | `{"type":"BOUNDARY"}` |
| Giao vùng | `{"type":"INTERSECTION","of":[{"type":"ROW","index":2},{"type":"COL","col":"B"}]}` |

`NEIGHBORS` gồm các ô kề ngang, dọc và chéo, loại ô trung tâm. `EXPLICIT` chứa các tọa độ phân biệt. `INTERSECTION` nhận ít nhất hai vùng.

Để thêm màn, chuẩn bị đủ các ô, đáp án và manh mối đúng theo đáp án, chọn tập thẻ mở ban đầu rồi lưu vào `puzzles/`. Loader kiểm tra kích thước, tọa độ, kiểu dữ liệu, trường bắt buộc, ID trùng, vùng, giới hạn đếm và tính đúng của manh mối trên đáp án khai báo. Kiểm tra nghiệm duy nhất và khả năng giải không đoán được thực hiện riêng qua Agent. Nguồn các màn được ghi tại [puzzles/SOURCES.txt](puzzles/SOURCES.txt).

## Cơ chế suy luận

Mỗi nhân vật tương ứng một biến Boolean, giá trị `True` biểu thị `CRIMINAL`. Biến chính được đánh số theo thứ tự hàng. Biến phụ phục vụ mã hóa các ràng buộc đếm và mở rộng.

`PublicState` cung cấp kích thước bàn, tên/nghề và trạng thái/manh mối của các thẻ đã mở. Agent dùng dữ liệu này để xây dựng tri thức.

```text
KB = CNF(các manh mối đã mở) AND các unit clause của trạng thái đã biết
```

Agent gọi DPLL để thử hai giả định đối nhau cho mỗi ô chưa mở.

| KB cùng giả định CRIMINAL | KB cùng giả định INNOCENT | Phân loại |
| --- | --- | --- |
| SAT | UNSAT | `CRIMINAL` |
| UNSAT | SAT | `INNOCENT` |
| SAT | SAT | `UNKNOWN` |
| UNSAT | UNSAT | `INCONSISTENT` |

Agent chọn kết luận bắt buộc theo thứ tự hàng, gửi qua `GameEngine.submit_verdict()`, nhận trạng thái công khai mới và lặp lại. GUI gắn `LogicAgent` làm trọng tài khi mở màn.

DPLL thực hiện lan truyền đơn vị, phát hiện xung đột, chọn biến xác định, phân nhánh đệ quy và quay lui. Kết quả SAT chứa phép gán đầy đủ. Thống kê gồm decisions, propagations, backtracks và runtime.

Trace ghi số bước, ID manh mối công khai, giả định và kết quả truy vấn SAT, kết luận được chấp nhận cùng ID manh mối mới. Hàm `check_uniqueness()` tìm một mô hình, chặn phép gán trên các biến chính rồi kiểm tra mô hình thứ hai.

## Sử dụng bộ giải qua Python

Chạy đoạn mã sau trong thư mục `Source/`.

```python
from time import monotonic

from core.engine import GameEngine
from core.models import load_puzzle
from solver.agent import LogicAgent, check_uniqueness

puzzle = load_puzzle("puzzles/3x3_01_easy.json")
agent = LogicAgent(deadline=monotonic() + 30)
game = GameEngine(puzzle, referee=agent)
trace = agent.run(game)

print("Solved", game.is_solved())
print("Steps", len(trace))

uniqueness = check_uniqueness(
    puzzle.size,
    [cell.clue for cell in puzzle.cells],
    deadline=monotonic() + 30,
)
print("Uniqueness", uniqueness.status.value)
```

`deadline` là mốc tuyệt đối theo `time.monotonic()`. `build_kb(state)` trả CNF và thống kê biến/mệnh đề. `solve(clauses, num_vars, assumptions=(), deadline=None)` trả kết quả SAT/UNSAT hoặc timeout.

## Bộ dữ liệu và giới hạn

Thư mục `puzzles/` có **18 màn**, gồm 8 màn 3×3, 6 màn 4×4 và 4 màn 5×5. Agent giải được cả 18 màn từ tập thẻ mở ban đầu.

Khi chỉ xét toàn bộ manh mối, 16/18 màn có nghiệm duy nhất. Hai màn `4x4_04_medium.json` và `5x5_03_hard.json` cho kết quả `MULTIPLE`. Khi bổ sung trạng thái các thẻ mở sẵn, cả hai có nghiệm duy nhất. Các phép kiểm tra này thể hiện riêng tính duy nhất của tập manh mối và khả năng suy luận từ bàn ban đầu.

GUI đặt thời hạn suy luận một giây cho mỗi thao tác gửi kết luận, Hint hoặc bước Auto Solve. Mã hóa CNF diễn ra trước các lần kiểm tra deadline của DPLL, nên màn phức tạp có thể gây chờ hoặc trả `TIMEOUT`.

## Báo cáo và video

[Report.pdf](../Report.pdf) trình bày mô hình logic, dẫn xuất CNF, thuật toán, thực nghiệm và liên kết Google Drive của video demo.
