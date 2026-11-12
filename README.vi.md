# remote-sensing-skills

[![Tests](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · [Tham chiếu](docs/reference.md) · [Giới hạn](docs/limits.md) · [Phát triển](docs/development.md) · [Changelog](CHANGELOG.md)

## Đây là gì?

Một plugin cho [Claude Code](https://claude.com/claude-code) gồm 16 skill, hướng dẫn agent làm một dự án nghiên cứu viễn thám theo quy trình của người làm nghiên cứu cẩn thận: nghiên cứu tài liệu, lập kế hoạch, chuẩn bị dữ liệu, chạy thí nghiệm, đánh giá, viết bài.

Nó không phải bộ công cụ xử lý ảnh. Việc xử lý vẫn do code của bạn và các công cụ quen thuộc (GDAL, SNAP, Earth Engine, PyTorch…) làm. Bộ skill này quản lý **cách làm**: kế hoạch nào đã chốt, mỗi lần chạy khác lần trước ở đâu, kết quả nào vượt được nhiễu, dữ liệu kiểm chứng có bị rò không, và con số nào được phép vào bài.

Agent tự làm việc nhanh, nên các lỗi nghiên cứu cũng đến nhanh: chọn metric sau khi xem kết quả, coi chênh lệch nằm trong nhiễu là "cải thiện", để dữ liệu kiểm chứng lẫn vào huấn luyện, tự gõ số vào bảng. Bộ skill chặn các lỗi đó bằng file và script, không bằng lời nhắc.

## Dành cho ai?

- Nghiên cứu sinh, học viên cao học và nhà nghiên cứu làm viễn thám (ảnh quang học, SAR, siêu phổ, nhiệt, LiDAR, UAV, InSAR…) và dùng Claude Code để làm cùng.
- Dự án có thí nghiệm lặp đi lặp lại, cần biết "đổi gì thì kết quả ra sao" và muốn kết quả tái lập được.
- Người làm bản đồ hoặc sản phẩm dữ liệu cần báo cáo độ chính xác và diện tích đúng chuẩn.

Không hợp nếu bạn chỉ cần xử lý một cảnh ảnh một lần, hoặc không dùng Claude Code.

## Có những skill nào?

**Tám skill quy trình**: mỗi skill là một bước, ghi ra file, và dừng nếu bước trước chưa xong.

| Skill | Làm gì | Ghi ra |
|---|---|---|
| `rs-research` | Từ ý tưởng, tìm tài liệu, dữ liệu, phương pháp; đề xuất 2–3 phương án; soát trích dẫn qua CrossRef | `docs/research/` |
| `rs-setup` | Tạo project: khung thư mục, hồ sơ dự án, script | `.rs/`, `CLAUDE.md` |
| `rs-plan` | Viết và khóa kế hoạch: câu hỏi, giả thuyết, metric chính, các lần chạy có mã (B1, H1, A1) | `docs/protocol.md` |
| `rs-data` | Chuẩn bị dữ liệu ảnh và dữ liệu tham chiếu, chia hiệu chỉnh/kiểm chứng/test | `data/manifest.json`, `data/split.json`, `docs/data-card.md` |
| `rs-exp` | Chạy một thí nghiệm: một lần chạy, một thay đổi, một kết luận so với nhiễu | `experiments/NNN-tên/`, sổ cái, báo cáo |
| `rs-log` | Ghi nhật ký (ghi chú, quyết định, ngõ cụt, bài học) và tổng kết định kỳ | `journal/` |
| `rs-ask` | Trả lời "đang ở đâu, kết quả nào tốt nhất, làm gì tiếp" có dẫn nguồn; không sửa gì | không ghi |
| `rs-write` | Dựng danh sách luận điểm từ sổ cái, rồi mới viết bài; tự phản biện | `paper/claims.md`, `paper/review.md` |

**Tám skill kiến thức**: agent tự nạp khi cần, bạn không phải gọi.

| Skill | Giữ kiến thức về |
|---|---|
| `rs-sensor` | 10 loại dữ liệu: SAR, đa phổ, siêu phổ, nhiệt, LiDAR, UAV, DEM, vi sóng thụ động, đo cao, khí quyển. Sản phẩm, chuỗi tiền xử lý, bẫy thường gặp |
| `rs-method` | 10 họ phương pháp: deep learning, mô hình nền, ML cổ điển, chỉ số và phân ngưỡng, mô hình vật lý, chuỗi thời gian, phát hiện thay đổi, phát hiện đối tượng, InSAR, khôi phục ảnh. Baseline, tham số đáng quét, lỗi thường gặp |
| `rs-ref` | Dữ liệu tham chiếu: đo thực địa, nhãn, bản đồ có sẵn, thiết kế lấy mẫu |
| `rs-stack` | Đăng ký ảnh, lưới chung, resample theo loại dữ liệu, ghép đa nguồn, đa thời gian |
| `rs-valid` | Chia dữ liệu độc lập, chọn metric, độ chính xác bản đồ và ước lượng diện tích |
| `rs-map` | Tạo bản đồ trên vùng lớn: cắt ô, ghép, định dạng, siêu dữ liệu |
| `rs-track` | Cách tính sổ cái, ngưỡng nhiễu và verdict, cách trình bày so sánh |
| `rs-diag` | Danh sách kiểm tra khi kết quả bất thường, làm trước khi sửa |

Gói cảm biến và gói phương pháp chỉ được nạp khi có tên trong hồ sơ dự án, nên agent không đọc thừa.

## Quy trình sử dụng

Cài đặt (cần Claude Code và Python 3.8+; script chỉ dùng thư viện chuẩn):

```text
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

Rồi trong thư mục dự án, đi theo thứ tự:

```text
rs-research ─► rs-setup ─► rs-plan ─► rs-data ─► ┌─ rs-exp ◄──► rs-diag ─┐ ─► rs-write
 (phương án)   (project)   (khóa      (dữ liệu)   └────── vòng lặp ───────┘     (bài báo)
                            kế hoạch)
```

| Bước | Lệnh | Bạn nhận được | Điều kiện sang bước sau |
|---|---|---|---|
| 1 | `/rs-research <ý tưởng>` | Ghi chú có trích dẫn, 2–3 phương án (có thể bỏ qua) | |
| 2 | `/rs-setup` | Khung project và hồ sơ `.rs/config.yaml` | Hồ sơ hợp lệ |
| 3 | `/rs-plan` | `docs/protocol.md` có mã kế hoạch | Bạn duyệt, kế hoạch được khóa |
| 4 | `/rs-data` | Dữ liệu, manifest, cách chia, data card | Đủ file cho thí nghiệm |
| 5 | `/rs-exp baseline B1` | Lần chạy gốc, sổ cái | Có metric kiểm chứng |
| 6 | `/rs-exp <thay đổi>`, lặp lại | Mỗi lần: một thay đổi, một verdict | |
| 7 | `/rs-write` | `paper/claims.md`, rồi bản thảo | Tập test đã mở đúng một lần |

Mọi phiên làm việc bắt đầu bằng `/rs-ask`. Giữa chừng, dùng `/rs-log` để ghi lại quyết định và lý do; sau 5–10 lần chạy nó nhắc bạn tổng kết.

### Vòng thí nghiệm trông như thế nào

Ví dụ dưới đây lấy từ dữ liệu giả của bộ test (mô hình giả, điểm tổng hợp), chỉ để cho thấy công cụ in ra gì.

```text
> /rs-exp thử thêm đầu vào SAR lên trên baseline

  Created 004-sar (single, H2) from 000-base: data.use_sar: false → true.
  Finished 004-sar: done; miou 0.7307 (Δ +0.03133 vs 000, better)

> /rs-exp và tăng learning rate một chút

  Finished 005-lr: done; miou 0.6989 (Δ -0.00041 vs 000, within-noise)
```

`within-noise` nghĩa là "chưa đo được tác động", không phải cải thiện. Ngưỡng nhiễu lấy từ ba lần lặp của baseline:

```text
Noise floor for miou: 0.0012 (2 × std of a difference between two runs, from 3 repeat run(s)).
```

## Những gì bộ skill ép buộc

| Rủi ro | Cách xử lý |
|---|---|
| Đổi câu hỏi hoặc metric sau khi có kết quả | Kế hoạch và metric chính bị khóa; muốn đổi phải mở khóa kèm lý do, ghi vào nhật ký |
| Không biết thay đổi nào gây ra kết quả | Mỗi lần chạy có lần chạy cha và chỉ đổi một tham số |
| Nhiễu bị coi là cải thiện | Sổ cái so với ngưỡng nhiễu: `better`, `worse` hoặc `within-noise` |
| Agent tự gõ hoặc làm tròn số | Hook chặn sửa `metrics.json`, sổ cái, báo cáo; số chỉ chép từ đầu ra script |
| Rò rỉ giữa huấn luyện, kiểm chứng, test | Chia theo khối không gian hoặc thời gian; tập test mở một lần, do bạn duyệt |
| Metric mô hình bị coi là độ chính xác bản đồ | Đánh giá bản đồ bằng mẫu xác suất và ước lượng diện tích (Olofsson và cs. 2014) |
| Mất lý do và các hướng đã thử | Nhật ký chỉ ghi thêm, có chỉ mục câu hỏi mở, quyết định, ngõ cụt |
| Trích dẫn không tồn tại | Chỉ trích nguồn đã mở, soát từng nguồn qua CrossRef |

Hook chặn là rào chống nhầm lẫn, không phải cơ chế bảo mật. Chi tiết: [docs/reference.md](docs/reference.md).

## Trạng thái (v0.5.0)

Script và hook có 35 bài test tự động; CI chạy trên Python 3.9 và 3.13. **Chưa skill nào được dùng với agent trên một dự án thật**, và một số hành vi của Claude Code chưa được xác nhận. Nội dung các gói kiến thức phần lớn là kiến thức chung; mỗi gói ghi rõ điều đã được đối chiếu với nguồn ở mục *Review status*. Đọc [docs/limits.md](docs/limits.md) trước khi dựa vào bộ skill cho một bài báo.

## Trích dẫn và giấy phép

Trích dẫn theo [CITATION.cff](CITATION.cff). Phát hành theo [giấy phép MIT](LICENSE).
