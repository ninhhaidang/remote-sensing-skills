# remote-sensing-skills

**Bộ skill cho Claude Code giúp một dự án nghiên cứu viễn thám làm việc trung thực, từ ý tưởng tới bài báo.**

[![Tests](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · [Tài liệu tham chiếu](docs/reference.md) · [Giới hạn](docs/limits.md) · [Phát triển](docs/development.md) · [Changelog](CHANGELOG.md)

Tài liệu chi tiết trong `docs/` viết bằng tiếng Anh.

Agent chạy thí nghiệm nhanh hơn bạn đọc kịp, và đó là rủi ro: nó chọn metric sau khi xem kết quả, gọi một chênh lệch nằm trong nhiễu là "cải thiện", để dữ liệu kiểm chứng rò vào huấn luyện, hoặc tự gõ số vào bảng. Các skill này buộc agent làm việc như một nhà nghiên cứu cẩn thận, bằng file và script chứ không bằng lời nhắc.

## Một phiên làm việc trông như thế nào

Bạn lập kế hoạch một lần rồi khóa lại. Sau đó mỗi thay đổi là một lần chạy, và sổ cái cho biết nó có vượt nhiễu hay không.

```text
> /rs-exp thử thêm đầu vào SAR lên trên baseline

  Created 004-sar (single, H2) from 000-base: data.use_sar: false → true.
  Why: SAR should help under cloud
  Finished 004-sar: done; miou 0.7307 (Δ +0.03133 vs 000, better)

> /rs-exp và tăng learning rate một chút

  Finished 005-lr: done; miou 0.6989 (Δ -0.00041 vs 000, within-noise)
```

Agent báo `within-noise` là "chưa đo được tác động", không phải một cải thiện. Ngưỡng nhiễu lấy từ ba lần lặp của baseline, và `REPORT.md` ghi rõ điều đó:

```text
Noise floor for miou: 0.0012 (2 × std of a difference between two runs, from 3 repeat run(s)).
```

Agent không tự ghi số được; hook chặn lại:

```text
Blocked by remote-sensing-skills guard:
- experiments/004-sar/metrics.json: run.json and metrics files are written by scripts only
  (rs_run.py and the project's evaluate script). Numbers must come from scripts, not from the agent.
```

Agent cũng không đổi hai thứ cùng lúc mà không khai báo:

```text
error: a single run changes exactly one parameter (got 2). Use --kind bundle with --why for several changes
```

Và mỗi phiên mới bắt đầu từ trạng thái đã ghi, không phải từ trí nhớ:

```text
[recorded] stage exp; protocol locked 2026-11-12T23:00:18+07:00; test set not opened (.rs/state.yaml)
[recorded] best miou (validation): 004-sar = 0.7307 ± 0.0015, code H2 (experiments/004-sar/metrics.json)
[inferred] next: /rs-exp: plan codes without a finished run: A1
```

> Các đầu ra này lấy từ dữ liệu giả của bộ test: mô hình giả với điểm số tổng hợp. Chúng cho thấy công cụ in ra gì, không phải một kết quả viễn thám thật.

## Bộ skill buộc điều gì

| Rủi ro | Cách xử lý |
|---|---|
| Đổi câu hỏi hoặc metric sau khi có kết quả | Protocol và metric chính được khóa; muốn đổi phải mở khóa kèm lý do, ghi vào nhật ký |
| Không biết thay đổi nào gây ra kết quả | Mỗi lần chạy có lần chạy cha và đổi một tham số; ngoại lệ có nhãn (`sweep`, `bundle`, `repeat`, `probe`) |
| Nhiễu bị coi là cải thiện | Sổ cái so mỗi thay đổi với ngưỡng nhiễu và ghi `better`, `worse` hoặc `within-noise` |
| Agent tự gõ hoặc làm tròn số | Metric, sổ cái và báo cáo do script ghi; hook chặn sửa trực tiếp |
| Rò rỉ giữa huấn luyện, kiểm chứng và test | Chia theo khối không gian hoặc thời gian; tập test chỉ mở một lần, do bạn duyệt |
| Metric mô hình bị coi là độ chính xác bản đồ | Độ chính xác bản đồ và ước lượng diện tích từ mẫu xác suất (Olofsson và cs. 2014) |
| Mất lý do và các hướng đã thử | Nhật ký chỉ ghi thêm, có chỉ mục câu hỏi mở, quyết định, ngõ cụt, bài học |
| Trích dẫn không tồn tại | Chỉ trích nguồn đã mở trong phiên, và soát từng nguồn qua CrossRef |

## Cài đặt

Cần Claude Code và Python 3.8 trở lên. Script dùng thư viện chuẩn; PyYAML và matplotlib được dùng nếu có.

```text
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

Sau đó, trong thư mục dự án:

| Bước | Lệnh | Kết quả |
|---|---|---|
| 1 | `/rs-research <ý tưởng>` | Ghi chú có trích dẫn và 2–3 phương án (không bắt buộc) |
| 2 | `/rs-setup` | Khung project, hồ sơ, script trong `.rs/bin/` |
| 3 | `/rs-plan` | `docs/protocol.md` với kế hoạch có mã (B1, H1, A1), rồi khóa |
| 4 | `/rs-data` | Dữ liệu đã xử lý, manifest, cách chia, data card |
| 5 | `/rs-exp baseline B1` | Lần chạy đầu, sổ cái và báo cáo |
| 6 | `/rs-exp <thay đổi>` | Một thay đổi, một lần chạy, một kết luận so với ngưỡng nhiễu |
| 7 | `/rs-write` | `paper/claims.md` dựng từ sổ cái, rồi mới tới bản thảo |

Bắt đầu mỗi phiên bằng `/rs-ask`: nó cho biết dự án đang ở đâu và việc tiếp theo.

Sau khi nâng cấp plugin, cập nhật script trong từng project: `python <plugin>/skills/rs-setup/scripts/rs_init.py --root . --refresh-bin`. Hook đầu phiên sẽ nhắc khi script đã cũ.

## Bên trong có gì

Mười sáu skill, hai tầng. Skill quy trình giữ thứ tự công việc (`rs-research`, `rs-setup`, `rs-plan`, `rs-data`, `rs-exp`, `rs-ask`, `rs-log`, `rs-write`). Skill kiến thức giữ cách làm cho đúng (`rs-valid`, `rs-ref`, `rs-stack`, `rs-map`, `rs-track`, `rs-diag`) cùng hai bộ gói chỉ được nạp khi có tên trong hồ sơ dự án:

- **Cảm biến (10):** SAR, đa phổ, siêu phổ, nhiệt, LiDAR, UAV, DEM, vi sóng thụ động, đo cao, khí quyển.
- **Phương pháp (10):** deep learning, mô hình nền, ML cổ điển, chỉ số và phân ngưỡng, mô hình vật lý, chuỗi thời gian, phát hiện thay đổi, phát hiện đối tượng, InSAR, khôi phục ảnh.

Mỗi gói kết thúc bằng mục *Review status* ghi điều gì đã được đối chiếu với tài liệu gốc và điều gì chỉ là kiến thức chung. Chi tiết, cấu trúc project và quy tắc của hook nằm ở [docs/reference.md](docs/reference.md).

## Trạng thái (v0.5.0)

Script và hook có 35 bài test tự động, CI chạy chúng trên Python 3.9 và 3.13. **Chưa skill nào được dùng với agent trên một dự án thật**, và một số hành vi của Claude Code chưa được xác nhận. Hãy đọc [docs/limits.md](docs/limits.md) trước khi dựa vào bộ skill cho một bài báo.

## Trích dẫn và giấy phép

Trích dẫn theo [CITATION.cff](CITATION.cff). Phát hành theo [giấy phép MIT](LICENSE).
