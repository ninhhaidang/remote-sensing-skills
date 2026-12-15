# remote-sensing-skills

[![Tests](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · [Bắt đầu](docs/guide.vi.md) · [Tham chiếu](docs/reference.md) · [Giới hạn](docs/limits.md) · [Phát triển](docs/development.md) · [Changelog](CHANGELOG.md)

## Đây là gì?

17 [Agent Skills](https://agentskills.io) hướng dẫn AI agent (Claude Code, Codex, Cursor, Gemini CLI, Copilot và các agent khác) làm một dự án nghiên cứu viễn thám theo quy trình của người làm nghiên cứu cẩn thận: nghiên cứu tài liệu, lập kế hoạch, chuẩn bị dữ liệu, chạy thí nghiệm, đánh giá, viết bài.

Nó không phải bộ công cụ xử lý ảnh. Việc xử lý vẫn do code của bạn và các công cụ quen thuộc (GDAL, SNAP, Earth Engine, PyTorch…) làm. Bộ skill này quản lý **cách làm**: kế hoạch nào đã chốt, mỗi lần chạy khác lần trước ở đâu, kết quả nào vượt được nhiễu, dữ liệu kiểm chứng có bị rò không, và con số nào được phép vào bài.

Agent tự làm việc nhanh, nên các lỗi nghiên cứu cũng đến nhanh: chọn metric sau khi xem kết quả, coi chênh lệch nằm trong nhiễu là "cải thiện", để dữ liệu kiểm chứng lẫn vào huấn luyện, tự gõ số vào bảng. Bộ skill chặn các lỗi đó bằng file và script, không bằng lời nhắc.

## Dành cho ai?

- Nghiên cứu sinh, học viên cao học và nhà nghiên cứu làm viễn thám (ảnh quang học, SAR, siêu phổ, nhiệt, LiDAR, UAV, InSAR…) và làm cùng một AI agent lập trình.
- Dự án có thí nghiệm lặp đi lặp lại, cần biết "đổi gì thì kết quả ra sao" và muốn kết quả tái lập được.
- Người làm bản đồ hoặc sản phẩm dữ liệu cần báo cáo độ chính xác và diện tích đúng chuẩn.

Không hợp nếu bạn chỉ cần xử lý một cảnh ảnh một lần.

## Có những skill nào?

Bạn không cần nhớ, cũng không có lệnh nào phải thuộc. Cứ nói điều muốn làm bằng lời của mình, theo thứ tự nào cũng được: agent tự chọn bước, làm, rồi chuyển sang bước kế. Nó chỉ hỏi bạn khi cần chốt một quyết định (khóa kế hoạch, sửa kế hoạch, mở tập test), bạn trả lời "đồng ý" là xong, và trước việc tốn kém (lần chạy dài, tải dữ liệu lớn, bản đồ toàn vùng).

| Bạn nói kiểu như | Điều xảy ra | Ghi vào |
|---|---|---|
| "Tôi muốn lập bản đồ lúa bằng Sentinel-1, người ta đã làm gì?" | Tài liệu, dữ liệu, phương pháp; 2–3 phương án, trích dẫn đã soát | `docs/research/` |
| "Tạo project ở đây" | Thư mục và hồ sơ. Chỉ hỏi tên, cảm biến và bài toán. Thư mục đã có code của bạn thì giữ nguyên cấu trúc và chạy chính script của bạn | `.rs/`, `AGENTS.md` |
| "Chạy thử nhanh một U-Net" | Chạy luôn. Khi chưa có kế hoạch, đó là *probe*: để tìm hiểu, không bao giờ được trích vào bài báo | `experiments/NNN-name/` |
| "Lập kế hoạch nghiêm túc đi" | Bản nháp đầy đủ: câu hỏi, giả thuyết, metric quyết định, các lần chạy có mã; chỗ nào agent tự chọn thì ghi *(proposed)* | `docs/protocol.md` |
| "Khóa đi" / "đồng ý" khi được hỏi | Bạn chốt kế hoạch. Sửa kế hoạch về sau hay mở tập test một lần cũng vậy. Gõ `/rs-lock plan`, `/rs-lock amend <lý do>`, `/rs-lock test` vẫn được | `.rs/state.yaml`, nhật ký |
| "Chuẩn bị dữ liệu" (trước hay sau kế hoạch đều được) | Ảnh, dữ liệu tham chiếu, chia calibration/validation/test. Tiền xử lý và xuất bản đồ có thể ghi lại thành lần chạy *process* | `data/`, `docs/data-card.md` |
| "Thử thêm SAR lên baseline" | Một lần chạy, một thay đổi, một verdict so với nhiễu. Các lần lặp baseline để ước nhiễu tự chạy nếu rẻ | thư mục thí nghiệm có README riêng, sổ cái, báo cáo |
| "Ghi lại là bỏ hướng learning rate" | Một mục nhật ký (quyết định, ngõ cụt, bài học…) | `journal/` |
| "Đang ở đâu rồi? Làm gì tiếp?" | Trạng thái và bước gợi ý, có nguồn; không sửa gì | — |
| "Soạn phần khu vực nghiên cứu và phương pháp" | Các phần không cần kết quả, lúc nào cũng được | `paper/` |
| "Viết phần kết quả" | Danh sách claim gắn với lần chạy trước, rồi văn bản, rồi tự rà soát | `paper/` |

Phía sau là 9 skill quy trình và 8 skill kiến thức (cảm biến, phương pháp, dữ liệu tham chiếu, chồng lớp ảnh, kiểm chứng, bản đồ, theo dõi, chẩn đoán) tự nạp khi cần. Danh sách ở [docs/reference.md](docs/reference.md). Agent nào cho gọi skill theo tên (như `/rs-exp` trong Claude Code) thì dùng được như phím tắt.

## Cách dùng

Cài đủ cả 17 skill cùng nhau (cần Python 3.8+; script chỉ dùng thư viện chuẩn). Trong Claude Code, cài dạng plugin, có thêm các hook bảo vệ:

```text
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

Ở agent khác có đọc Agent Skills, dùng [skills CLI](https://github.com/vercel-labs/skills) (nó hỏi cài cho agent nào), hoặc chép mọi thư mục trong `skills/` vào thư mục skills của agent:

```text
npx skills add ninhhaidang/remote-sensing-skills
```

Hướng dẫn từng bước cho từng agent: [docs/guide.vi.md](docs/guide.vi.md).

Rồi mở agent trong thư mục dự án và nói chuyện. Mỗi phiên mở đầu bằng vài dòng trạng thái và một bước gợi ý. Có hai cách bắt đầu:

- **Khám phá trước.** Tạo project và thử ngay. Mọi lần chạy đều được ghi lại, nhưng chạy trước khi có kế hoạch là probe và không bao giờ được tính làm bằng chứng.
- **Lập kế hoạch trước.** Agent soạn kế hoạch rồi hỏi có khóa không; bạn trả lời "đồng ý". Sau đó agent chuẩn bị dữ liệu (nếu chưa có), chạy baseline và các lần chạy có mã. Chỉ những lần này đi vào bài báo.

Phần lớn dự án làm một chút cách thứ nhất rồi chuyển sang cách thứ hai. Mọi thứ agent viết ra đều để người đọc: kế hoạch và data card mở đầu bằng tóm tắt ngắn bằng lời thường, mỗi thư mục thí nghiệm có README nói đã đổi gì, vì sao và kết quả ra sao, `experiments/REPORT.md` mở đầu bằng mục *In short*, và tài liệu viết bằng ngôn ngữ của bạn (`language` trong `.rs/config.yaml`). Probe nào hứa hẹn thì chạy lại theo kế hoạch rồi mới được đưa vào claim. Sau khi nâng cấp, script trong project được làm mới ở phiên kế tiếp (trong Claude Code thì tự động; ở agent khác, agent chạy lệnh mà dòng trạng thái in ra).

### Một phiên làm việc trông như thế nào

Các con số dưới đây lấy từ dữ liệu giả của bộ test (mô hình giả, điểm giả lập).

```text
> đang ở đâu rồi?

  Kế hoạch đã khóa, dữ liệu sẵn sàng, baseline xong với mIoU 0.6993. Nhiễu ước từ 3 lần lặp.
  Tiếp theo: thử đầu vào SAR (H2). Làm luôn nhé?

> ừ, thử thêm learning rate cao hơn một chút

  Thêm SAR nâng mIoU lên 0.7307 (+0.031 so với baseline), vượt ngưỡng nhiễu [better].
  Learning rate cao hơn cho 0.6989: chưa đo được tác động [within-noise].
```

"Chưa đo được tác động" không phải cải thiện, kể cả khi con số tăng. Ngưỡng nhiễu lấy từ ba lần lặp của baseline:

```text
Noise floor for miou: 0.0012 (2 × std of a difference between two runs, from 3 repeat run(s)).
```

## Những gì bộ skill bảo đảm

| Rủi ro | Cách xử lý |
|---|---|
| Đổi câu hỏi hoặc metric sau khi có kết quả | Kế hoạch và metric chính được khóa khi bạn xác nhận; chỉ xác nhận của bạn mới sửa được, lý do ghi vào nhật ký. Với plugin Claude Code, chỉ tin nhắn của chính bạn mới cấp quyền, nên agent không tự khóa, mở khóa hay mở tập test được; ở agent khác, agent ghi lại nguyên văn lời đồng ý của bạn vào nhật ký |
| Không biết thay đổi nào gây ra kết quả | Mỗi lần chạy có lần chạy cha và chỉ đổi một tham số |
| Lần chạy khám phá bị coi là kết quả | Chạy không có mã kế hoạch là probe; không bao giờ vào danh sách claim |
| Nhiễu bị coi là cải thiện | Sổ cái so với ngưỡng nhiễu: `better`, `worse` hoặc `within-noise` |
| Agent tự gõ hoặc làm tròn số | Số chỉ chép từ đầu ra script; `metrics.json` của lần chạy đã xong mà bị sửa sẽ bị phát hiện, và trong Claude Code hook chặn luôn việc sửa |
| Rò rỉ giữa huấn luyện, kiểm chứng, test | Chia theo khối không gian hoặc thời gian; tập test mở một lần, do bạn duyệt |
| Metric mô hình bị coi là độ chính xác bản đồ | Đánh giá bản đồ bằng mẫu xác suất và ước lượng diện tích (Olofsson và cs. 2014) |
| Mất lý do và các hướng đã thử | Nhật ký chỉ ghi thêm, có chỉ mục câu hỏi mở, quyết định, ngõ cụt |
| Trích dẫn không tồn tại | Chỉ trích nguồn đã mở, soát từng nguồn qua CrossRef |

Đây là rào chống nhầm lẫn, không phải cơ chế bảo mật. Trong Claude Code, hook còn chặn sửa trực tiếp file bằng chứng và tự ghi lời đồng ý của bạn; ở agent khác, agent theo cùng quy tắc trong `AGENTS.md` của dự án, còn script phát hiện những gì có thể sau khi việc đã xảy ra. Chi tiết: [docs/reference.md](docs/reference.md), [docs/limits.md](docs/limits.md).

## Trạng thái (v0.8.1)

Script và hook có 50 bài test tự động; CI chạy trên Python 3.9 và 3.13. Bộ skill đã được dùng trên nhiều dự án viễn thám thật, với Claude Code và các agent khác (Antigravity, Codex, Hermes Agent, OpenClaw, OpenBot…). Một số hành vi của Claude Code chưa được xác nhận. Nội dung các gói kiến thức phần lớn là kiến thức chung; mỗi gói ghi rõ điều đã được đối chiếu với nguồn ở mục *Review status*. Đọc [docs/limits.md](docs/limits.md) trước khi dựa vào bộ skill cho một bài báo.

## Trích dẫn và giấy phép

Trích dẫn theo [CITATION.cff](CITATION.cff). Phát hành theo [giấy phép MIT](LICENSE).
