# Bắt đầu sử dụng

Hướng dẫn ngắn, thực hành, dành cho người dùng. Bạn nói chuyện với AI agent; bộ skill chỉ cho agent
cách vận hành dự án. [English](guide.md)

## 1. Cần gì

- Một AI agent lập trình đọc được **Agent Skills** (các thư mục có `SKILL.md`): Claude Code, Codex,
  Antigravity, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Hermes Agent, OpenClaw, OpenBot và nhiều agent khác.
- Python 3.8 trở lên. Script chỉ dùng thư viện chuẩn (có PyYAML, matplotlib thì dùng thêm).
- Muốn dùng `npx skills` thì cần Node.js.

## 2. Cài đặt

Cài **đủ cả 17 skill cùng nhau**: skill tạo dự án chép script từ các skill khác.

**Claude Code (khuyên dùng, có thêm các hook bảo vệ):**

```text
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

**Agent khác**, dùng [skills CLI](https://github.com/vercel-labs/skills); nó sẽ hỏi cài cho agent nào:

```text
npx skills add ninhhaidang/remote-sensing-skills
```

Không cần trả lời câu hỏi, ví dụ cài cho Codex trong dự án hiện tại, hoặc cho Cursor ở mức tài khoản:

```text
npx skills add ninhhaidang/remote-sensing-skills --skill '*' -a codex -y
npx skills add ninhhaidang/remote-sensing-skills --skill '*' -a cursor -g -y
```

**Cài tay:** tải repo này về và chép mọi thư mục trong `skills/` vào thư mục skills của agent. Đa số
agent đọc `.agents/skills/` trong dự án (Claude Code: `.claude/skills/`); thư mục ở mức tài khoản
khác nhau theo agent (ví dụ `~/.cursor/skills/`, `~/.gemini/skills/`). Xem tài liệu của agent bạn dùng.

**Cập nhật:** trong Claude Code, vào menu `/plugin` (cập nhật marketplace rồi plugin); ở agent khác, `npx skills update`. Trong Claude Code, bản
script của dự án (`.rs/bin`) tự làm mới ở phiên kế tiếp; ở agent khác, dòng trạng thái báo đã cũ và
agent chạy lệnh làm mới mà nó in ra.

## 3. Phiên đầu tiên

Mở agent trong thư mục dự án và nói bạn đang làm gì, ví dụ:

> Tạo project viễn thám ở đây: lập bản đồ ngập lụt bằng Sentinel-1 và Sentinel-2.

Agent chỉ hỏi những gì không đoán được (tên, cảm biến, bài toán) rồi tạo `.rs/`, các thư mục,
`AGENTS.md` (quy tắc agent làm theo) kèm `CLAUDE.md` một dòng trỏ tới nó, và thêm file dữ liệu, sản
phẩm vào `.gitignore`. **Đã có code sẵn?** Cứ nói ("thiết lập cho code tôi đang có"): agent giữ
nguyên cấu trúc của bạn, chỉ thêm thư mục và file của nó, và chạy chính script của bạn. Agent của
bạn đọc file quy tắc khác (Gemini CLI đọc `GEMINI.md`)? Thêm dòng `@AGENTS.md` vào file đó, hoặc
chỉnh agent cho đọc `AGENTS.md`.

Từ phiên sau, mỗi phiên mở đầu bằng vài dòng về tình trạng dự án và một bước gợi ý. Trả lời "ừ",
hoặc nói điều bạn muốn làm.

## 4. Nói gì

Không cần lệnh nào. Vài ví dụ:

| Bạn nói | Điều xảy ra |
|---|---|
| "Người ta đã làm gì về lập bản đồ lúa bằng SAR?" | tài liệu, dữ liệu, phương pháp, 2–3 phương án, trích dẫn đã soát |
| "Chạy thử nhanh một U-Net" | chạy luôn; khi chưa có kế hoạch đây là *probe*: để tìm hiểu, không bao giờ được trích vào bài báo |
| "Lập kế hoạch nghiêm túc đi" | bản nháp kế hoạch đầy đủ, chỗ nào agent tự chọn thì ghi *(proposed)* |
| "Lấy dữ liệu và chia tập" | tải (hỏi trước nếu lớn), tiền xử lý, chia theo khối, ghi lại; trước hay sau kế hoạch đều được |
| "Thử thêm SAR vào baseline" | một lần chạy, một thay đổi, một verdict so với nhiễu |
| "Đang ở đâu rồi? Làm gì tiếp?" | trạng thái và gợi ý, không sửa gì |
| "Ghi lại là bỏ hướng learning rate" | một mục nhật ký |
| "Soạn phần khu vực nghiên cứu" / "Viết phần kết quả" | phần đầu bài viết lúc nào cũng được; phần kết quả từ danh sách claim gắn với lần chạy |

## 5. Những quyết định chỉ bạn được làm

Ba bước quyết định ý nghĩa của kết quả: **khóa kế hoạch**, **sửa kế hoạch đã khóa**, và **mở tập
test** (một lần, cho kết quả cuối). Agent sẽ hỏi, ví dụ *"Khóa kế hoạch này nhé? Sau khi khóa, câu
hỏi, metric và các mã B1–A1 không đổi nữa. Trả lời đồng ý để khóa."* (Kế hoạch đặt mã cho từng
lần chạy dự kiến: B1 là baseline, H1 là một giả thuyết cần kiểm, A1 là ablation, tức bỏ bớt một
thành phần để xem nó đóng góp bao nhiêu.) Bạn trả lời **đồng ý** (hoặc "ok", "yes"); lời đồng ý bằng
ngôn ngữ khác chưa được nhận, khi đó trả lời "ok". Trả lời gì khác đều tính là chưa, agent sẽ hỏi
lại sau. Bạn cũng có thể tự gõ `/rs-lock plan`, `/rs-lock amend <lý do>` hoặc `/rs-lock test` (trong
Codex: `$rs-lock plan`). Lời xác nhận của bạn được lưu trong nhật ký.

## 6. Xem ở đâu

| File | Cho biết gì |
|---|---|
| `experiments/REPORT.md` | mở đầu bằng *In short*: lần chạy tốt nhất, cái gì giúp, cái gì không |
| `experiments/NNN-name/README.md` | một lần chạy: đổi gì, vì sao, kết quả bằng lời thường |
| `docs/protocol.md` | kế hoạch: câu hỏi, metric, những gì sẽ kiểm |
| `docs/data-card.md` | dữ liệu và cách chia tập |
| `journal/INDEX.md` | câu hỏi mở, quyết định, ngõ cụt, bài học |
| `paper/claims.md` | mọi claim của bài báo và các lần chạy làm chứng |

Kết quả được nói bằng lời thường, kèm verdict trong ngoặc: **better** hoặc **worse** (vượt nhiễu),
**within-noise** ("không có tác động đo được", kể cả khi con số tăng), **no-noise-estimate** ("chưa
biết": cần vài lần chạy lặp baseline).

## 7. Claude Code hay agent khác?

Skill và script giống nhau ở mọi nơi. **Plugin** Claude Code có thêm ba hook (chép skill bằng tay
vào `.claude/skills/` thì không có): trạng thái tự hiện khi bắt đầu phiên, chặn sửa trực tiếp các
file bằng chứng (metrics, kế hoạch đã khóa, nhật ký), và lời "đồng ý" của bạn được hook ghi lại thay
vì agent. Không có hook, agent tự làm các bước này theo `AGENTS.md` của dự án, và script vẫn phát
hiện được khi kế hoạch đã khóa bị sửa, metrics của lần chạy đã xong bị sửa, hoặc tập test bị rò rỉ.
Mức bảo vệ yếu hơn: agent tự ghi lời đồng ý bằng nguyên văn của bạn, và không gì ngăn một agent cẩu
thả ghi thay bạn. Đọc [limits.md](limits.md) trước khi dựa vào nó cho bài báo.

## 8. Câu hỏi thường gặp

- **Bỏ qua lập kế hoạch được không?** Được, khi đang khám phá. Lần chạy trước kế hoạch là probe;
  probe nào hứa hẹn sẽ được chạy lại theo kế hoạch rồi mới vào bài báo.
- **Tôi muốn đổi metric.** Cứ nói. Agent viết bản sửa đổi và hỏi bạn xác nhận; nó sẽ báo nếu các so
  sánh trước đó không còn dùng được.
- **Làm sao để agent không chạy thứ tốn kém?** Nó hỏi trước mọi lần chạy dài hơn
  `compute.ask_above_hours` trong `.rs/config.yaml` (mặc định 1 giờ), và trước khi tải dữ liệu lớn.
- **Con số lấy từ đâu?** Từ script đánh giá của bạn, qua các script của dự án. Agent chỉ chép lại,
  không tự gõ hay làm tròn.
- **Muốn tài liệu bằng tiếng Việt?** Đặt `language: vi` trong `.rs/config.yaml`, hoặc cứ nói chuyện
  với agent bằng tiếng Việt.
