# Phố Trường An — Galacean MMORPG Isometric 2.5D

Game ARPG/MMORPG góc nhìn **Isometric / Top-Down chếch 45 độ**, phong cách
Võ Lâm Truyền Kỳ 1 PC + giao diện Phố Trường An, viết bằng
**Galacean Engine 1.6.14** nhúng inline sẵn trong từng trang HTML.
Chơi được trên PC, web và mobile.

**Camera mặc định zoom xa (50 m)** thấy toàn cảnh phố, nhân vật nhỏ như
Kiếm Hiệp Tình 2 Mobile; khoảng zoom **12–58 m** — zoom gần lại bất cứ lúc nào
bằng bánh xe chuột / chụm 2 ngón / nút +/− trên minimap. **Camera tự động
xoay mượt ra sau lưng nhân vật** khi di chuyển/quay mặt đánh quái (mặc định
bật, không cần kéo tay), vẫn giữ góc chếch 45°; áp dụng cả map chính và
20 vùng.

## Cách mở đúng trên điện thoại (quan trọng)

1. Tải file **`galacean-isometric-arpg.zip`** đính kèm trong chat về điện thoại.
2. **Giải nén** zip thành thư mục (giữ nguyên cấu trúc `maps/zone-01.html` …).
3. Mở **`maps.html`** (hoặc `index.html`) trong thư mục đã giải nén bằng **Chrome**
   → bấm **“Vào vùng luyện cấp”** là vào map ngay.

> ⚠️ Mọi button điều hướng bấm là **vào thẳng map**, không còn hộp thoại
> trung gian. Tuy vậy panel xem file của app chat chỉ mở được đúng 1 file nên
> có thể vẫn chặn file vùng bên cạnh (`maps/zone-01.html`); cách vào đúng là
> giải nén rồi mở bằng Chrome như trên. Cấu trúc nhiều trang riêng được giữ
> nguyên, không gộp thành 1 file.

**Không cần HTTP, không cần GitHub Pages.** Mỗi trang tự chứa toàn bộ engine +
dữ liệu của nó, mở bằng `file://` trong thư mục đã giải nén:

- `index.html` — Phố Trường An (map chính, khoảng 2,8 MB).
- `maps.html` — hub chọn 20 vùng luyện cấp (khoảng 9 KB), bấm vào từng vùng.
- `maps/zone-01.html` … `maps/zone-20.html` — từng vùng riêng
  (khoảng 2,77 MB/vùng; vùng 1 khoảng 3,17 MB vì nhúng thêm ảnh nền doanh trại).
  Trong vùng có nút/cổng về Phố Trường An, về hub, vùng trước/sau.
- `galacean-isometric-arpg-1file.html` — bản 1 file map chính cũ, giữ nguyên.
- `galacean-isometric-arpg.zip` — đóng gói toàn bộ thư mục; giải nén 1 lần
  rồi mở `index.html` bằng Chrome là chơi, các trang tự liên kết với nhau.

> Vì sao mỗi file nặng ~2,8 MB? Mở file trực tiếp (`file://`) thì trình duyệt
> chặn ES module file ngoài (CORS, origin `null`), nên engine phải nhúng inline
> trong từng trang (blob importmap). Đổi lại: copy 1 file bất kỳ đi đâu mở cũng chơi.
> Nếu WebGL/engine lỗi, trang hiện thông báo tiếng Việt + hướng dẫn mở bằng
> Chrome/tải zip, không kẹt im lặng ở màn hình chờ (có thanh tải %).

## Cảnh Phố Trường An

- Sân/đường đá xám lát ô, **cổng thành mái ngói đen cong biển "Trường An"**,
  sư tử đá, nhà cổ mái ngói đen đèn lồng đỏ, **Tiệm Thuốc** (biển + cờ 藥),
  sạp **Thương Nhân** + xe hàng, **cầu đá cong qua ao sen** (lá sen, hoa hồng),
  thác nước nhỏ, cây liễu/anh đào hồng, **cờ đỏ chữ 武**, giếng nước, sạp chợ nhỏ.
- NPC tên vàng trên đầu: **Quản Lý Thành, Thương Nhân, Tiệm Thuốc, Linh Gác**
  (cầm giáo, đội mũ trụ). Nhân vật chính **Nguyễn Vũ** áo xanh tóc búi cầm
  **kiếm tím phát sáng** (lưỡi tím emissive, vệt kiếm tím khi chém, kiếm khí tím),
  tên + Lv + thanh HP xanh trên đầu.
- **Người chơi giả lập** chạy quanh phố/vùng có tên + Lv trên đầu
  (TiểuLong, KiếmKhách, Triệu Phu Nhân, MộngDao, VôDanh), thỉnh thoảng hiện
  bong bóng thoại trên đầu.
- Quái ở **ngoài cổng** (Sói Hoang, Kiếm Khách Địch, Ma Trơi) + **Boss
  Hắc Phong Trại Chủ** to gấp đôi; khi boss bị đánh/ở gần hiện **thanh HP boss
  lớn trên cùng màn hình**. Va chạm nhà/ao/cây/cổng.
- **Lên cấp:** cột sáng vàng + chữ **LEVEL UP** + âm thanh. **Đồ rớt phát sáng:**
  cột sáng + vòng sáng nhấp nháy dưới vật phẩm, đi tới là nhặt.

## HUD kiểu MMORPG (theo ảnh mẫu)

- Trái trên: avatar tròn VIP + **Lv.1 Nguyễn Vũ**, HP đỏ 100/100, MP xanh
  50/50, **Lực chiến 123**, vàng.
- Trên phải: **Nạp Đầu / Phúc Lợi / Hoạt Động / Shop / Bản Đồ** +
  minimap vuông **"Phố Trường An (128, 86)"** tọa độ chạy theo nhân vật,
  nút +/− zoom.
- Trái giữa: tab **Nhiệm Vụ / Tổ Đội**, nhiệm vụ
  **[Chính] Bắt Đầu Hành Trình — Tìm gặp Triệu Phu Nhân** (bấm để chạy tới
  Tiệm Thuốc, gặp NPC nhận 100 vàng).
- Trái dưới: **joystick** di chuyển (bảng chat đã bỏ theo yêu cầu).
- Phải: nút **Auto**, 3 nút kỹ năng tròn xanh nhạt (Kiếm khí / Vòng kiếm /
  Hồi máu) và nút đánh kiếm lớn. Cụm button xanh đậm (Tuyệt chiêu / Lướt
  chém / Né / Khinh công / Khóa MT / Trang bị / Xếp hạng / Nhiệm vụ) đã
  **bỏ khỏi index.html** theo yêu cầu (vẫn còn ở các trang vùng; phím tắt
  G/F/Shift/Space/T vẫn dùng được ở map chính) — đã đo bounding box
  0 chồng lấn desktop + mobile 390px, không che minimap/menu dưới.
- Nút **✨ New Game** ở hàng icon trên (và ở `maps.html`) mở thẳng
  `newgame.html`: tạo nhân vật mới, chọn **12 phái võ lâm ngũ hành**
  Kim (Thiếu Lâm, Thiên Vương) · Mộc (Đường Môn, Ngũ Độc, Tiêu Dao) ·
  Thủy (Nga My, Thúy Yên, Đoàn Thị) · Hỏa (Cái Bang, Minh Giáo) ·
  Thổ (Võ Đang, Côn Lôn), mỗi phái có vũ khí/kỹ năng đặc trưng/bonus
  chỉ số, nhập tên + chọn giới tính, xem trước nhân vật đổi màu áo/kiếm
  theo phái. Bắt Đầu vào thẳng Phố Trường An; tên/phái/hệ/màu áo/bonus
  áp dụng ở map chính + 20 vùng, lưu chung localStorage. Tạo mới khi đã
  có nhân vật cấp cao sẽ hỏi xác nhận reset Lv.1.
- Menu dưới: **Nhân Vật / Túi Đồ / Kỹ Năng / Nhiệm Vụ / Bang Hội / Cài Đặt**.
  Mọi panel mở thật: Shop mua bình máu/mài kiếm, Phúc Lợi nhận quà,
  Hoạt Động dịch chuyển ra cổng, Nạp Đầu nhận vàng trải nghiệm (demo,
  không thanh toán thật), Bang Hội gia nhập, Cài Đặt tiếng/zoom.

## Cách chơi

### PC
- **Click chuột xuống đất**: nhân vật chạy tới điểm đó.
- **WASD / phím mũi tên**: di chuyển (tắt Auto).
- **J hoặc Space**: đánh thường · **Q**: Kiếm khí · **E**: Vòng kiếm ·
  **R**: Hồi máu.
- **Lăn bánh xe chuột** hoặc nút **+/−**: zoom 12–58 m (mặc định 50 m).

### Mobile
- **Joystick ảo** trái: di chuyển. **Nút kiếm + 3 kỹ năng** phải: chiến đấu.
- **Auto**: tự tìm và đánh quái gần nhất, bấm lại để tắt.
- **Chụm 2 ngón** hoặc nút **+/−**: zoom. HUD thu gọn khổ 390px,
  cụm nút phải xếp lưới không chồng lấn.

### Combo combat Hồi Ức Thiên Tuyệt (map chính + mọi vùng)
- **Combo liên hoàn**: mỗi đòn trúng +1 combo, hạng **C/B/A/S/SS**
  (10/25/50/100), mốc combo 10/25/50/100/150/200 thưởng vàng + EXP,
  số combo nhảy pop + nhãn chuỗi đòn/kỷ lục; ngừng đánh 3,5 giây combo
  reset, kỷ lục combo được lưu. Kỹ năng trúng cũng nối combo.
- **Chuỗi đòn thường 4 nhịp**: cửa sổ nối đòn 1,25 giây, nhịp nhanh dần,
  sát thương x1/x1,2/x1,45/x1,9, vệt kiếm tím đổi góc/kích thước từng
  nhịp, đòn 4 “Phá Kiếm” kèm vòng kiếm.
- **Thanh nộ + Tuyệt chiêu Vạn Kiếm Quy Tông** (nút ⚡ / phím **G**):
  22 thanh kiếm tím rơi từ trời xuống quanh nhân vật; đầy nộ
  100% mới bấm được, AOE lớn quanh người, hit-stop + rung.
- **Né/lướt** (nút 💨 / **Shift**): lướt 6 m, bất tử 0,5 giây, cooldown 2,2 giây.
- **Lướt chém** (nút 🗡️ / **F**): lao tới mục tiêu gần nhất chém mạnh.
- **Khóa mục tiêu** (nút 🎯 / **T**), **Khinh công** (nút 🪽 / **Space**):
  nhảy cao + tăng tốc 3 giây.
- **Boss AOE vòng đỏ**: boss tung vòng đỏ cảnh báo 1,6 giây tại vị trí bạn —
  chạy ra khỏi vòng hoặc bấm Né là tránh được. Quái thường có đòn **wind-up ⚠️**
  giơ tay 0,55 giây trước khi đánh.
- **Tổ đội giả lập**: 5 người chơi giả lập thỉnh thoảng hỗ trợ đánh quái cùng bạn.
- **Trang bị** (nút 🎒): nâng Kiếm/Áo giáp/Giày bằng vàng, tăng sát thương/
  máu/tốc độ, lưu vào save. **Xếp hạng lực chiến local** (nút 🏆),
  **Nhiệm vụ chuỗi diệt quái** 10/30/60/100/200 (nút 📜) thưởng vàng + EXP.
  Shop, túi đồ, bang hội, nhiệm vụ chính ở map chính giữ nguyên.
- Save cũ (cấp/EXP/vàng) được giữ nguyên, chỉ thêm trang bị/kỷ lục combo/
  tiến trình nhiệm vụ chuỗi.

## Kiểm chứng đã làm (file:// thật, không chỉ HTTP)

Headless Chromium (`--enable-unsafe-swiftshader --no-sandbox`) mở trực tiếp
bằng `file://`: `index.html`, `maps.html`, `maps/zone-01.html`,
`maps/zone-20.html` ở desktop 1280×720 + mobile 390×844 — **44/44 PASS**,
0 console/page error mọi trang: hub đủ 20 card, bấm từ hub vào zone-01,
đánh quái trừ máu, Auto, chat gửi (map chính), boss HP bar hiện khi đánh/ở
gần boss (map chính + zone Lv10/Lv200), LEVEL UP + cột sáng, đồ rớt có cột
sáng + vòng sáng, 5 người chơi giả lập tên+Lv, zoom mặc định 50 m (map chính)
/ 68 m (vùng), khổ 390px không tràn ngang. Ảnh tự xem:
`shots/index-desktop.png`, `shots/index-mobile.png`, `shots/maps-hub-file.png`,
`shots/zone-01-file.png`, `shots/zone-20-file.png`, `shots/index-boss.png`.
Màn hình lỗi tiếng Việt cũng đã kiểm thật (lỗi khởi tạo hiện hướng dẫn mở
bằng Chrome/tải zip thay vì kẹt loading).

Vòng sửa nút vào map + combo combat (2026-12-16): tái hiện đúng lỗi panel —
panel chỉ phục vụ 1 file `maps.html`, bấm vào vùng thì file anh em
`maps/zone-01.html` bị **404/chặn** nên tưởng nút chết. Nay: mở cả thư mục
bằng `file://` hoặc HTTP thì bấm là vào thẳng (hub→zone-01, zone-01→maps,
zone-01→zone-02, zone-02→index, index→maps, desktop + mobile 390px, HTTP
thư mục đầy đủ). Sau đó user yêu cầu bỏ hộp thoại: nay mọi button/link/cổng
điều hướng đều đi thẳng tới trang đích, không bảng trung gian. Kiểm bấm thật
**24/24 PASS** điều hướng ở vòng trước, 0 console error; ảnh tự xem
`shots/maps-button-fix.png`, `shots/direct-map.png`. Combo combat kiểm thật: combo tăng khi đánh liên
tục và reset khi ngừng, khóa mục tiêu, tuyệt chiêu chưa đầy nộ bị khóa/đầy
nộ dùng được và tiêu hết nộ, panel Trang Bị/Xếp Hạng/Nhiệm Vụ mở, khinh
công, lướt chém, boss tung AOE vòng đỏ và né tránh được (HP không giảm),
index mobile chạm mở panel trang bị, không tràn ngang, 0 console error —
**19/19 PASS** (gồm kiểm tuyệt chiêu riêng); ảnh tự xem
`shots/combo-ultimate.png`.

Vòng bỏ button xanh đậm + camera tự xoay + New Game 12 phái (2026-12-16):
kiểm `file://` headless Chromium **38/38 PASS**, 0 console/page error —
index desktop + mobile 390px không còn button xanh đậm trong DOM, nút skill
xanh nhạt + Đánh + Auto bấm thật trừ máu quái, 0 chồng lấn nút, không tràn
ngang; camera tự xoay không thao tác thủ công: giữ D camYaw 0,79→−0,79
đúng sau lưng nhân vật (lệch 0,00), đổi hướng A camYaw −0,79→0,79, zoom
50→45 vẫn hoạt động, zone-01 camera cũng tự xoay và vẫn giữ cụm combo;
newgame đủ 12 phái, lọc từng hệ Kim/Mộc/Thủy/Hỏa/Thổ, tạo nhân vật nữ
Minh Giáo hệ Hỏa vào index đúng tên/phái, bonus công +12/máu +15 áp dụng,
nút New Game có ở index + maps, mobile không tràn ngang. Ảnh tự xem:
`shots/newgame.png`, `shots/newgame-mobile.png`,
`shots/index-no-dark-buttons.png`, `shots/index-no-dark-buttons-mobile.png`.

## Giới hạn thật

- Model low-poly dựng bằng code (primitive + texture canvas), không chi tiết
  như ảnh mẫu vẽ tay; chưa kiểm trên điện thoại thật (FPS SwiftShader trong
  ảnh là máy ảo vẽ CPU, không phản ánh điện thoại).
- Chưa online thật: chat/NPC/bang hội/người chơi giả lập là local mô phỏng, chơi đơn.
- Mỗi trang ~2,8 MB vì nhúng engine inline (điều kiện để mở file trực tiếp);
  zip toàn bộ vì thế nặng hơn bản cũ. Chưa kiểm trên điện thoại thật — mở bằng
  Chrome trên điện thoại, không mở trong panel xem file của app chat.
- Cấp/EXP/vàng lưu localStorage: mở bằng Chrome cùng thư mục thì dùng chung
  giữa các trang; đổi trình duyệt/thư mục thì save không theo.
- Chưa đẩy GitHub.


## Bản Đồ Vùng luyện cấp Lv1–200

Bấm nút **🌍 Bản Đồ Vùng** trên map chính (hoặc mở `maps.html`) để chọn vùng.
20 vùng, mỗi vùng 10 level, cuối mỗi vùng 1 boss (Lv10, 20, ... 200).
Vùng mở khi cấp nhân vật đạt level đầu của vùng; cấp/EXP/vàng lưu chung
(localStorage) giữa Phố Trường An và mọi vùng, lên tối đa Lv200.
Camera các vùng mặc định zoom xa **68 m** (xa hơn map chính 50 m, nhân vật nhỏ hơn),
khoảng zoom 14–84 m. Mỗi vùng có cổng dịch chuyển + nút về Phố Trường An,
vùng trước/sau. Vùng 1 dùng ảnh 2.5D doanh trại hẻm núi làm nền
(`assets/canyon-camp.jpg`); các vùng còn lại nền/vật trang trí procedural theo
chủ đề (trúc, tuyết, sa mạc, dung nham, đảo, nghĩa địa, hoàng cung, ma giới...).

| Vùng | Tên vùng | Quái | Boss | Trang |
|---|---|---|---|---|
| 1 | Hẻm Núi Doanh Trại | Lv1–10 | Sơn Tặc Vương · Lv10 | `maps/zone-01.html` |
| 2 | Rừng Trúc Xanh | Lv11–20 | Trúc Lâm Lão Yêu · Lv20 | `maps/zone-02.html` |
| 3 | Đồng Cỏ Giang Nam | Lv21–30 | Ngưu Ma Vương · Lv30 | `maps/zone-03.html` |
| 4 | Bãi Cát Sông Hoàng | Lv31–40 | Hoàng Hà Thủy Quái · Lv40 | `maps/zone-04.html` |
| 5 | Rừng Thông Tuyết | Lv41–50 | Tuyết Sơn Lang Vương · Lv50 | `maps/zone-05.html` |
| 6 | Đầm Lầy U Minh | Lv51–60 | Đầm Lầy Quỷ Mẫu · Lv60 | `maps/zone-06.html` |
| 7 | Sa Mạc Cát Vàng | Lv61–70 | Sa Mạc Chi Vương · Lv70 | `maps/zone-07.html` |
| 8 | Núi Lửa Dung Nham | Lv71–80 | Hỏa Diệm Ma Quân · Lv80 | `maps/zone-08.html` |
| 9 | Đảo Ngọc Biển Đông | Lv81–90 | Hải Tặc Thuyền Trưởng · Lv90 | `maps/zone-09.html` |
| 10 | Nghĩa Địa Hoang | Lv91–100 | Thi Vương Ngàn Năm · Lv100 | `maps/zone-10.html` |
| 11 | Thung Lũng Hoa Đào | Lv101–110 | Đào Hoa Tiên Tử Hắc Hóa · Lv110 | `maps/zone-11.html` |
| 12 | Hầm Mỏ Cổ | Lv111–120 | Mỏ Cổ Cự Nhân · Lv120 | `maps/zone-12.html` |
| 13 | Cao Nguyên Gió | Lv121–130 | Cao Nguyên Ưng Vương · Lv130 | `maps/zone-13.html` |
| 14 | Rừng Mưa Nhiệt Đới | Lv131–140 | Rừng Sâu Hổ Vương · Lv140 | `maps/zone-14.html` |
| 15 | Thành Cổ Bỏ Hoang | Lv141–150 | Cổ Thành Thủ Hộ Giả · Lv150 | `maps/zone-15.html` |
| 16 | Băng Cung Cực Bắc | Lv151–160 | Băng Cung Nữ Hoàng · Lv160 | `maps/zone-16.html` |
| 17 | Hỏa Diệm Sơn | Lv161–170 | Hỏa Diệm Sơn Thần · Lv170 | `maps/zone-17.html` |
| 18 | Thiên Sơn Tuyết Liên | Lv171–180 | Thiên Sơn Đồng Lão Hắc Hóa · Lv180 | `maps/zone-18.html` |
| 19 | Hoàng Cung Cấm Địa | Lv181–190 | Cấm Địa Đại Nội Tổng Quản · Lv190 | `maps/zone-19.html` |
| 20 | Ma Giới Chi Môn | Lv191–200 | Ma Giới Chi Chủ · Lv200 | `maps/zone-20.html` |

Mỗi trang vùng tự chứa: mở trực tiếp `maps/zone-XX.html` bằng Chrome là vào
ngay vùng đó, không cần server. Boss mỗi vùng có thanh HP lớn trên cùng màn
hình khi bị đánh/ở gần; người chơi giả lập + kiếm tím + LEVEL UP + đồ rớt
phát sáng có ở cả map chính lẫn mọi vùng. Bản 1 file
`galacean-isometric-arpg-1file.html` chỉ chứa map chính Phố Trường An (bản cũ,
giữ nguyên), không chứa 20 trang vùng.
Đóng gói lại sau khi sửa game: `python3 tools/build-inline.py` (trích engine từ
bản 1 file, nhúng inline từng trang, chạy lại không đổi file).

## Màu sắc đậm + shader normal sắc nét (2026-12-17)
- Mọi vật liệu màu phẳng qua `vivid()`: tăng bão hòa ×1.55 + tương phản,
  mái ngói đen sâu, sân đá ấm, cây/ao sen/đèn lồng/áo tươi đậm.
- Texture canvas nâng 512px (đá, ngói, gỗ, tường) kèm **normal map thật**
  (`normalTexture`, sinh Sobel từ height canvas, linear color space,
  intensity 1.3–1.7) + anisotropy 8: mạch đá, gờ ngói, vân gỗ, mạch gạch
  nổi rõ khi zoom gần, mượt khi zoom xa.
- Nắng ấm mạnh hơn, ambient bớt rửa màu, bóng sâu hơn, shadow map High.
- 20 vùng đồng bộ: màu vivid, normal map nền đất, nắng ấm.
- Kiểm `file://` headless desktop + mobile 390px + zone-01: 9/9 PASS,
  0 lỗi console; ảnh `shots/index-color-shader.png` (+ `-mobile`).
