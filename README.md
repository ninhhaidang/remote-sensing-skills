# remote-sensing-skills

[![Tests](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/ninhhaidang/remote-sensing-skills/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Plugin cho Claude Code, giúp agent làm một dự án nghiên cứu viễn thám từ ý tưởng tới bài viết theo một quy trình có kỷ luật: kế hoạch được khóa trước khi có kết quả, mỗi thí nghiệm chỉ đổi một tham số, mọi con số đến từ script, và tập test chỉ mở một lần.

Bộ skill dùng được cho mọi loại cảm biến và phương pháp. Phần riêng của từng dự án nằm trong hồ sơ dự án và các gói kiến thức, không nằm trong quy trình.

**Phiên bản hiện tại (v0.5.0).** Lịch sử thay đổi: [CHANGELOG.md](CHANGELOG.md).

## Mục lục

- [Bộ skill giải quyết việc gì](#bộ-skill-giải-quyết-việc-gì)
- [Cài đặt](#cài-đặt)
- [Bắt đầu nhanh](#bắt-đầu-nhanh)
- [Các skill](#các-skill)
- [Luồng làm việc](#luồng-làm-việc)
- [Nguyên tắc](#nguyên-tắc)
- [Hồ sơ dự án](#hồ-sơ-dự-án)
- [Cấu trúc project](#cấu-trúc-project)
- [Sổ cái và nhật ký](#sổ-cái-và-nhật-ký)
- [Gói kiến thức](#gói-kiến-thức)
- [Phát triển](#phát-triển)
- [Trạng thái và giới hạn](#trạng-thái-và-giới-hạn)
- [Trích dẫn và giấy phép](#trích-dẫn-và-giấy-phép)

## Bộ skill giải quyết việc gì

Agent viết code nhanh, nhưng trong nghiên cứu nó dễ mắc những lỗi khó thấy: chọn metric sau khi xem kết quả, gọi một chênh lệch nằm trong nhiễu là "cải thiện", để dữ liệu kiểm chứng rò vào huấn luyện, tự gõ số vào bảng, hoặc quên vì sao một hướng đã bị loại. Bộ skill này chặn các lỗi đó bằng file và script chứ không bằng lời nhắc.

| Rủi ro | Cách xử lý |
|---|---|
| Đổi câu hỏi hoặc metric sau khi có kết quả | `docs/protocol.md` và metric chính được khóa; muốn đổi phải ghi lý do vào nhật ký |
| Không biết thay đổi nào tạo ra kết quả | Mỗi lần chạy có lần chạy cha và đổi đúng một tham số; ngoại lệ phải có nhãn |
| Chênh lệch do ngẫu nhiên bị coi là cải thiện | Sổ cái so chênh lệch với ngưỡng nhiễu và ghi `better`, `worse` hoặc `within-noise` |
| Số liệu bị gõ tay hoặc làm tròn tùy ý | Agent bị chặn sửa `metrics.json`, sổ cái và báo cáo; số chỉ được chép từ đầu ra script |
| Rò rỉ giữa huấn luyện, kiểm chứng và test | Chia theo khối không gian hoặc thời gian; tập test mở một lần, do bạn duyệt |
| Độ chính xác mô hình bị dùng thay độ chính xác bản đồ | Đánh giá bản đồ bằng mẫu xác suất và ước lượng diện tích theo Olofsson và cs. (2014) |
| Mất dấu lý do và các hướng đã thử | Nhật ký chỉ ghi thêm, có chỉ mục câu hỏi mở, quyết định, ngõ cụt, bài học |
| Trích dẫn tài liệu không tồn tại | Chỉ trích tài liệu đã mở trong phiên, và soát từng mục qua CrossRef |

## Cài đặt

Yêu cầu: Claude Code và Python 3.8 trở lên. Script chỉ dùng thư viện chuẩn; PyYAML được dùng nếu có, matplotlib cần cho biểu đồ.

```
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

Nếu dùng bản sao trên máy, thay tên repo bằng đường dẫn tới thư mục.

Sau khi nâng cấp plugin, cập nhật script trong từng project đã tạo. Hook đầu phiên sẽ nhắc khi project còn dùng script của phiên bản cũ.

```
python <plugin>/skills/rs-setup/scripts/rs_init.py --root . --refresh-bin
```

## Bắt đầu nhanh

Trong thư mục dự án, gọi các lệnh theo thứ tự. Mỗi bước dừng lại nếu thiếu file của bước trước.

| Bước | Lệnh | Kết quả |
|---|---|---|
| 1 | `/rs-research <ý tưởng>` | Ghi chú có trích dẫn và 2–3 phương án trong `docs/research/` (không bắt buộc) |
| 2 | `/rs-setup` | Khung project, hồ sơ `.rs/config.yaml`, script trong `.rs/bin/` |
| 3 | `/rs-plan` | `docs/protocol.md` với câu hỏi, metric chính, kế hoạch có mã (B1, H1, A1), rồi khóa |
| 4 | `/rs-data` | Dữ liệu đã xử lý, `data/manifest.json`, `data/split.json`, `docs/data-card.md` |
| 5 | `/rs-exp baseline B1` | Lần chạy `experiments/000-…/`, sổ cái và báo cáo |
| 6 | `/rs-exp <thay đổi>` | Lặp lại: một thay đổi, một lần chạy, một kết luận so với ngưỡng nhiễu |
| 7 | `/rs-write` | `paper/claims.md` dựng từ sổ cái, rồi mới tới bản thảo |

Mỗi phiên làm việc bắt đầu bằng `/rs-ask` để biết dự án đang ở đâu và việc tiếp theo là gì. Dùng `/rs-log` để ghi chú và tổng kết định kỳ.

## Các skill

**Skill quy trình** giữ việc cần làm, theo thứ tự nào, dừng ở đâu và ghi ra file gì.

| Skill | Dùng khi | Ai gọi | Ghi ra |
|---|---|---|---|
| `rs-research` | Có ý tưởng, cần tìm tài liệu, dữ liệu, phương pháp | Bạn và agent | `docs/research/` |
| `rs-setup` | Tạo project | Chỉ bạn | `.rs/`, khung thư mục, `CLAUDE.md` |
| `rs-plan` | Chốt và khóa kế hoạch nghiên cứu | Chỉ bạn | `docs/protocol.md` |
| `rs-data` | Chuẩn bị dữ liệu ảnh và dữ liệu tham chiếu | Bạn và agent | `data/manifest.json`, `docs/data-card.md` |
| `rs-exp` | Chạy một thí nghiệm hoặc một lần xử lý | Bạn và agent | `experiments/NNN-tên/`, sổ cái, báo cáo |
| `rs-ask` | Hỏi tiến độ, việc tiếp theo, kết quả, lý do | Bạn và agent | Không ghi gì (chỉ đọc) |
| `rs-log` | Ghi chú, tổng kết định kỳ | Bạn và agent | `journal/` |
| `rs-write` | Viết bài | Chỉ bạn | `paper/claims.md`, `paper/review.md` |

**Skill kiến thức** giữ cách làm cho đúng. Agent tự nạp khi cần; chúng không hiện trong danh sách lệnh.

| Skill | Phụ trách |
|---|---|
| `rs-sensor` | Kiến thức theo loại dữ liệu, 10 gói |
| `rs-method` | Kiến thức theo loại phương pháp, 10 gói |
| `rs-ref` | Dữ liệu tham chiếu: đo thực địa, nhãn, bản đồ có sẵn, lấy mẫu |
| `rs-stack` | Đăng ký ảnh, lưới chung, ghép đa nguồn và đa thời gian |
| `rs-valid` | Tách dữ liệu hiệu chỉnh và kiểm chứng, metric, độ chính xác bản đồ |
| `rs-map` | Sản phẩm trên vùng lớn: cắt ô, ghép, định dạng, siêu dữ liệu |
| `rs-track` | Sổ cái, ngưỡng nhiễu, bảng và biểu đồ theo tham số |
| `rs-diag` | Chẩn đoán kết quả bất thường trước khi sửa |

## Luồng làm việc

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

Skill quy trình dùng skill kiến thức như sau:

```
rs-research ─► rs-sensor · rs-method
rs-data     ─► rs-sensor · rs-ref · rs-stack · rs-valid
rs-exp      ─► rs-method · rs-track · rs-valid · rs-map · rs-diag
rs-ask      ─► rs-track · rs-diag
rs-write    ─► rs-valid · rs-map
```

## Nguyên tắc

- **Quy trình và kiến thức tách riêng.** Mỗi kiến thức chỉ nằm ở một nơi.
- **Mỗi bước ghi ra file; bước sau dừng nếu thiếu file của bước trước.** `rs_check.py` kiểm tra việc này.
- **Số liệu đến từ script.** Agent không tự tính, tự làm tròn hay tự tổng hợp bảng.
- **Mỗi lần chạy có lần chạy cha và đổi một tham số.** Ngoại lệ có nhãn: quét một tham số (`sweep`), thay đổi gộp (`bundle`), lặp lại để đo nhiễu (`repeat`), chạy thăm dò (`probe`).
- **Chênh lệch nhỏ hơn ngưỡng nhiễu không phải là cải thiện.** Ngưỡng bằng hai lần độ lệch chuẩn của hiệu giữa hai lần chạy, ước lượng từ các lần lặp hoặc từ seed; nên có ít nhất ba lần lặp của baseline trước khi tinh chỉnh.
- **Kế hoạch và metric chính được khóa trước khi có kết quả.** Muốn đổi phải mở khóa kèm lý do (`rs_state.py unlock-protocol --reason`), và lý do được ghi vào nhật ký.
- **Dữ liệu kiểm chứng độc lập với dữ liệu hiệu chỉnh.** Tập test chỉ mở một lần, do bạn duyệt (`rs_state.py open-test`).
- **Nhật ký chỉ ghi thêm, không sửa.**
- **Việc tốn kém hoặc không quay lại được thì agent dừng lại hỏi bạn.**
- **Chỉ trích dẫn tài liệu đã thực sự mở được**, và soát từng tài liệu bằng `rs_cite.py`.
- **Mọi câu trả lời của `rs-ask` dẫn nguồn** và ghi rõ là ghi nhận, suy luận hay kiến thức chung.

### Hàng rào bảo vệ

Hook `rs_guard.py` chặn agent sửa trực tiếp các file sau:

| File | Cách thay đổi hợp lệ |
|---|---|
| File đã có trong `data/raw/` | Không thay đổi; chỉ được thêm file mới |
| `journal/` | `rs_journal.py` |
| `.rs/state.yaml` | `rs_state.py` |
| `.rs/bin/` | `rs_init.py --refresh-bin` |
| `run.json`, `metrics.json`, `test_metrics.json` của từng lần chạy | `rs_run.py` và script đánh giá của project |
| `experiments/ledger.csv`, `REPORT.md`, `figures/` | `rs_ledger.py` |
| `docs/protocol.md` khi đang khóa | Mở khóa kèm lý do, sửa, rồi khóa lại |

Hook cũng chặn xóa các thư mục chứa những file này (`data/`, `experiments/`, thư mục lần chạy, `.rs/`). Với lệnh Bash, việc kiểm tra dựa trên phân tích cú pháp gần đúng, nên đây là rào chắn chống nhầm lẫn chứ không phải cơ chế bảo mật.

## Hồ sơ dự án

Các skill rẽ nhánh theo hồ sơ trong `.rs/config.yaml`. Giá trị dùng tiếng Anh để script kiểm tra được; định nghĩa đầy đủ ở [skills/rs-setup/references/profile.md](skills/rs-setup/references/profile.md).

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
track:                         # được khóa cùng protocol
  primary_metric: miou
  higher_is_better: true
  noise: {}
  summary_every: 5
```

Ví dụ: `goal: application` làm bước tạo bản đồ và đánh giá độ chính xác bản đồ trở thành bắt buộc, còn `data_mode: public-benchmark` buộc giữ cách chia chính thức.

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

## Sổ cái và nhật ký

| | Sổ cái thí nghiệm | Nhật ký nghiên cứu |
|---|---|---|
| Trả lời | Đổi gì thì kết quả ra sao | Vì sao thử, rút ra điều gì |
| Dạng | Bảng, biểu đồ | Văn bản theo ngày |
| Ai ghi | Script, từ kết quả từng lần chạy | Mọi skill, và bạn qua `/rs-log` |
| Nội dung | Lần chạy cha, tham số đổi, giá trị cũ và mới, metric, chênh lệch, ngưỡng nhiễu, kết luận, giờ máy | Làm gì, quan sát, quyết định, việc tiếp theo |

Thư mục lần chạy là nguồn sự thật duy nhất. `ledger.csv`, `REPORT.md` và biểu đồ có thể xóa và dựng lại bất cứ lúc nào bằng `rs_ledger.py report`.

## Gói kiến thức

Mỗi gói là một file trong `references/` của `rs-sensor` hoặc `rs-method`, có cùng cấu trúc, và chỉ được nạp khi có tên trong hồ sơ dự án. Mỗi gói kết thúc bằng mục *Review status* ghi rõ điều gì đã được đối chiếu với tài liệu gốc.

| `rs-sensor` | `rs-method` |
|---|---|
| SAR (cường độ, phân cực, giao thoa) | Deep learning |
| Đa phổ | Mô hình nền |
| Siêu phổ | ML cổ điển |
| Nhiệt | Chỉ số và phân ngưỡng |
| LiDAR | Mô hình vật lý, bán thực nghiệm |
| UAV, ảnh hàng không | Chuỗi thời gian |
| DEM và địa hình | Phát hiện thay đổi |
| Vi sóng thụ động | Phát hiện đối tượng |
| Đo cao | InSAR |
| Khí quyển | Khôi phục ảnh |

Để thêm cảm biến hoặc phương pháp mới, chép `_template.md` trong thư mục `references/` tương ứng, rồi thêm tên gói vào `KNOWN_SENSORS` hoặc `KNOWN_METHODS` trong `skills/rs-setup/scripts/rslib.py` và vào bảng trong `SKILL.md`.

## Phát triển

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

Script chạy trong dự án nằm ở thư mục `scripts/` của skill sở hữu nó; `rs_init.py` chép chúng vào `.rs/bin/` của dự án.

Chạy test:

```
python -m unittest discover -s tests
```

Bộ test gồm 35 bài: script và hook chạy trên một project tạm, hợp đồng cấu trúc của mọi skill (`tests/test_contract.py`), và các ví dụ trong tài liệu. GitHub Actions chạy chúng trên Python 3.9 và 3.13 ở mỗi lần push.

Khi sửa một skill: tăng `metadata.version` nếu hướng dẫn thay đổi, cập nhật `CHANGELOG.md`, và giữ phiên bản khớp giữa `plugin.json`, `marketplace.json`, `CITATION.cff` và README (test sẽ báo nếu lệch). Nội dung `SKILL.md` viết bằng tiếng Anh. Các ca đánh giá hành vi agent nằm trong [evals/](evals/README.md) và hiện chạy bằng tay.

## Trạng thái và giới hạn

| Phần | Trạng thái |
|---|---|
| Khung plugin, hook | Có test tự động |
| `rs-setup`, `rs-exp`, `rs-track`, `rs-log`, `rs-ask` | Có script và test tự động |
| `rs-research`, `rs-plan`, `rs-data`, `rs-write` | Quy trình và mẫu file; `rs-research` có `rs_cite.py` |
| `rs-valid` | Có `rs_accuracy.py` và test; kết quả khớp ví dụ trong Olofsson và cs. (2014) |
| `rs-ref`, `rs-stack`, `rs-map`, `rs-diag` | Kiến thức và danh sách kiểm tra, không có script |
| `rs-sensor`, `rs-method` | 20 gói; tài liệu tham khảo đã soát qua CrossRef |

Những điều chưa được kiểm chứng:

- **Chưa dùng trong dự án thật.** Script đã qua test tự động, nhưng chưa skill nào được chạy cả luồng với agent trong một dự án viễn thám thật.
- **Hành vi trong Claude Code.** Chưa xác nhận các trường frontmatter `disable-model-invocation` và `user-invocable` cho đúng hành vi "chỉ bạn gọi" và "ẩn khỏi danh sách lệnh", hook đầu phiên đưa trạng thái vào bối cảnh như mong đợi, và skill quy trình tự nạp skill kiến thức ổn định.
- **Tương thích với agent khác.** Nội dung `SKILL.md` đọc được theo chuẩn Agent Skills, nhưng bộ này dùng ba trường frontmatter riêng của Claude Code (`argument-hint`, `disable-model-invocation`, `user-invocable`) và hook của plugin, nên không qua trình kiểm tra của chuẩn và các ràng buộc chỉ có hiệu lực trên Claude Code.
- **Ngưỡng nhiễu là quy ước, không phải kiểm định thống kê.** Với ít hơn ba lần lặp, bản thân ngưỡng còn thô và script báo điều đó. Việc so ngưỡng với "hiệu ứng nhỏ nhất đáng quan tâm" trong protocol do agent làm, chưa có script.
- **Seed và lần lặp chỉ đo nhiễu huấn luyện** trên cùng một cách chia dữ liệu, không đo biến động theo vùng hay theo năm.
- **Gói kiến thức viết từ kiến thức chung.** Đã soát 105 tài liệu tham khảo: 102 khớp CrossRef, 2 có DOI đăng ký ngoài CrossRef, 1 không có DOI. Việc soát chỉ xác nhận tài liệu tồn tại và ghi đúng, không xác nhận nội dung gói khớp với tài liệu. Mới có vài dữ kiện được đối chiếu với trang nhà cung cấp: mốc baseline 04.00 của Sentinel-2 và bộ đã hài hòa, hệ số tỉ lệ Landsat Collection 2, và thang công suất cho thống kê SAR. Các sửa đổi ở v0.5.0 chưa được đối chiếu với tài liệu gốc.
- **`rs_cite.py` cần mạng và phụ thuộc CrossRef.** Sách, kỷ yếu, bộ dữ liệu và bản thảo thường không có ở đó nên phải soát tay.
- **`rs_accuracy.py` chỉ hỗ trợ một thiết kế mẫu:** ngẫu nhiên phân tầng với tầng là lớp của bản đồ.
- **Một số quy tắc chưa có script kiểm tra,** ví dụ đơn vị chia không trùng giữa train, val và test, hay file `.meta.json` cạnh mỗi sản phẩm; agent tuân theo hướng dẫn của `rs-data`, `rs-stack` và `rs-map`.

Việc tiếp theo: chạy cả luồng trong một dự án thật, sửa theo kết quả, và đối chiếu tiếp các gói kiến thức với tài liệu gốc.

## Trích dẫn và giấy phép

Nếu bộ skill này giúp ích cho công trình của bạn, hãy trích dẫn theo [CITATION.cff](CITATION.cff). Mã nguồn phát hành theo giấy phép [MIT](LICENSE).
