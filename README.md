# remote-sensing-skills

Bộ skill cho Claude Code để làm dự án nghiên cứu viễn thám từ ý tưởng tới bài viết. Nội dung SKILL.md đọc được ở các agent khác theo chuẩn Agent Skills, nhưng bộ này dùng ba trường frontmatter riêng của Claude Code (`argument-hint`, `disable-model-invocation`, `user-invocable`) và hook của plugin, nên không qua trình kiểm tra của chuẩn và các ràng buộc "chỉ bạn gọi" chỉ có hiệu lực trên Claude Code. Nó dùng cho mọi loại cảm biến và phương pháp, vì phần riêng của từng dự án nằm trong hồ sơ dự án và các gói kiến thức.

## Trạng thái (v0.5.0)

| Phần | Trạng thái |
|---|---|
| Khung plugin, hook | Đã viết: `.claude-plugin/`, `hooks/hooks.json` (in trạng thái đầu phiên, chặn sửa file được bảo vệ) |
| Lõi: `rs-setup`, `rs-exp`, `rs-track`, `rs-log`, `rs-ask` | Đã viết, có script và test tự động |
| `rs-research`, `rs-plan`, `rs-data`, `rs-write` | Đã viết quy trình và mẫu file. `rs-research` có script `rs_cite.py` (kiểm chứng trích dẫn qua CrossRef); `rs-write` có danh sách tự phản biện theo loại luận điểm |
| `rs-valid` | Đã viết, có script `rs_accuracy.py` (độ chính xác bản đồ, ước lượng diện tích) và test |
| `rs-ref`, `rs-stack`, `rs-map`, `rs-diag` | Đã viết kiến thức và danh sách kiểm tra; không có script |
| `rs-sensor`, `rs-method` | Đã viết 10 gói cảm biến và 10 gói phương pháp. Tài liệu tham khảo đã soát qua CrossRef; nội dung phần lớn vẫn là kiến thức chung, mỗi gói ghi rõ đã đối chiếu gì ở mục *Review status* |

Cả bộ có 34 bài test tự động: script, hợp đồng cấu trúc của mọi skill (`tests/test_contract.py`) và các ví dụ trong tài liệu. GitHub Actions chạy chúng trên mỗi lần push. Chưa skill nào được chạy thử với agent trong một dự án thật.

Nội dung SKILL.md viết bằng tiếng Anh. Script chỉ cần thư viện chuẩn Python 3.8+ (dùng PyYAML nếu có, matplotlib để vẽ biểu đồ).

## Cài đặt

```
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

Mã nguồn: <https://github.com/ninhhaidang/remote-sensing-skills>. Nếu dùng bản sao trên máy, thay tên repo bằng đường dẫn tới thư mục.

Sau đó trong thư mục dự án: `/rs-setup`. Chạy test của bộ skill: `python -m unittest discover -s tests`.

## Hai tầng skill

**Tầng 1: skill chính.** Giữ quy trình: làm gì, theo thứ tự nào, dừng ở đâu, ghi ra file gì.

| Skill | Dùng khi | Ai gọi | Ghi ra |
|---|---|---|---|
| `rs-research` | Có ý tưởng, cần tìm tài liệu, dữ liệu, phương pháp | Bạn và agent | `docs/research/` |
| `rs-setup` | Tạo project | Chỉ bạn | `.rs/`, khung thư mục, hook, `CLAUDE.md` |
| `rs-plan` | Chốt kế hoạch nghiên cứu | Chỉ bạn | `docs/protocol.md` (được khóa) |
| `rs-data` | Chuẩn bị dữ liệu ảnh và dữ liệu tham chiếu | Bạn và agent | `data/manifest.json`, `docs/data-card.md` |
| `rs-exp` | Chạy một thí nghiệm hoặc một lần xử lý | Bạn và agent | `experiments/NNN/`, sổ cái, báo cáo |
| `rs-ask` | Hỏi tiến độ, việc tiếp theo, kết quả, lý do | Bạn và agent | Không ghi gì (chỉ đọc) |
| `rs-log` | Ghi chú, tổng kết định kỳ | Bạn và agent | `journal/` |
| `rs-write` | Viết bài | Chỉ bạn | `paper/claims.md`, `paper/review.md` |

**Tầng 2: skill chuyên môn.** Giữ kiến thức: làm việc đó thế nào cho đúng. Agent tự dùng, và chúng không hiện trong danh sách lệnh.

| Skill | Phụ trách |
|---|---|
| `rs-sensor` | Kiến thức theo loại dữ liệu, dạng gói |
| `rs-method` | Kiến thức theo loại phương pháp, dạng gói |
| `rs-ref` | Dữ liệu tham chiếu: đo thực địa, nhãn, bản đồ có sẵn, lấy mẫu |
| `rs-stack` | Đăng ký ảnh, lưới chung, ghép đa nguồn và đa thời gian |
| `rs-valid` | Tách dữ liệu hiệu chỉnh và kiểm chứng, metric, độ chính xác bản đồ |
| `rs-map` | Tạo sản phẩm trên vùng lớn: cắt ô, ghép, định dạng, siêu dữ liệu |
| `rs-track` | Sổ cái, bảng và biểu đồ theo tham số |
| `rs-diag` | Chẩn đoán kết quả bất thường |

## Luồng hoạt động

```
ý tưởng
   │
rs-research ─► rs-setup ─► rs-plan ─► rs-data ─► ┌─ rs-exp ◄──► rs-diag ─┐ ─► rs-write
(phương án)   (project)   (khóa      (dữ liệu)   └────── vòng lặp ───────┘
                           kế hoạch)                      │
                                              sổ cái + bảng + biểu đồ

rs-log : mọi skill ghi vào journal/ · tổng kết sau mỗi 5–10 lần chạy
rs-ask : gọi bất cứ lúc nào · bắt đầu mỗi phiên làm việc
```

Skill chính dùng skill chuyên môn như sau:

```
rs-research ─► rs-sensor · rs-method
rs-data     ─► rs-sensor · rs-ref · rs-stack · rs-valid
rs-exp      ─► rs-method · rs-track · rs-valid · rs-map · rs-diag
rs-ask      ─► rs-track · rs-diag
rs-write    ─► rs-valid · rs-map
```

## Gói kiến thức

Mỗi gói là một file trong `references/`, có cùng cấu trúc, và chỉ được nạp khi có tên trong hồ sơ dự án.

| `rs-sensor` | `rs-method` |
|---|---|
| SAR (cường độ, phân cực, giao thoa) | Deep learning |
| Đa phổ | Mô hình nền |
| Siêu phổ | ML cổ điển |
| Nhiệt | Chỉ số và phân ngưỡng |
| LiDAR | Mô hình vật lý, bán thực nghiệm |
| UAV, ảnh hàng không | Chuỗi thời gian |
| DEM và địa hình | Phát hiện thay đổi |
| Vi sóng thụ động, đo cao, khí quyển | Phát hiện đối tượng |
| Mẫu để thêm cảm biến mới | InSAR, khôi phục ảnh, mẫu để thêm |

## Hồ sơ dự án

Giá trị trong file dùng tiếng Anh để script kiểm tra được; định nghĩa đầy đủ ở `skills/rs-setup/references/profile.md`.

```yaml
# .rs/config.yaml
sensors:      [sar, multispectral]
methods:      [deep-learning]
task:         segmentation     # classification | segmentation | detection | change | regression | deformation | restoration | retrieval | other
goal:         method           # method | application | data-product
data_mode:    self-prepared    # self-prepared | public-benchmark | cloud
temporal:     series           # single | bi | series
has_learning: true
aoi, crs, paths, compute: ...
track:                         # metric chính, độ nhiễu, chu kỳ tổng kết
  primary_metric: miou
  noise: {}
  summary_every: 5
```

Các skill rẽ nhánh theo hồ sơ. Ví dụ, `goal: application` làm bước tạo bản đồ và đánh giá độ chính xác bản đồ trở thành bắt buộc, còn `data_mode: public-benchmark` buộc giữ cách chia chính thức.

## Cấu trúc project

```
my-project/
├── CLAUDE.md                 # quy ước code, nhắc bắt đầu phiên bằng /rs-ask
├── .rs/
│   ├── config.yaml           # hồ sơ dự án
│   ├── state.yaml            # giai đoạn, protocol đã khóa, tập test đã mở chưa
│   └── bin/                  # rs_check, rs_state, rs_run, rs_ledger, rs_journal, rs_status, rs_query, rs_accuracy, rs_cite
├── docs/
│   ├── research/             # ý tưởng, tài liệu, phương án
│   ├── protocol.md           # câu hỏi, metric, kế hoạch có mã (H1, B1, A1)
│   ├── data-card.md
│   └── accuracy.md           # đánh giá độ chính xác bản đồ (khi goal là application hoặc data-product)
├── configs/                  # data/ · method/ · exp/ (mọi tham số nằm ở đây)
├── src/rsproj/               # data/ · methods/ · validation/ · viz/
├── scripts/                  # preprocess, run, evaluate, predict
├── notebooks/                # explore/ · analysis/ · figures/
├── tests/
├── data/
│   ├── raw/                  # chỉ thêm, không sửa
│   ├── proc/ · stack/ · ref/
│   ├── manifest.json
│   └── split.json
├── experiments/
│   ├── ledger.csv            # tạo lại từ các thư mục lần chạy
│   ├── REPORT.md             # bảng và biểu đồ theo tham số
│   ├── figures/
│   └── 007-tên/              # config.yaml, run.json, metrics.json, log.txt, eval/
├── products/                 # bản đồ và sản phẩm đầu ra, mỗi file kèm <tên>.meta.json
├── journal/
│   ├── INDEX.md              # câu hỏi mở, quyết định, ngõ cụt, bài học (tạo tự động)
│   └── 2026-11-12.md
└── paper/                    # claims.md, review.md, figures/
```

## Hai loại sổ

| | Sổ cái thí nghiệm | Nhật ký nghiên cứu |
|---|---|---|
| Trả lời | Đổi gì thì kết quả ra sao | Vì sao thử, rút ra điều gì |
| Dạng | Bảng, biểu đồ | Văn bản theo ngày |
| Ai ghi | Script, từ kết quả từng lần chạy | Mọi skill, và bạn qua `/rs-log` |
| Nội dung | Lần chạy cha, tham số đổi, giá trị cũ và mới, metric, chênh lệch, giờ máy | Làm gì, quan sát, quyết định, việc tiếp theo |

## Quy tắc chung

- **Skill chính giữ quy trình, skill chuyên môn giữ kiến thức.** Mỗi kiến thức chỉ nằm ở một nơi.
- **Mỗi bước ghi ra file, bước sau dừng nếu thiếu file của bước trước.** Việc kiểm tra do `rs_check.py` làm.
- **Số liệu đến từ script.** Agent không tự tính hay tự tổng hợp bảng.
- **Mỗi lần chạy có lần chạy cha và đổi một tham số.** Ngoại lệ có nhãn: quét một tham số (`sweep`), thay đổi gộp (`bundle`), lặp lại để đo nhiễu (`repeat`), chạy thăm dò (`probe`).
- **Thay đổi nhỏ hơn độ nhiễu giữa các lần lặp không tính là cải thiện.** Sổ cái ghi `within-noise`.
- **Dữ liệu kiểm chứng độc lập với dữ liệu hiệu chỉnh.** Tập test chỉ mở một lần, do bạn duyệt (`rs_state.py open-test`).
- **Protocol đã khóa thì muốn đổi phải ghi lý do vào nhật ký** (`rs_state.py unlock-protocol --reason`).
- **Nhật ký chỉ ghi thêm, không sửa.**
- **Việc tốn kém hoặc không quay lại được thì agent dừng lại hỏi bạn.**
- **`rs-research` chỉ trích dẫn tài liệu đã thực sự mở được**, và soát từng tài liệu bằng `rs_cite.py`.
- **Mọi câu trả lời của `rs-ask` dẫn nguồn và ghi rõ là ghi nhận, suy luận hay kiến thức chung.**

Hook `rs_guard.py` chặn agent sửa trực tiếp: file đã có trong `data/raw/`, `journal/`, `.rs/state.yaml`, `.rs/bin/`, `run.json` và `metrics.json` của các lần chạy, sổ cái và báo cáo, và `docs/protocol.md` khi đang khóa. Với lệnh Bash, việc kiểm tra là phỏng đoán theo cú pháp, nên chỉ là rào chắn chống nhầm lẫn chứ không phải cơ chế bảo mật.

## Repo của bộ skill

```
remote-sensing-skills/
├── .claude-plugin/           # plugin.json, marketplace.json
├── hooks/                    # hooks.json, rs_guard.py, session_start.py
├── skills/
│   ├── rs-research/  rs-setup/  rs-plan/  rs-data/
│   ├── rs-exp/       rs-ask/    rs-log/   rs-write/
│   ├── rs-sensor/    rs-method/ rs-ref/   rs-stack/
│   └── rs-valid/     rs-map/    rs-track/ rs-diag/
│       └── mỗi skill: SKILL.md · references/ · scripts/ · assets/
├── evals/                    # câu lệnh thử: core.json (lõi), workflow.json (các skill còn lại)
├── .github/workflows/        # tests.yml: chạy test trên mỗi lần push
├── tests/                    # test_core.py, test_accuracy.py, test_cite.py, test_contract.py, fixtures/
└── README.md · LICENSE · CHANGELOG.md · CITATION.cff
```

Script chạy trong dự án nằm ở thư mục `scripts/` của skill sở hữu nó, và `rs_init.py` chép chúng vào `.rs/bin/` của dự án.

## Thứ tự xây dựng

1. **Lõi**: `rs-setup`, `rs-exp`, `rs-track`, `rs-log`, `rs-ask`. *(xong ở v0.1.0)*
2. **Đầu vào**: `rs-research`, `rs-plan`. *(xong ở v0.2.0)*
3. **Dữ liệu và kiểm chứng**: `rs-data`, `rs-valid`, `rs-ref`, `rs-stack`, cùng các gói cảm biến và phương pháp. *(xong ở v0.2.0)*
4. **Đầu ra**: `rs-diag`, `rs-map`, `rs-write`. *(xong ở v0.2.0)*
5. **Soát và học từ bộ skill khác** (v0.3.0): kiểm chứng trích dẫn, ngày rà soát từng gói, eval có `must_not`, phản luận điểm trong protocol, tự phản biện trước khi viết.
6. **Kỷ luật repo** (v0.4.0): CI, test hợp đồng cấu trúc, test ví dụ trong tài liệu, phiên bản và ngày rà soát từng skill, `CITATION.cff`.
7. **Rà soát toàn bộ** (v0.5.0): sửa lỗi script và guard tìm được khi rà soát, ngưỡng nhiễu tính trên hiệu của hai lần chạy, khóa metric chính cùng protocol, cảnh báo khi `.rs/bin` lệch phiên bản plugin, sửa các gói kiến thức.
8. **Dùng thử**: chạy cả luồng trong một dự án thật, sửa theo kết quả, đối chiếu tiếp các gói kiến thức với tài liệu gốc.

## Điều chưa chắc chắn

- Script đã chạy qua test tự động, nhưng chưa skill nào được dùng trong một dự án thật với agent.
- Chưa kiểm chứng trong Claude Code: trường frontmatter `disable-model-invocation` và `user-invocable` có cho đúng hành vi "chỉ bạn gọi" và "ẩn khỏi danh sách lệnh" không; hook SessionStart có đưa trạng thái vào bối cảnh như mong đợi không; skill chính có tự gọi skill chuyên môn ổn định không.
- Ngưỡng nhiễu mặc định (2 × độ lệch chuẩn của hiệu giữa hai lần chạy) là quy ước, không phải kiểm định thống kê; với ít hơn 3 lần lặp thì bản thân ngưỡng còn thô và script báo điều đó. Từ v0.4.0 protocol phải ghi "hiệu ứng nhỏ nhất đáng quan tâm" để so với ngưỡng này, nhưng việc so sánh do agent làm, chưa có script.
- Seed và lần lặp trên cùng một cách chia chỉ đo nhiễu huấn luyện, không đo biến động theo dữ liệu; `rs-exp` ghi rõ giới hạn này.
- Các gói kiến thức trong `rs-sensor` và `rs-method` viết từ kiến thức chung. Ngày 2026-11-12 đã soát 105 tài liệu tham khảo: 102 khớp CrossRef, 2 có DOI đăng ký ngoài CrossRef, 1 không có DOI. Việc soát chỉ xác nhận tài liệu tồn tại và ghi đúng, không xác nhận nội dung gói khớp với tài liệu.
- Mới có vài dữ kiện được đối chiếu với trang nhà cung cấp: mốc baseline 04.00 của Sentinel-2 và bộ đã hài hòa, hệ số tỉ lệ Landsat Collection 2 (phản xạ bề mặt và nhiệt độ bề mặt), và thang công suất cho thống kê SAR. Phần còn lại chưa đối chiếu; mục *Review status* cuối mỗi gói ghi rõ.
- `rs_cite.py` cần mạng và phụ thuộc CrossRef; sách, kỷ yếu, bộ dữ liệu và bản thảo thường không có ở đó nên phải soát tay.
- `rs_accuracy.py` chỉ hỗ trợ lấy mẫu ngẫu nhiên phân tầng với tầng là lớp của bản đồ; kết quả khớp ví dụ trong Olofsson và cs. (2014).
- Các quy tắc của `rs-data`, `rs-stack`, `rs-map` (ví dụ đơn vị chia không trùng giữa train/val/test, file `.meta.json` cạnh sản phẩm) do agent tuân theo, chưa có script kiểm tra.
