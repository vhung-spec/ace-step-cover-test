# Dark piano

Nhạc piano u buồn, tối (dark piano): bản nhạc gốc viết dưới dạng dữ liệu (`pieces/*.json`), được
`compose.py` phối thành MIDI cho từng nhạc cụ, rồi `render_samples.py` (ở thư mục gốc) phát bằng
nhạc cụ thu thật (VCSL, VSCO 2 CE, đều CC0) và trộn với tiếng phòng.

Mỗi lần đẩy lên nhánh `dark-piano`, Actions **Dark piano** tự dựng lại các bản; bản nghe (MP3
320 kbit/s) nằm ở nhánh `dark-renders`.

| Bản | Giọng, nhịp | Âm thanh |
|---|---|---|
| `dem-mua` (Mưa đêm) | Rê thứ, 66 bpm | Piano đứng tiếng nỉ (felt), hợp âm rải, cello, phòng nhỏ gần tai, tiếng rì nhẹ |
| `dem-mua-hall` | như trên | Piano đứng sáng hơn, hội trường 3,2 giây, để so không gian |
| `bong-ma` (Bóng ma) | Mi thứ (Phrygian), 76 bpm | Grand, ostinato móc tám, chuông trầm, drone, dây và violin |
| `loi-tu-biet` (Lời từ biệt) | Đô thứ, 3/4, 63 bpm | Grand, dây, contrabass, cello hát giai điệu, cao trào |
| `suong-mu` (Sương mù) | La Dorian, 52 bpm | Piano đứng thưa nốt, drone, hội trường rất dài 4,5 giây |

Cách viết một bản (`pieces/*.json`) ghi ở đầu `compose.py`. Tất cả giai điệu đều là sáng tác mới.

## Phong cách "Đêm dịu" (`dem-diu`)

Người dùng chọn bản C3 của vòng thứ tư: chậm (72-84 bpm), tay trái nhẹ (`flow`: một nốt trầm giữ, hai nốt
lắc móc đơn, buông sau một phách, pedal thay mỗi hai phách), piano đứng Yamaha gõ mềm (25 ms), màu tiếng
theo phổ trung bình của các bản mẫu (`EQ_DEM_DIU`), phòng 2,8 giây. Một bản nhạc chỉ cần ghi
`"style": "dem-diu"` cùng nhịp độ, hợp âm và giai điệu; mọi thứ khác lấy từ phong cách.

Vòng năm (người dùng: "bớt chói hơn chút"): D1 đánh giai điệu nhẹ tay hơn, không vượt 64 (chỉ dùng lớp
mẫu mềm nhất của đàn); D2 thêm tối hơn chút từ 630 Hz; D3 giai điệu hòa vào tay trái hơn; "Phố vắng" là
bài mới dài 2 phút 20 theo phong cách này (đánh như D1).

Người dùng chọn **D2** ("D2 ổn"): phong cách `dem-diu` giờ là C3 đánh nhẹ tay (giai điệu 38-60, không vượt 64)
và tối hơn chút từ 630 Hz (`EQ_DEM_DIU`; `EQ_C3` là màu tiếng của C3). D1 và D3 giữ màu tiếng C3 như lúc nghe.
App chơi phong cách này y hệt (gói `bokin_music/dark` trên nhánh của app): cùng nốt, cùng màu tiếng.

Người dùng muốn nghe rõ trên loa điện thoại và chọn **H3** ("H3 nghe rõ nhất"): `dem-diu` giờ là D2 với màu tiếng
H3 (bớt 125-400 Hz, thêm lại 1,2-2,5 kHz; trên 3 kHz vẫn tối như D2), piano hẹp hơn (0,7), ít vang hơn (0,65), to
-14 LUFS (mức YouTube). Đo qua loa điện thoại ảo: D2 nhỏ đi 9,1 dB, H3 6,2 dB; gộp hai kênh mất 2,5 so với 1,8 dB.
D1, D2, D3 giữ cách trộn cũ như lúc nghe.

## Đàn mô phỏng (vòng 10)

Người dùng: "tôi muốn dùng tiếng mô phỏng thay vì tiếng thu âm thật". `piano_model.py` tạo cây đàn bằng phép tính, không
dùng bản thu âm nào: mỗi nốt là các họa âm của dây đàn (hơi giãn như dây thật), búa nỉ (càng gõ mạnh càng sáng), tấm nỉ
che dây, thùng đàn đứng (ít phát âm dưới ~180 Hz, mỗi tần số đáp lại một khác), hai-ba dây một phím lệch nhau chút ít,
tiếng tắt hai chặng, tiếng búa và thùng gỗ. Nó ghi thành mẫu FLAC + tệp SFZ ngay khi dựng (Actions, bước "Modelled
pianos"), nên `render_samples.py` chơi nó như mọi nhạc cụ khác; không mẫu nào được lưu vào repo.

Chỉnh cho khớp: búa, nỉ và thùng đàn được dò (bình phương tối thiểu trên họa âm H2-H6 từng nhóm phím) theo tiếng H3
người dùng đã chọn và theo giai điệu của bản mẫu (H2 thấp hơn H1 khoảng 23 dB, H3 khoảng 42 dB); độ tắt theo bản mẫu
(họa âm cơ bản của giai điệu nhỏ đi 3-6 dB sau 250 ms).

| Bản | Đàn | Khác gì |
|---|---|---|
| `m1-mo-phong` | `model` | Sát H3: cùng màu tiếng, cùng cách chơi I3 |
| `m2-mo-mang` | `model-dream` | Mơ màng: dây lệch nhau rõ hơn (lung linh chậm), các dây khác ngân theo, vang dài 3,6 giây |
| `m3-ni-gan` | `model-close` | Nỉ, gần tai: nghe tiếng búa nỉ và thùng gỗ, phòng nhỏ |
| `m4-pho-vang` | `model` | Phố vắng (I4) trên đàn M1 |

Người dùng chọn **M2** ("hãy làm theo M2"): phong cách `dem-diu` giờ là M2: đàn mô phỏng `model-dream`, chơi như người
(I3: `human` 1.0 + `vary`), gõ mềm 45 ms, rộng 0,85, vang 3,6 giây (0,85). Các bản trước dùng `dem-diu` được ghim sang
`dem-diu-h3` (đàn thu âm qua màu tiếng H3), nên vẫn đúng như lúc nghe (đã kiểm tra: 24 bản, MIDI và mix.json không đổi
một byte). App chơi phong cách này y hệt: cùng nốt (Thư cuối của app = M2 từng byte MIDI), cùng mẫu tiếng đàn.

## Bài mới (vòng 11)

Người dùng: "hãy sáng tác thêm các bài hát khác". Năm bài mới theo `dem-diu` (đàn mô phỏng M2, chơi như người), sáng tác
mới hoàn toàn, mỗi bài một giọng chưa có trong app, dài 2:18-2:40, qua kiểm tra của app (không lỗi, không nốt chỏi):

| Bài | Giọng, nhịp | Nét riêng |
|---|---|---|
| `hien-mua-cu` (Hiên mưa cũ) | Si thứ, 74 bpm | Một nốt gõ hai lần như giọt mưa; cao trào lên Đô thăng 6 |
| `ru-suong` (Ru sương) | Mi thứ, nhịp ba, 72 bpm | Lời ru đung đưa; đoạn giữa sáng màu Sol trưởng, hai lượt |
| `do-khuya` (Đò khuya) | Đô thăng thứ, 76 bpm | Hợp âm rải đi lên như mái chèo; cao trào có giai điệu đôi quãng tám |
| `vang-trang-mong` (Vầng trăng mỏng) | Si giáng thứ, 70 bpm | Chậm, thưa, nốt dài; hợp âm Napoli (Đô giáng) trước lần kết cuối |
| `khoi-bep-chieu` (Khói bếp chiều) | Sol thứ, 78 bpm | Hợp âm rải lên Si giáng 5; đoạn giữa ấm (Si giáng trưởng); cao trào đôi quãng tám |

Tiếng rè ở nốt cao: người dùng nghe các bài (file MP3 128 kbit/s) bằng tai nghe và vẫn thấy rè ở cả bốn bài có nốt
cao (Hiên mưa cũ, Ru sương, Đò khuya, Khói bếp chiều). Cùng đoạn cao trào Hiên mưa cũ ở 320 kbit/s, bốn cách (đàn như
bây giờ, đàn thu âm, nốt cao đầy tiếng hơn, nốt cao yên hơn) thì cả bốn đều không rè. Nốt cao của đàn mô phỏng gần như
một âm đơn, hai bên tai hơi lệch pha nhau: MP3 128 kbit/s nén phần đó kém, tai nghe lộ ra. Nên các bài giờ được đăng ở
320 kbit/s (đúng như app lưu), đàn không đổi.

Nhưng file 320 kbit/s vẫn rè. Nguyên nhân thật: sfizz 1.2.3 phát mỗi nốt lệch 1 mẫu cho tới hết khối 1024 mẫu đầu
tiên của nốt rồi nhảy về; cú nhảy là tiếng "tách" 13-23 ms sau đầu nốt, rõ ở nốt cao gần như âm thuần (các đoạn thử dựng
trong phiên, không qua sfizz, thì không có). `render_samples.py` giờ cho sfizz chạy khối 32 mẫu (`BLOCK`): người dùng
nghe lại, "đã hết rè".

## Bài mới (vòng 12)

Người dùng: "hãy sáng tác thêm 5 bài mới nghe lạ hơn, bpm khác biệt hơn". Năm bài mới theo `dem-diu` (đàn mô phỏng
M2, chơi như người), sáng tác mới hoàn toàn, tốc độ trải từ 50 đến 112 bpm, mỗi bài một kiểu tay trái và một màu hòa âm
lạ hơn vòng 11. Qua kiểm tra của app (không lỗi, không nốt chỏi). App hiện chỉ nhận Đêm dịu từ 70 đến 84 bpm: bài nào
được chọn vào app thì phải nới khoảng đó.

| Bài | Nhịp độ, nhịp | Lạ ở đâu |
|---|---|---|
| `chuong-chua-xa` (Chuông chùa xa) | 50 bpm, 4/4 | Rê điệu thức (giai điệu ngũ cung, không có nốt dẫn), tay trái rải rồi giữ như tiếng chuông, tiếng ù trầm ở đầu và cuối |
| `guong-vo` (Gương vỡ) | 63 bpm, 3/4 | Đô thăng thứ trượt sang hợp âm cách một quãng ba (C#m-Am, C#m-Fm), giai điệu cong từ Đô thăng sang Đô |
| `song-khong-ten` (Sông không tên) | 80 bpm, 4/4 | Fa thăng Dorian (F#m-B, nốt Rê thăng), đoạn giữa tối lại về D, đoạn cuối nâng lên một cung (Son thăng Dorian) |
| `buoc-chan-tren-gac` (Bước chân trên gác) | 96 bpm, 4/4 | La thứ trên nốt La giữ dưới Si giáng (Phrygian), giai điệu từng bước và khoảng lặng trên nhịp tim, rồi vòng lặp xoay |
| `den-long-tat` (Đèn lồng tắt) | 112 bpm, 3/4 | Mỗi ô một hợp âm nên trôi chậm; Son thứ với bè trong tụt dần (Gm, Gm(maj7), Gm7, Gm6) |

## Tiếng đàn phong phú hơn (vòng 13)

Người dùng: "tôi muốn thay đổi tiếng piano khác để nghe phong phú hơn". Bốn cây đàn mô phỏng mới (`piano_model.py`),
cùng gốc M2, mỗi cây giàu theo một kiểu; cùng chơi Thư cuối như M2 (cùng nốt, cùng cách chơi, cùng phòng). Đo trong
phiên: phần 1,5-4 kHz (độ giàu âm bồi) so với cả tiếng; M2 -41,7 dB, các bản mẫu của người dùng -36 đến -45.

| Bản | Đàn | Khác M2 | 1,5-4 kHz | Loa điện thoại |
|---|---|---|---|---|
| `p1-grand-am` | `model-grand` | Grand ấm: trầm đầy hơn (thùng đàn từ 110 Hz), nhiều âm bồi hơn, ngân dài, rộng hơn | -34,8 | -5,8 dB |
| `p2-trong` | `model-clear` | Trong: búa cứng hơn, đầu nốt sáng rồi dịu trong 45 ms, màu theo lực tay; sáng nhất | -32,3 | -5,8 dB |
| `p3-ngan-vang` | `model-bloom` | Ngân vang: các dây khác ngân theo to hơn, ngân rất dài | -35,9 | -5,6 dB |
| `p4-go-am` | `model-wood` | Gỗ ấm: gần tai, nghe tiếng búa nỉ và gỗ, mỗi nốt một màu riêng | -36,8 | -5,4 dB |

## Mười bài trên ba tiếng đàn (vòng 14)

Người dùng giữ cả ba tiếng đàn P1, P3, P4 ("giữ cả 3 trong app") và nhờ: "tổng hợp lại 10 bài đã sáng tác và phối lại
theo các kiểu tiếng đàn khác nhau, mỗi kiểu bạn hãy tự lựa chọn 1 kiểu tiếng phù hợp", gửi WAV và MP3. Mỗi bài của vòng
11-12 giờ chơi trên một cây (`"piano"` trong bài; nốt, cách chơi, phòng như cũ):

| Tiếng đàn | Bài | Vì sao |
|---|---|---|
| Ngân vang (`model-bloom`) | Hiên mưa cũ, Vầng trăng mỏng, Chuông chùa xa | nốt dài, cần khoảng vang: mưa, trăng, chuông |
| Gỗ ấm (`model-wood`) | Ru sương, Khói bếp chiều, Sông không tên | gần, mộc: lời ru, bếp nhà, dân ca |
| Grand ấm (`model-grand`) | Đò khuya, Gương vỡ, Bước chân trên gác, Đèn lồng tắt | cần trầm đầy và cao trào đôi quãng tám, nhịp tim ở bè trầm |

Workflow giờ đăng thêm bản không nén (FLAC 16-bit) của các bài trong lượt chạy; lượt sau chỉ giữ MP3.

## Phong cách "Mờ ảo" (vòng 15)

Người dùng gửi một bản mẫu mới: "tiếp theo tôi muốn phối nhạc kiểu như này, màu sắc nhạc cụ kiểu như này". Bản mẫu chỉ
được nghe và đo trong máy làm việc (không có ở đây); học âm thanh, không chép giai điệu hay bản phối. Đo được: Mi thứ,
có màu giảm; tiếng dồn ở quãng giữa (quãng tám Đô 4 mạnh nhất), ít trầm; hai bên rất rộng; nốt tắt nhanh hơn (11 dB
một giây, các bài Đêm dịu 8); âm bồi thứ hai yếu, các âm bồi cao xuống chậm, máy nhận ra "piano" và "electric piano";
ở các đoạn dâng lên có một lớp hai nốt rung đổi nhanh (9-14 lần một giây).

Làm ở đây: đàn mô phỏng `felt-glass` (phím kính: piano nỉ có thêm "chuông" của đàn phím điện, âm bồi khớp bản mẫu trong
3 dB), lớp `tremolo` (hai nốt của hợp âm ngay trên giai điệu rung đổi theo nốt móc kép, rất nhẹ), phong cách `mo-ao`
(giai điệu thấp quanh G3-E5, tay trái nhẹ, cắt bớt trầm, rộng hơn, phòng ngắn hơn). Đo bài thử so với bản mẫu (trầm /
ấm / thân / sáng / không khí, dB): -6,0 / -1,8 / -10,6 / -39,3 / -53,3 so với -10,8 / -0,8 / -11,2 / -35,8 / -49,8; loa
điện thoại mất 4,1 dB.

| Bài | Giọng, nhịp | Nét riêng |
|---|---|---|
| `mua-tren-kinh` (Mưa trên kính) | Mi thứ, 104 bpm | Giai điệu nốt trắng nên nghe chậm một nửa; A#dim7, F#m7b5, bè trầm đi xuống E-D-C |
| `den-duong-khuya` (Đèn đường khuya) | Si thứ, 96 bpm | E#dim7, C#m7b5; bè trầm B-A-G |
| `thu-chua-gui` (Thư chưa gửi) | Son thứ, 84 bpm, nhịp ba | Mỗi ô một hợp âm; C#dim7, Am7b5 |

Người dùng: "tôi nghe chưa giống phong cách bài mẫu, hãy phân tích kĩ những nhạc cụ được dùng trong bài mẫu". Phân tích
từng lớp (nhận dạng riêng phần trầm, giữa, cao, hai bên, phần gõ, phần ngân): chỉ có đàn phím (piano pha màu đàn phím
điện); "chuông" ở dải cao và "nhịp tim" ở dải trầm đều là chính cây đàn (các bài piano khác cũng được nhận như vậy; tiếng
trầm luôn đi cùng nốt đàn); không có dây, pad, trống, tiếng mưa hay tiếng xì nền. Chỗ khác là cách đặt nốt: trầm sâu
(80-100 Hz) nhưng khoảng 130-250 Hz thưa, sáng ở 1,3-1,6 kHz, tay trái chơi nhiều hơn giai điệu. `mo-ao` giờ: tay trái
`open` (một nốt trầm sâu giữ, hợp âm rải cách trên nó một quãng tám trở lên), cân bằng tiếng theo bản mẫu (giảm
130-250 Hz, thêm 1,3-2 kHz, bỏ cắt trầm), phòng ngắn hơn (2,2 s, 0,5). Phổ dài hạn lệch bản mẫu 3,1 dB rms (trước 4,5).

## Mờ ảo trên tiếng C5, thêm oboe nền (vòng 16)

Đo độ giống bản mẫu bằng CLAP (máy nghe nhạc mã nguồn mở của LAION): các bài cũ trên đàn Kawai thu âm (C5 0,877) gần bản
mẫu hơn đàn mô phỏng (0,54-0,64). Người dùng nghe thử: "tôi thích bản c5 hơn, và dùng thêm nhạc cụ oboe làm nền".

Làm ở đây: `mo-ao` giờ là tiếng của C5 (đàn Kawai của VCSL, màu tiếng mẫu một nửa, phòng 2,8 s, tay trái `flow` nhẹ, chơi
đều), cộng lớp `oboe`: oboe của VSCO 2 CE (CC0, tải khi thu, không lưu ở đây) ngân mỗi hợp âm một nốt dài, chọn nốt màu
của hợp âm (quãng ba, sáu, bảy; không phải nốt gốc hay quãng năm khi được), gần nốt trước, giữ qua các hợp âm có chung
nốt (tối đa hai ô nhịp và 7 giây: mẫu thu bị cắt khi còn kêu), không bao giờ cách giai điệu một cung hay nửa cung; nằm
dưới giai điệu khi có chỗ (từ Đô 4), không thì ở trên. Oboe vào sau hợp âm của đàn một móc đơn, như lời đáp. Thu nguyên
bản, oboe sáng nhất bản nhạc (thêm 16-17 dB ở 1,2-5 kHz so với chỉ có đàn): giờ được làm tối như tiếng C5 (đường EQ_C3,
mức 0,75), nhỏ hơn lớp nền 3 dB, còn thêm 9 và 3 dB. Ba bài vòng 15 nâng giai điệu một quãng tám (`melody_shift`: 12),
đến chỗ giai điệu C5 nằm, để oboe nằm ấm phía dưới; bỏ lớp `tremolo`. Tiếng cũ giữ tên `mo-ao-glass`.

| Bản thử Mưa trên kính | Độ giống bản mẫu (CLAP) |
|---|---|
| Chỉ đàn C5, giai điệu thấp | 0,738 |
| Thêm oboe như thu (sáng) | 0,648 |
| Oboe tối (EQ_C3 0,6 / 0,9), nhỏ hơn 3 dB | 0,693 / 0,707 |

Oboe làm bài khác bản mẫu hơn (bản mẫu không có oboe): đó là lựa chọn của người dùng, không phải để giống bản mẫu.

## Không đệm đều, oboe mô phỏng (vòng 17)

Người dùng: "tôi muốn không có tiếng piano đệm đều phía dưới, tiếng oboe dùng loại mô phỏng".

- Đàn chỉ chơi giai điệu (`texture` `none`; pedal vẫn giữ từng hợp âm), vẫn tiếng C5.
- Oboe mô phỏng (`dark/oboe_model.py`, không dùng bản thu): mỗi nốt là các âm bồi của một lưỡi gà, mạnh yếu theo số đo
  trên oboe của VSCO (24 âm bồi đầu của từng nốt thu, nốt ở giữa lấy giữa hai nốt gần nhất; cao hơn theo đường bao phổ
  của oboe: mạnh nhất 300 Hz-1,3 kHz, tụt 15 dB ở 1,6 kHz, 30 dB ở 2 kHz). Âm bồi đọc theo tần số đang rung nên rung
  giọng đổi cả màu tiếng như oboe thật; rung 5 lần/giây, ±7 cent, bắt đầu sau khi nốt đã đứng; mỗi âm bồi tự dao động
  nhẹ (±1 dB); hơi thở 42 dB dưới tiếng. Nốt dài tới 15 giây, không phải thổi lại.
- Đo bằng CLAP (máy nghe nhạc mã nguồn mở), bỏ phần dưới 150 Hz (tiếng ù của micro): oboe mô phỏng giống oboe thu
  0,72-0,74 (chỉ theo đường bao phổ 0,64; hai cách thổi của chính oboe thu với nhau 0,89). Thêm hơi thở, rung cao độ
  nhanh, vào nốt chậm hơn hay thêm phòng đều làm kém đi.
- Hai oboe (`oboe_voices`: 2): oboe thứ nhất như vòng 16 (nốt màu của hợp âm, dưới giai điệu); oboe thứ hai thấp hơn nó
  một quãng ba tới quãng sáu, ưu tiên nốt gốc hay nốt trầm của hợp âm (không còn tay trái, nó giữ chân hòa âm), nhỏ hơn
  2 dB, lệch sang trái. Có oboe từ ô nhịp đầu tới hết bài.
- Mức: không còn tay trái, đặt 15 và 17 dB dưới đàn thì oboe chỉ thêm 1 dB vào bản nhạc, gần như không nghe thấy; giờ
  7 và 9 dB dưới đàn (thêm 3-5 dB ở 1,2-2,5 kHz).
- Tiếng vòng 16 giữ tên `mo-ao-c5`.

## Piano, cello, viola (vòng 18)

Người dùng: "hãy thử piano + cello + viola: piano chơi chính, cello đáp câu, viola chỉ giữ nền mỏng". Ba bài vòng 17 giữ
nguyên giai điệu, thêm bản `-day` (dây) theo phong cách `mo-ao-day`:

- Piano: tiếng C5, chỉ chơi giai điệu (không đệm đều).
- Cello (`cello-answer`, bè cello của VSCO 2 CE, CC0; thư viện không có cello đơn): chỗ giai điệu ngân từ ba phách trở
  lên hay nghỉ từ một phách, cello đáp vào khoảng trống đó (từ phách thứ hai của nốt ngân, hay chỗ nghỉ, tới nốt kế của
  giai điệu): nhắc lại tối đa ba nốt cuối của câu, thấp một hay hai quãng tám (quanh Son 3), mỗi nốt một phách, nốt cuối
  ngân sang câu sau một phách; cứ một lần nhắc lại thì lần sau lật ngược (bước đi soi gương, giữ trong giọng của bài).
  Nốt cuối là nốt của hợp âm; không nốt nào cách giai điệu nửa cung. Tối đa một lần đáp mỗi hai ô nhịp. Đoạn không có
  giai điệu (mở đầu, kết) cello giữ nốt trầm của hợp âm. 6 dB dưới đàn khi chơi.
- Viola (`viola-pad`): một bè mỏng, nốt màu của hợp âm, dưới giai điệu, tránh cả giai điệu và cello, 10 dB dưới đàn.
  Mẫu viola nhẹ có tiếng xì (35-42 dB dưới nhạc ở chỗ lặng): lọc bớt trên 2 kHz (`violas-dark`), còn 47-50 dB.

## Tam tấu: đàn Salamander và bài "Hồi âm" (vòng 19)

Người dùng: "tiếng piano chưa phù hợp, hãy chọn tiếng piano phù hợp hơn và sáng tác 1 bài mới phù hợp kiểu phối".

- Chọn đàn: bài mới thu với bốn cây đàn, cùng cello và viola, rồi hỏi CLAP. Cả bốn được nghe là "a sad piano trio with
  cello and viola". Salamander Grand (Yamaha C5 của Alexander Holm, CC-BY 3.0) ít "dull, muffled" nhất (0,363; Steinway
  0,373, Kawai thu nguyên 0,420, Kawai qua màu C5 0,442), ít "synth pad" nhất (0,467; 0,476, 0,532, 0,542), gần "a high
  quality classical recording" nhất so với "a low quality MIDI rendering" (0,187 với 0,201; Steinway 0,199 với 0,211;
  Kawai 0,207 với 0,265 và 0,227 với 0,298). Kawai thu nguyên còn xì (39 dB dưới nhạc). Phong cách mới `tam-tau`:
  Salamander, chơi như người (tempo thở theo câu), cello đáp câu, viola nền mỏng; tiếng thả phím và tiếng pedal của
  đàn bỏ đi. `mo-ao-day` giữ như vòng 18.
- Bài mới `hoi-am` (Hồi âm): Rê thứ, 72 bpm. Mỗi câu hai ô nhịp, kết bằng một nốt ngân ba phách và một phách nghỉ, chỗ
  cho cello đáp (lần đầu: ba nốt thở dài F-E-D nhắc lại thấp hai quãng tám). Đoạn giữa cao hơn một quãng ba trên F và
  C/E, piano chơi quãng ba, quãng sáu ở đỉnh. Mở và kết bằng hợp âm rải của piano, cello giữ nốt trầm.
- Cello không còn lặp một nốt hai lần liền trong câu đáp (vòng 18 có chỗ A3 A3 A3).
- Trong máy làm việc, đàn Salamander được chơi qua một bản SFZ phẳng (mở #define, #include, chỉ nhóm nốt, amp_veltrack
  27 như bản gốc đặt); trên GitHub, sfizz chơi bản gốc.

## Tiếng piano trầm hơn, giống keyboard (vòng 20)

Người dùng: "tôi muốn tiếng piano trầm hơn nghe giống keyboard hơn". "Hồi âm" thu lại với ba cách, cùng cello và viola:

| Cách | CLAP: "a warm, deep, dark piano" | Giống bài mẫu (CLAP) |
|---|---|---|
| Salamander như vòng 19 | 0,578 | 0,746 |
| K1: Rhodes (jRhodes3d, 1977 Rhodes Mark I), cao trên 4 kHz dịu bớt | 0,593 | 0,732 |
| K2: Salamander kiểu đàn keyboard: ấm hơn dưới 400 Hz, tối từ 1,2 kHz (`EQ_KEYS`), hẹp hơn, chút chorus, gõ trong khoảng lực hẹp hơn | 0,610 | 0,769 |
| K3: K2 với Rhodes chơi chồng, 4 dB dưới đàn (`piano_layer`) | 0,637 | 0,815 |

Rhodes riêng được nghe rõ nhất là "a Rhodes electric piano", nhưng với dây thì thành "piano with a synth pad". K3 thành
phong cách `tam-tau-phim`; "Hồi âm" giờ dùng nó. jRhodes3d: dùng tự do trong nhạc; mẫu thu (CC BY-NC 4.0) chỉ tải khi
thu, không lưu ở đây.

## Bốn bài mới cho `tam-tau-phim` (vòng 21)

Người dùng chọn K1 (piano tối kiểu keyboard, Rhodes chơi chồng): "tôi thích bản 1, hãy sáng tác thêm". Bốn bài mới, viết
cho kiểu hỏi-đáp: câu nào cũng kết bằng một nốt ngân (hay ngân rồi nghỉ) để cello đáp; mở và kết bằng hợp âm rải.
Bản thu "Hồi âm" trên GitHub (sfizz thật) và bản thu trong máy làm việc giống nhau 0,999 (CLAP).

| Bài | Giọng, nhịp | Nét riêng | CLAP "a warm, deep, dark piano" |
|---|---|---|---|
| `ngo-nho` (Ngõ nhỏ) | La thứ, 66 bpm | Nốt cảm Son# ngân trên E7 cho cello đáp; đoạn giữa Đô trưởng, piano chơi quãng bốn, quãng ba ở đỉnh; F#m7b5, Dm6 | 0,646 |
| `ben-vang` (Bến vắng) | Fa thứ, nhịp ba, 80 bpm | Câu bốn ô, ô cuối ngân trọn, câu sau vào sau một phách nghỉ: cello đáp qua vạch nhịp; đoạn giữa La giáng trưởng hát hai lần | 0,639 |
| `chuyen-tau-dem` (Chuyến tàu đêm) | Fa thăng thứ, 92 bpm | Giai điệu móc đơn như bánh xe trên ray, dừng mỗi hai ô cho cello; đoạn giữa La trưởng hai lần, lần sau qua E7 | 0,642 |
| `mua-dong-nam-ay` (Mùa đông năm ấy) | Si giáng thứ, 60 bpm | Chậm nhất, giai điệu thấp hơn (Fa 4 tới La giáng 5, Rê giáng 6 ở đỉnh); Ebm6, Gbmaj7 | 0,630 |

## Bốn bài nữa, mỗi bài một cách mở đầu (vòng 22)

Người dùng: "hãy sáng tác thêm vài bài kiểu này nhưng hơi khác đi chút, đoạn mở đầu khác nhau". Vẫn `tam-tau-phim`.
Mới: `melody_on: cello` cho một đoạn, cello hát giai điệu của đoạn đó (viết ở giọng cello), piano để trống hay chỉ
chơi kết cấu của đoạn. Cello hát dùng `cellos-dark` (cắt từ 3 kHz: mẫu nhẹ có tiếng xì, 38-39 dB dưới nhạc ở chỗ lặng,
giờ 43-45). 69 bài cũ soạn ra y hệt như trước.

| Bài | Giọng, nhịp | Mở đầu | Khác thêm |
|---|---|---|---|
| `gio-lanh` (Gió lạnh) | Đô thứ, 70 bpm | Cello hát chủ đề một mình, viola nền, chưa có piano (4 ô) | Piano nhắc lại chủ đề cao hơn hơn một quãng tám; đoạn giữa Mi giáng trưởng lên tới Mi giáng 6 |
| `dong-ho-cu` (Đồng hồ cũ) | Son thứ, 76 bpm | Piano một mình gõ "tích tắc" (Rê, Si giáng đổi nhau từng móc đơn) như đồng hồ cũ (2 ô) | Kết bài gõ lại tiếng đồng hồ, cello đáp |
| `mat-ho-dem` (Mặt hồ đêm) | Mi giáng thứ, nhịp ba, 69 bpm | Chỉ dàn dây: cello giữ nốt trầm, viola một bè chậm (4 ô), piano vào sau | Đoạn giữa Son giáng trưởng hát hai lần |
| `ngay-xa` (Ngày xa) | Mi thứ, 84 bpm | Không có đoạn mở: hai nốt dạo của piano rồi vào thẳng giai điệu | Đoạn giữa đổi vai: cello hát, piano rải hợp âm; rồi piano hát lại cao hơn, cello đáp |

## Hai bài nữa, đủ mười bài cho `tam-tau-phim` (vòng 23)

Người dùng: "hãy sáng tác thêm 2 bài nữa cho đủ 10 bài" (bốn bài vòng 21, bốn bài vòng 22, hai bài này). Mới:
`melody_on: viola` (viola hát một đoạn, trên `violas-dark`: cắt ở 3 kHz thì tiếng xì của viola lộ ra ở đoạn mở đầu, 41 dB
dưới nhạc; cắt ở 2 kHz còn 47) và lớp `cello-pizz` (cello gảy dây: nốt trầm của hợp âm ở phách một, quãng tám nửa phách
sau phách hai, quãng năm ở phách cuối, như giọt nước). 73 bài cũ soạn ra y hệt.

| Bài | Giọng, nhịp | Mở đầu | Khác thêm |
|---|---|---|---|
| `trang-khuyet` (Trăng khuyết) | Si thứ, 66 bpm | Viola hát chủ đề một mình, cello đáp từng câu (4 ô) | Piano nhận chủ đề ở đúng cao độ đó, trầm và ấm, rồi lên một quãng tám; kết bài viola hát lại câu cuối một mình |
| `giot-dem` (Giọt đêm) | Đô thăng thứ, 74 bpm | Cello gảy dây một mình như giọt nước rơi (2 ô) | Giai điệu kiểu mới: một nốt gõ hai lần rồi đi xuống (Mi-Mi-Rê#-Đô#); kết bài tiếng gảy trở lại |

## Kiểu phối mới 1: piano + viola, `song-tau` (vòng 24)

Người dùng: "hãy chuyển sang sáng tác các bài theo kiểu phối mới: 1. Piano + viola: Piano chơi giai điệu thưa; viola kéo
những nốt trung trầm, chỉ xuất hiện cuối câu".

- Piano: tiếng đàn người dùng chọn (Salamander làm tối kiểu keyboard, Rhodes chơi chồng), giai điệu thưa (hai, ba nốt
  một ô, ô thứ tư mỗi câu ngân dài), dưới nó chỉ một nốt trầm nhẹ mỗi hợp âm (`texture` `deep`, giữ nguyên khi hợp âm
  lặp lại).
- Viola (`viola-end`): chỉ vào ở cuối câu (ô cuối của mỗi bốn ô, và ô cuối mỗi đoạn), từ phách hai: một nốt dài giọng
  trung trầm (Rê 3 tới Mi 4), nốt của hợp âm (ưu tiên nốt gốc, quãng ba), gần nốt trước nhưng không lặp nốt vào lần
  trước, không cách giai điệu nửa cung; ngân sang phách đầu câu sau rồi chuyển sang nốt gần nhất của hợp âm mới hai
  phách và dừng. 8 dB dưới đàn.
- Màu viola: làm tối ở 2 kHz và vào chậm (0,3 s) thì CLAP nghe là "piano with a synth pad" (85-95 %); để màu thu nguyên
  (lọc 6 kHz như dàn dây khác, vào 80 ms) thì "a piano and viola duet" đứng đầu ở ba bài, tiếng xì vẫn 47-56 dB dưới nhạc.
  Cả bốn bài: "a sparse, slow piano melody with long silences" 100 %, "a warm, deep, dark piano" 0,64-0,65.

| Bài | Giọng, nhịp | Độ dài |
|---|---|---|
| `o-cua-so` (Ô cửa sổ) | La thứ, 60 bpm | 2:29 |
| `phong-trong` (Phòng trống) | Son thứ, nhịp ba, 60 bpm | 2:17 |
| `canh-cua-khep` (Cánh cửa khép) | Mi thứ, 56 bpm, thưa nhất | 2:39 |
| `dem-khong-ngu` (Đêm không ngủ) | Fa thứ, 64 bpm | 2:20 |

## Kiểu phối Claude đề xuất: "Kể chuyện", `ke-chuyen` (vòng 25)

Người dùng: "bạn hãy tự sáng tác những bản khác hay hơn, phối theo kiểu bạn đề xuất". Đề xuất: mỗi bài là một câu chuyện
có cung bậc, nhạc cụ vào dần rồi rút dần: piano kể một mình (một nốt trầm nhẹ mỗi hợp âm); cello vào (một bè thứ hai chậm,
`cello-counter`: nốt màu của hợp âm, mỗi hợp âm một nốt dài, A2-C4; hay lời đáp từ xa, `cello-answer`); cao trào có dàn dây
giữ hợp âm (`strings`) và piano rải hợp âm (`blocks`, chỉ ở cao trào); rồi lắng về piano một mình, viola chỉ ở cuối câu.
Hợp âm cuối gõ nhẹ (`ending_velocity` 38, mặc định 52: ở 52 nó to hơn đoạn lắng trước nó 5 dB, giờ 1-2 dB).

Giai điệu viết kỹ hơn: mỗi bài một mô-típ riêng, được phát triển (nhắc lại cao hơn một bậc, biến thành đường leo ở cao
trào) và một đỉnh rõ ràng.

| Bài | Giọng, nhịp | Mô-típ | Cung bậc (dB theo đoạn) |
|---|---|---|---|
| `nguoi-o-lai` (Người ở lại) | La thứ, 63 bpm, bè trầm "lament" A-G-F-E | Tiếng thở dài đi xuống E-D-C-B về A, câu đáp đi lên tới F; cao trào leo tới Rê 6, Esus4 về E | -25, -22, -17, -24, -22 |
| `khuc-ru-muon` (Khúc ru muộn) | Mi thứ, nhịp ba, 66 bpm | Leo theo hợp âm B-E-G rồi tựa xuống một bậc (F#-E; G-F# trên B7) | -26, -23, -18, -17, -25, -24 |
| `tieng-goi-xa` (Tiếng gọi xa) | Son thăng thứ, 68 bpm | Tiếng gọi: một nốt gõ hai lần rồi nhảy lên quãng sáu (D#-D#-B), cello đáp từ xa | -25, -23, -17, -25, -24 |

CLAP: cả ba "a piano with cello and strings", "sad, emotional, cinematic piano music", "a warm, deep, dark piano".

## Bảy bài "Kể chuyện" nữa, đủ album mười bài (vòng 26)

Người dùng: "tôi thích 3 bài mới bạn làm", rồi "làm luôn 7 bài cho đủ album". Cùng kiểu `ke-chuyen`, mã không đổi (chỉ thêm
bài). Mỗi bài một mô-típ và một cung bậc riêng, để mười bài nghe liền không lặp: cao trào sớm rồi lắng dài
(`chiec-ghe-trong`), cao trào để dành tới cuối (`con-duong-ve`), cello hát đoạn giữa (`buc-anh-cu`, `melody_on: cello`, viola
mỏng phía trên), viola hát và cello đáp (`loi-hua`), không có cao trào dàn dây (`loi-chua-noi`), và một bài chuyển sang giọng
trưởng ở cuối (`truoc-binh-minh`), kết trưởng duy nhất của album. Giọng thứ khác nhau, ba bài nhịp ba trong mười, 56-72 bpm.

| Bài | Giọng, nhịp | Mô-típ | Cung bậc (dB theo đoạn) |
|---|---|---|---|
| `buc-anh-cu` (Bức ảnh cũ) | Đô thứ, 62 bpm | Một nốt lay động (G-Ab-G) rồi vút lên; đoạn giữa cello hát giai điệu riêng, piano nhận lại nó ở cao trào | -24, -22, -23, -17, -23, -21 |
| `con-duong-ve` (Con đường về) | Si thứ, nhịp ba, 70 bpm | Bước chân đi lên ba bậc rồi nhảy quãng sáu; cao trào để dành tới cuối, bước nhảy thành quãng tám | -23, -20, -20, -16, -23, -21 |
| `loi-chua-noi` (Lời chưa nói) | Fa thăng thứ, 58 bpm | Một nốt, một phách lặng, rồi mới cất lên; không cao trào dàn dây, kết treo trên F#m(add9) | -19, -18, -18, -19, -17 |
| `chiec-ghe-trong` (Chiếc ghế trống) | Son thứ, nhịp ba, 60 bpm | Mở và kết bằng cello gảy như nhịp tim; rơi quãng sáu rồi leo ba bậc; cao trào sớm (đoạn hai), lắng dài | -22, -22, -17, -23, -22, -22 |
| `loi-hua` (Lời hứa) | Đô thăng thứ, 72 bpm | Quãng bốn đi lên, chắc nịch; đoạn giữa viola hát, cello đáp, piano rải hợp âm thưa (`sparse`) | -23, -22, -19, -17, -24, -21 |
| `bong-hinh` (Bóng hình) | Fa thứ, 56 bpm | Giai điệu đứng yên quanh Đô khi bè trầm trượt từng nửa cung (F-E-Eb-D), hợp âm Neapolitan Gb | -24, -21, -17, -24, -23 |
| `truoc-binh-minh` (Trước bình minh) | La thứ sang La trưởng, 64 bpm | Đi lên có vòng láy (A, C-B, E); sau cao trào sang La trưởng, C thành C#, kết trưởng duy nhất | -24, -22, -17, -21, -21, -21 |

CLAP: cả bảy "a piano with cello and strings" (60-80 %), "sad, emotional, cinematic piano music" (84-100 %), "a warm,
deep, dark piano" 100 %. Hai chỗ chỉnh sau lần nghe máy đầu: nhịp tim mở đầu `chiec-ghe-trong` nhỏ lại (`dyn` 0,24 thành
0,14: nó to hơn đoạn sau), hai ô kết của `loi-hua` để piano một mình (cello giữ nốt trầm dưới hợp âm cuối thì CLAP nghe
là "tense horror music" ở 10 giây cuối). Đoạn dây hát một mình (`melody_on`) CLAP vẫn nghe hơi "tense", như
`trang-khuyet` và `gio-lanh` trước đây.

Album mười bài (thứ tự nghe, một đêm tới sáng): "Stories Until Dawn" (Kể chuyện tới bình minh): 1 `nguoi-o-lai`, 2
`buc-anh-cu`, 3 `khuc-ru-muon`, 4 `loi-chua-noi`, 5 `con-duong-ve`, 6 `tieng-goi-xa`, 7 `chiec-ghe-trong`, 8
`bong-hinh`, 9 `loi-hua`, 10 `truoc-binh-minh`.

## Album mới, "Một năm chờ": năm bài đầu (vòng 27)

Người dùng: "hãy tiếp tục sáng tác". Vẫn kiểu `ke-chuyen` (mã không đổi, chỉ thêm bài), cho một album mới: một năm chờ đợi,
mỗi bài một mùa, và mỗi bài thêm một nét kiểu này chưa có: tay trái rải đều như mưa (`texture` `flow`), điệu valse chậm
(`sparse`), contrabass dưới cao trào (`basses`), viola hát (`melody_on: viola`) trên hợp âm thưa, piano chơi giai điệu
bằng quãng tám (`octave`).

| Bài | Giọng, nhịp | Mô-típ | Cung bậc (dB theo đoạn) |
|---|---|---|---|
| `mua-thang-bay` (Mưa tháng Bảy) | Mi giáng thứ, 66 bpm | Giọt rơi thành chuỗi quãng ba (Bb-Gb, Ab-F) đọng lại một nốt dài; đoạn hai tay trái rải đều (`flow`); cao trào giọt mưa đi lên | -26, -21, -18, -26, -22 |
| `la-roi-truoc-ngo` (Lá rơi trước ngõ) | Đô thăng thứ, nhịp ba, 72 bpm | Rơi từng quãng ba qua ba ô, mỗi ô một nốt nghiêng; valse chậm (`sparse`); cao trào có Rê trưởng (Neapolitan) | -24, -19, -19, -16, -24, -22 |
| `ngay-dong-khong-tuyet` (Ngày đông không tuyết) | Si giáng thứ, 56 bpm | Nhìn lên quãng sáu (F-Db) rồi bước xuống, giọng trầm; cao trào muộn có `basses`, chạm Fa 6 một lần | -25, -22, -22, -17, -24, -23 |
| `xuan-muon` (Xuân muộn) | Rê Dorian, 76 bpm | Xuống theo hợp âm rồi nhảy quãng sáu lên Si bình (Dm6); đoạn hai viola hát thấp một quãng tám trên hợp âm thưa | -23, -19, -16, -21, -20 |
| `mot-nam-cho` (Một năm chờ) | Son thứ, 66 bpm | Một giai điệu dài kể ba lần: piano, cello (thấp một quãng tám), piano với dàn dây; cao trào giai điệu lên quãng tám, `octave` và `basses` | -25, -24, -22, -19, -17, -25, -23 |

CLAP: cả năm "a piano with cello and strings" (49-89 %; `la-roi-truoc-ngo` ngang "a piano and viola duet"), "sad, emotional,
cinematic piano music" (81-100 %), "a warm, deep, dark piano" 100 %. Hai ô kết của `ngay-dong-khong-tuyet` để piano một mình:
viola giữ nốt dưới hợp âm cuối thì 10 giây cuối nghe là "tense horror music". Đoạn viola hát trong `xuan-muon` giữ hợp âm
thưa: chỉ một nốt trầm (`deep`) thì bớt dải trung trầm (4,7 dB thay vì 6,3) nhưng CLAP nghe "tense" nhiều hơn hẳn. Đoạn
cello hát trong `mot-nam-cho`, như các đoạn dây hát một mình trước đây, CLAP vẫn nghe hơi "tense".

## "Một năm chờ" ambient, dễ ngủ: kiểu `ke-chuyen-mo` (vòng 28)

Người dùng: "tôi muốn các bài sẽ có không gian giống ambient hơn, tiếng piano mờ ảo hơn, nhạc dễ ngủ hơn". Kiểu mới
`ke-chuyen-mo`: cùng đàn và dàn dây, phòng vang 4,8 s (thay vì 2,8), mọi thứ gửi vào nhiều hơn; piano gõ nhẹ hơn (36-58),
rộng hơn, tiếng búa mềm (30 ms), cắt bớt phần cao (3,2 kHz), Rhodes tối hơn; dàn dây vào chậm (0,5-0,9 s) và tối hơn;
-16 LUFS. Mới trong mã: `tones` (một kiểu đổi màu từng phần theo tên), 94 bài cũ soạn ra y hệt. Năm bài vòng 27 chuyển
sang kiểu này: chậm hơn 12 %, `dyn` thấp hơn 15 % và không quá 0,5, hợp âm rải ở cao trào thành `sparse`, bỏ tiếng gảy và
quãng tám.

Thử trên `xuan-muon` (CLAP): phòng 4,8 s, piano cắt ở 3,2 kHz, dàn dây chỉ ở nơi bài có: "a gentle lullaby" 80 % (bản
`ke-chuyen`: 2 %, "a nostalgic, wistful melody" 97 %), "a piano far away in a big, echoing space" 87 % (51 %). Dàn dây giữ
nhẹ dưới mọi đoạn làm nền thì thành "a spooky, unsettling soundtrack" (50-89 %); phòng 6 s càng thế (96 %).

| Bài | Nhịp (trước) | Độ dài | Cung bậc (dB theo đoạn) | "a gentle lullaby" | "ambient, dreamy piano music for sleep" |
|---|---|---|---|---|---|
| `mua-thang-bay` | 58 (66) | 2:34 | -25, -18, -18, -24, -23 | 97 % | 99 % |
| `la-roi-truoc-ngo` | 63 (72) | 2:11 | -24, -19, -18, -18, -24, -24 | 93 % | 93 % |
| `ngay-dong-khong-tuyet` | 49 (56) | 3:39 | -23, -22, -21, -17, -23, -22 | 94 % | 80 % |
| `xuan-muon` | 67 (76) | 2:14 | -25, -18, -17, -24, -24 | 80 % | 90 % |
| `mot-nam-cho` | 58 (66) | 3:39 | -24, -23, -21, -18, -17, -23, -23 | 79 % | 86 % |

Cả năm "peaceful, soothing music for sleep" 82-99 %. Qua loa điện thoại nhỏ đi nhiều hơn (7,6-10,9 dB, trước 6,2-8,3):
tiếng mờ và xa mất nhiều ở loa nhỏ.

## Piano gần tai, kiểu piano relax: `ke-chuyen-relax` (vòng 29)

Người dùng: "tôi thấy không gian ambient đã ổn nhưng muốn tiếng piano gần tai hơn, độ vang và tiếng giống tiếng piano relax
hơn". Kiểu `ke-chuyen-relax` = `ke-chuyen-mo` với: piano gửi vào phòng vang 0,25 (thay vì 0,55; phòng 4,8 s giữ nguyên cho
dàn dây), `EQ_KEYS` ở 0,6, bỏ cắt 3,2 kHz, chorus 0,15 (0,4), tiếng búa 15 ms (30), rộng 0,8 (0,9), Rhodes thấp hơn 6 dB.
Bốn bản thử trên `xuan-muon` (piano gửi 0,3/0,3/0,25/0,2; Rhodes +2/-4/-4/-8; `EQ_KEYS` 1/1/0,6/0,6): bản thứ ba gần
"relaxing piano music" nhất (0,552; bản ambient 0,424) và "a soft, warm, clear piano" (0,622; 0,509); bản thứ tư (Rhodes
-8, vang 0,2) không hơn.

| Bài | "relaxing piano music" | "a soft, warm, clear piano" | "a piano recorded up close" | Cung bậc (dB theo đoạn) | Loa điện thoại |
|---|---|---|---|---|---|
| `mua-thang-bay` | 0,550 | 0,646 | 0,427 | -25, -19, -18, -24, -21 | -6,8 dB |
| `la-roi-truoc-ngo` | 0,556 | 0,632 | 0,412 | -25, -19, -18, -17, -24, -22 | -8,7 dB |
| `ngay-dong-khong-tuyet` | 0,538 | 0,632 | 0,416 | -24, -22, -20, -17, -24, -23 | -7,1 dB |
| `xuan-muon` | 0,552 | 0,622 | 0,413 | -25, -18, -17, -23, -23 | -9,0 dB |
| `mot-nam-cho` | 0,557 | 0,623 | 0,404 | -24, -22, -20, -17, -17, -24, -23 | -8,0 dB |

Cả năm "relaxing piano music" 100 % trước "ambient synth music"; giờ "melancholic, sad piano music" đứng trước "peaceful,
soothing music for sleep" (dù điểm "peaceful" không thấp hơn bản ambient: 0,48-0,51 với 0,46-0,50). 89 bài khác
soạn ra y hệt.

## Năm bài viết để dễ ngủ, theo âm thanh R1 (vòng 30)

Người dùng: "tôi thích nhất là âm thanh bản R1, hãy sáng tạo thêm, tiếng piano và âm thanh ambient có thể thay đổi linh
hoạt theo đề xuất của bạn, tôi muốn nhạc nghe dễ ngủ". R1 là `mua-thang-bay` trên `ke-chuyen-relax`. Năm bài mới cho đủ
album mười bài, viết để dễ ngủ: giai điệu đi từng bậc trong khoảng một quãng tám rưỡi, thấp; các câu trở lại với ít thay
đổi (mỗi đoạn giữa 16 ô: câu và biến thể của nó); tay trái rải đều đung đưa (`flow`) gần suốt bài; không hợp âm nào gõ
mạnh, cao trào thấp; không kết bằng quãng ba cung (tritone). Mỗi bài đổi tiếng đàn một chút quanh R1, bằng các khoá của
chính bài (không đổi mã): `dem-ram` đúng như R1; `suong-khuya` kiểu "felt" (`EQ_KEYS` 0,85, tiếng búa 25 ms, gõ 34-54);
`pho-ngu` xa hơn một chút (piano gửi 0,35, chorus 0,25, rộng 0,9); `tam-chan-mong` thêm Rhodes (4 dB); `ngu-di-cho-sang`
như R1, viola mỏng ở đoạn giữa.

| Bài | Giọng, nhịp | Mô-típ | Độ dài | Cung bậc (dB theo đoạn) | "relaxing piano music" |
|---|---|---|---|---|---|
| `dem-ram` (Đêm rằm) | La thứ, nhịp ba, 60 bpm | Đung đưa xuống quãng ba rồi một bậc (E-C, D-B), mỗi câu dừng một ô, cello đáp | 3:05 | -25, -19, -17, -19, -25, -26 | 0,519 |
| `suong-khuya` (Sương khuya) | Fa thứ, 56 bpm | Rơi chậm theo hợp âm (C-Bb-Ab-F) rồi nghỉ; đoạn giữa La giáng trưởng | 4:20 | -26, -20, -18, -20, -26, -24 | 0,531 |
| `pho-ngu` (Phố ngủ) | Si thứ, 54 bpm | Mỗi ô bước xuống theo hợp âm (F#-D-B, D-B-G, G-E-B) như đèn tắt dần | 4:30 | -26, -19, -18, -20, -27, -26 | 0,518 |
| `tam-chan-mong` (Tấm chăn mỏng) | Mi thứ, nhịp ba, 62 bpm | Bước xuống về chủ âm, nghỉ cả ô trên quãng năm, rồi leo ba bậc | 2:59 | -25, -19, -18, -19, -25, -23 | 0,568 |
| `ngu-di-cho-sang` (Ngủ đi, chờ sáng) | Đô thứ sang Đô trưởng, 54 bpm | Leo nhẹ theo hợp âm (G-C-Eb) rồi bước xuống; câu cuối ở Đô trưởng, kết trên Mi | 3:55 | -26, -19, -18, -19, -27, -26 | 0,521 |

CLAP (R1: "relaxing piano music" 0,550, "a soft, warm, clear piano" 0,646, "a piano recorded up close" 0,427): cả năm
"relaxing piano music" 100 %, "a soft, warm, clear piano" 0,60-0,63, "up close" 0,42-0,44; `pho-ngu` nghe là "a gentle
lullaby" (71 %), các bài khác "a nostalgic, wistful melody" trước "a gentle lullaby".

## Mờ ảo hơn, có tiếng vọng: `ke-chuyen-mong`, cả mười bài (vòng 31)

Người dùng: "tôi muốn nhạc ambient hơn, tiếng piano mờ ảo hơn". Mới trong mã: `render_samples.echo` (một tiếng vọng nhẹ:
phần đó, gộp hai bên, nghe lại sau mỗi `seconds`, lần đầu 0,28, mỗi lần sau 0,42 lần trước và tối hơn, lần lượt trái phải)
và khoá `piano_echo` của `compose.py` (thời gian theo phách, ở nhịp của bài). Kiểu `ke-chuyen-mong`: giữa `ke-chuyen-mo` và
`ke-chuyen-relax` (piano gửi 0,4, `EQ_KEYS` 0,75, cắt 4,5 kHz, chorus 0,3, búa 25 ms, Rhodes -2) và tiếng vọng một phách.
Bốn bản thử trên `mua-thang-bay`: không tiếng vọng / tiếng vọng nửa phách rưỡi / R1 với tiếng vọng / tiếng vọng một phách
mạnh hơn; bản cuối "ambient, dreamy piano music for sleep" 0,551 và "a gentle lullaby" 95 % (R1: 22 %), "up close" giữ
nguyên (0,431). Cả mười bài sang kiểu này; `suong-khuya` vẫn kiểu felt, `tam-chan-mong` vẫn thêm Rhodes; `pho-ngu` bỏ tiếng
đàn xa hơn của nó (piano gửi 0,48 thì "dark, scary ambient music" 30 %, theo kiểu 17 %); `dem-ram` đoạn hai dùng
`cello-counter` thay `cello-answer` (20 % thành 11 %). Mười bài: "ambient, dreamy piano music for sleep" đứng đầu
(69-100 %), "a gentle lullaby" đứng đầu (67-96 %), "relaxing piano music" 97-100 %. 89 bài khác soạn ra y hệt.

## Piano gần lại, giữ không gian: `ke-chuyen-gan`, cả mười bài (vòng 32)

Người dùng: "tôi vẫn thích tiếng piano gần tai hơn", rồi với bản thử `mua-thang-bay`: "như vậy ổn". Kiểu `ke-chuyen-gan`
= `ke-chuyen-mong` (phòng vang, piano mờ, tiếng vọng) với piano gửi vào phòng vang như `ke-chuyen-relax` (0,25), rộng 0,8,
chorus 0,2, búa 20 ms, Rhodes -4, tiếng vọng nhẹ hơn (0,22, mỗi lần 0,4). `mua-thang-bay`: "a piano recorded up close"
0,445 (R1 0,427, `ke-chuyen-mong` 0,431), "ambient, dreamy piano music for sleep" 0,563 (0,551), "a gentle lullaby" 85 %.
Mười bài: "ambient, dreamy piano music for sleep" đứng đầu (56-99 %), "up close" 0,41-0,45, "a gentle lullaby" đứng đầu ở
chín bài (51-89 %; `xuan-muon` "a nostalgic, wistful melody"). 89 bài khác soạn ra y hệt.

## Album mới, "Những giấc mơ nhỏ": mười bài ambient, dễ ngủ (vòng 33)

Người dùng: "hãy tiếp tục sáng tác album mới, theo phong cách ambient và dễ ngủ". Âm thanh người dùng chốt
(`ke-chuyen-gan`), mã không đổi (chỉ thêm bài). Mười hình ảnh nhỏ trước khi ngủ; năm bài giọng trưởng (album trước gần như
toàn giọng thứ), năm bài nhịp ba, 52-62 bpm. Cùng một khung: câu A một mình (`deep`); A và biến thể A2 (kết về chủ âm) với
bè cello chậm, tay trái rải (`flow`); đoạn giữa 8 ô (dàn dây, hoặc chỉ viola mỏng ở năm bài); A và A2 với viola cuối câu;
A2 một mình, chậm dần; hai ô kết. `goi-may` kiểu felt, `chu-meo-ngu` thêm Rhodes 4 dB.

| Bài | Giọng, nhịp | Mô-típ | Độ dài |
|---|---|---|---|
| `thuyen-giay` (Thuyền giấy) | Fa trưởng, nhịp ba, 60 bpm | Xuống quãng ba rồi leo từng bậc (C-A, Bb-C-D), như thuyền giấy lên sóng | 3:05 |
| `dom-dom` (Đom đóm) | Rê thứ, 56 bpm | Lấp lánh quanh một nốt (A-Bb-A) rồi đáp lên quãng bốn | 4:21 |
| `sao-roi` (Sao rơi) | Mi giáng trưởng, 54 bpm | Rơi từng bậc từ G5 (G-F-Eb-Bb) rồi ngân | 4:31 |
| `goi-may` (Gối mây) | Si giáng trưởng, nhịp ba, 58 bpm | Nốt dài bồng bềnh xuống theo hợp âm rồi lên lại | 3:11 |
| `ho-sen-dem` (Hồ sen đêm) | Son Dorian, 52 bpm | Bước xuống theo hợp âm rồi lên Mi bình trên Đô trưởng | 4:40 |
| `chu-meo-ngu` (Chú mèo ngủ) | Đô trưởng, nhịp ba, 62 bpm | Xoay quanh một nốt của hợp âm (E-G-E) rồi bước xuống | 2:59 |
| `ba-ke-chuyen` (Bà kể chuyện) | Mi thứ, 58 bpm | Một nốt nói hai lần rồi lên hợp âm (B-B-E-G), đáp bằng tiếng thở xuống | 4:12 |
| `gio-qua-rem` (Gió qua rèm) | Fa thăng thứ, nhịp ba, 56 bpm | Đung đưa lên quãng bảy rồi về (C#-F#-E) | 3:18 |
| `trang-tren-mai` (Trăng trên mái) | La giáng trưởng (Lydian), 54 bpm | Xuống theo hợp âm, rồi cùng dáng đó trên Rê bình (Bb/Ab) | 4:30 |
| `giac-mo-nho` (Giấc mơ nhỏ) | Rê trưởng, 52 bpm | Nghiêng xuống một bậc rồi lắng (F#-E-D); đoạn giữa chỉ viola mỏng | 4:41 |

CLAP: cả mười "ambient, dreamy piano music for sleep" đứng đầu (77-95 %), "a piano recorded up close" 0,43-0,45, "a gentle
lullaby" đứng đầu ở chín bài (61-81 %; `goi-may` ngang "a nostalgic, wistful melody"), "dark, scary ambient music" 0-1 %.

## Album mới, "Trắng đêm": mười bài nhanh hơn, tối hơn (vòng 34)

Người dùng: "hãy làm album và sáng tác album mới giai điệu nhanh hơn,dark hơn". Vẫn âm thanh `ke-chuyen-gan` (piano gần,
phòng vang rộng, tiếng vọng), mã không đổi (chỉ thêm bài); tiếng vọng nhẹ hơn một chút cho giai điệu nhanh (0,18, mỗi lần
0,35), giai điệu đánh mạnh hơn (40-66). Cả mười bài giọng thứ, 72-90 bpm (album trước 52-62), giai điệu đi bằng móc đơn và
móc kép. Cùng một khung, 70 ô: bốn ô tay trái một mình (rải, ostinato, nhịp tim hay hợp âm vỡ trên bass trầm, tùy bài);
câu A; A và biến thể A2 với cello đáp (tối hơn bè cello chậm; `nguoi-la-tren-pho`: cello gảy như bước chân); đoạn giữa B ở
giọng song song với bè cello chậm và contrabass; cao trào B2 với dàn dây, contrabass, piano chồng giai điệu quãng tám dưới,
hòa âm đi qua hợp âm Neapolitan; A và A2 với cello đáp và viola cuối câu; A2 một mình, chậm dần; hai ô kết. `ga-vang`,
`khu-rung-toi`, `duong-ham`: piano tối hơn (EQ 0,85, cắt trên 3,8 kHz).

| Bài | Giọng, nhịp | Mô-típ | Độ dài |
|---|---|---|---|
| `chuyen-tau-cuoi` (Chuyến tàu cuối) | Đô thứ, 84 bpm | Chạy trên một nốt như bánh xe trên ray (G-G-C-G) rồi rơi quãng ba; tay trái ostinato | 3:29 |
| `con-giong` (Cơn giông) | Rê thứ, 88 bpm | Một vòng xoáy nhanh (D-E-F-E-D) rồi rơi lại; tay trái rải suốt bài | 3:20 |
| `ga-vang` (Ga vắng) | Fa thứ, 76 bpm | Leo lên quãng sáu thứ rồi trượt về (C-F-G-Ab-G); đoạn giữa nhịp tim | 3:51 |
| `khu-rung-toi` (Khu rừng tối) | Mi thứ (Phrygian), 80 bpm | Leo hợp âm bằng móc đơn, tựa vào Fa (F/E) | 3:39 |
| `song-ngam` (Sóng ngầm) | Son thứ, 86 bpm | Lăn xuống rồi lên hợp âm như sóng dưới mặt nước | 3:24 |
| `nguoi-la-tren-pho` (Người lạ trên phố) | Si thứ, 82 bpm | Bước chấm dôi (F#-B-D-C#-B) như tiếng chân phía sau | 3:34 |
| `lua-tan` (Lửa tàn) | Si giáng thứ, 72 bpm | Những đốm móc kép (Bb-C, F-Eb) trên nốt dài | 4:03 |
| `chim-dem` (Chim đêm) | Đô thăng thứ, 90 bpm | Tiếng gọi xoay nhanh (E-D#-E) rồi nhảy lên hợp âm | 3:15 |
| `duong-ham` (Đường hầm) | Fa thăng thứ, 78 bpm | Đẩy lên hợp âm rồi đứt; dưới là nhịp tim | 3:45 |
| `trang-dem` (Trắng đêm) | La thứ, 80 bpm | Leo hợp âm rồi xoay, bass rơi A-G-F-E như bài than | 3:39 |

CLAP (`darkfit`): "fast, flowing, restless piano music" đứng đầu ở cả mười (80-99 %; album trước "slow, calm, sparse" 99 %),
"a piano recorded up close" 0,43-0,45, "a spooky, unsettling horror soundtrack" 0 % (cos 0,30-0,34, album trước 0,35-0,37).
"dark, brooding, melancholic" 0,60-0,64, như album trước (0,58-0,61): CLAP không phân biệt giọng trưởng với giọng thứ (cả
những bài ru giọng trưởng cũng 0,60), và đọc giai điệu nhanh là sáng hơn ("happy, bright" 0,33-0,39, album trước 0,27-0,30).
Thử trên `chuyen-tau-cuoi` thêm contrabass dưới các đoạn A, piano tối hơn và bớt Rhodes, hay hạ cả bài một quãng ba hoặc bốn:
không khác (chênh dưới 0,01), nên giữ như viết. Mất trên loa điện thoại 6,8-8,3 dB.

## "Trắng đêm" chơi khẽ: `ke-chuyen-khe`, cả mười bài (vòng 35)

Người dùng: "tôi muốn tiếng piano buồn hơn, dark hơn". Ba bản thử trên `trang-dem` và `ga-vang`: B, đánh khẽ (giai điệu
32-54, tay trái nhẹ hơn 4, hợp âm cuối 30; các lớp đánh nhẹ của Salamander tự nhiên tối hơn), cắt trên 3,2 kHz, EQ 0,85,
chorus 0,25, búa mềm 25 ms, Rhodes cắt trên 2,5 kHz; C, như B nhưng hạ cả bài (La thứ xuống Mi thứ, Fa thứ xuống Rê thứ);
D, piano nỉ (cắt trên 1,9 kHz, 28-48, Rhodes thấp hơn 4 dB). Người dùng chọn B ("tôi chọn bản B, làm lại album"), nay là
`ke-chuyen-khe` (`ke-chuyen-gan` với các thay đổi đó); mười bài chuyển sang, bỏ cường độ và EQ riêng của từng bài.

| | Trên 2 kHz | Trên 4 kHz | "dark, muffled" hơn "bright, clear" | "sad, sorrowful" (cos) | Mất trên điện thoại |
|---|---|---|---|---|---|
| A (album vòng 34) | -35,2 / -34,1 dB | -65,7 / -65,6 dB | 0,048 / 0,055 | 0,599 / 0,599 | 8,3 / 7,1 dB |
| B (chọn) | -36,5 / -35,0 | -68,5 / -67,3 | 0,081 / 0,082 | 0,566 / 0,580 | 9,1 / 7,9 |
| C (trầm hơn) | -35,2 / -35,3 | -66,1 / -67,7 | 0,060 / 0,081 | 0,586 / 0,572 | 8,6 / 9,5 |
| D (piano nỉ) | -37,6 / -35,6 | -69,5 / -68,2 | 0,106 / 0,115 | 0,538 / 0,536 | 9,6 / 8,3 |

(`trang-dem` / `ga-vang`; CLAP nhóm `tone` và `sad`, cả bảy bản "sad, sorrowful, melancholic piano music" đứng đầu nhóm.)
CLAP nghe rõ tiếng tối hơn, nhưng tiếng càng bị nén càng ít giống "nhạc piano buồn" với nó: với CLAP, piano buồn là tiếng
mộc, trong.

## Album mới, "Khẽ khàng, chúc ngủ ngon" (Softly, Goodnight): mười bài nhẹ nhàng, dễ ngủ (vòng 36)

Người dùng: "sáng tác album tiếp theo, album nghe nhẹ nhàng, dễ ngủ". Vẫn âm thanh người dùng giữ cho nhạc ngủ
(`ke-chuyen-gan`: piano gần, phòng vang rộng, tiếng vọng nhẹ), mã không đổi (chỉ thêm bài). Mười hình ảnh một buổi tối
mùa hè ở quê, từ đồng lúa lúc chiều tới lời chúc ngủ ngon; sáu bài giọng trưởng, ba bài nhịp ba, 48-60 bpm, chậm dần về
cuối album. Nhẹ hơn "Những giấc mơ nhỏ": mọi đoạn chơi khẽ hơn (0,24-0,36, album trước 0,26-0,40), đỉnh giai điệu thường
ở G5. Cùng một khung: câu A một mình (`deep`); A và biến thể A2 (kết về chủ âm) với bè cello chậm, tay trái rải (`flow`);
đoạn giữa 8 ô (viola mỏng; dàn dây khẽ ở ba bài); A và A2 với viola cuối câu; ở ba bài nhịp ba thêm đoạn giữa biến thể
và A, A2 lần nữa; A2 một mình, chậm dần; hai ô kết. Hai hợp âm đổi để tay trái không chạm quãng chín thứ với giai điệu
(`tieng-de` ô 7: Cmaj7 thành C; `oai-huong` ô 7: Bbmaj7 thành Bb).

| Bài | Giọng, nhịp | Mô-típ | Độ dài |
|---|---|---|---|
| `dong-lua-chieu` (Đồng lúa chiều) | Rê trưởng, 58 bpm | Đung đưa A-B-A-F# rồi lên D, như gió chạy trên đồng lúa | 4:11 |
| `luy-tre-lang` (Lũy tre làng) | La thứ, 56 bpm | Nghiêng E-D-C-A rồi lên lại, như tre cong rồi đứng thẳng | 4:20 |
| `ly-sua-am` (Ly sữa ấm) | Son trưởng, nhịp ba, 60 bpm | Lắng xuống B-A, G-A-C, B-D, gần và ấm | 4:15 |
| `tieng-de` (Tiếng dế) | Mi thứ, 54 bpm | Một nốt nhắc khẽ (B-B-A-G), như tiếng dế gọi rồi im | 4:29 |
| `quat-nan` (Quạt nan của mẹ) | Si giáng trưởng, nhịp ba, 56 bpm | Đưa xuống rồi về (D-C, Bb-G, F-Bb-D), như chiếc quạt nan | 4:34 |
| `chuong-gio` (Chuông gió) | Mi giáng trưởng, 54 bpm | Rơi G-F-Eb-Bb, như ống chuông gió chạm nhau | 4:29 |
| `vong-dua` (Võng đưa) | La trưởng, nhịp ba, 54 bpm | Đưa lên theo hợp âm rồi về (A-C#-E, F#-D, E-C#-A), như cánh võng | 4:44 |
| `oai-huong` (Cánh đồng oải hương) | Fa trưởng, 52 bpm | Nốt dài nán lại (A-C-A, G-E), như hàng hoa lượn sóng | 4:40 |
| `con-nuoc-hien` (Con nước hiền) | Si thứ, 50 bpm | Dâng B-C#-D-F# rồi rút qua hai ô, như con sóng nhỏ | 4:51 |
| `chuc-ngu-ngon` (Khẽ khàng, chúc ngủ ngon) | Đô trưởng, 48 bpm | Nói khẽ E-D-C, D-B, mỗi lần lắng thấp hơn | 5:03 |

## "Khẽ khàng, chúc ngủ ngon" trên piano nỉ, một mình: `ke-chuyen-ni` (vòng 37-39)

Người dùng: "tôi nghĩ âm thanh piano kiểu Muted Piano sẽ hợp hơn". Ba kiểu piano nỉ trên `ly-sua-am` và `con-nuoc-hien`
(đánh khẽ 28-46, bỏ Rhodes, gần hơn, tiếng vọng nhẹ hơn): A Salamander lót nỉ (cắt từ 1,6 kHz), B piano đứng Yamaha của
VCSL lót nỉ (từ 1,5 kHz), C piano nỉ mô phỏng (`model-close`). Người dùng: "tôi chọn B nhưng thử bỏ tiếng viola đi"; rồi
"các bài giai điệu tiếng cello chưa hay": X cello hát một bè viết tay, Y chỉ piano, Z cello giữ nốt gốc trầm. Người dùng:
"kiểu X thì tiếng cello bị to quá, kiểu Y tôi thấy dễ nghe nhất, những nhạc cụ khác muốn thêm vào tôi nghĩ nên để âm
lượng nhỏ để tiếng piano chủ đạo". Cả mười bài sang `ke-chuyen-ni` (B), chỉ piano; bỏ mọi lớp đàn dây.

LAION CLAP, "peaceful, soothing music for sleep" (Ly sữa ấm / Con nước hiền):

| Bản | Êm, dễ ngủ | Đứng đầu |
|---|---|---|
| Album như chơi lần đầu (`ke-chuyen-gan`, cello và viola) | 10 % / 7 % | "melancholic, sad piano music" |
| A Salamander lót nỉ | 79 % / 19 % | / "dark, scary ambient music" 79 % |
| B piano đứng lót nỉ, cello và viola | 72 % / 44 % | |
| C piano nỉ mô phỏng | 100 % / 97 % | |
| B, bỏ viola (cello tự sinh) | 14 % / 15 % | "melancholic, sad piano music" |
| X: B, cello hát bè viết tay | 88 % / 43 % | |
| Y: B, chỉ piano (người dùng chọn) | 0 % / 0 % | "melancholic, sad piano music" 100 % |
| Z: B, cello giữ nốt trầm | 1 % / 1 % | "melancholic, sad piano music" |

Máy đo và tai người nghe khác nhau ở đây: người dùng thấy Y dễ nghe nhất. Từ nay, nhạc cụ nào thêm vào đứng nhỏ dưới piano.

## Dark Academia, tám bản nhẹ để nghe trước khi ngủ: kiểu `hoc-vien` (vòng 40)

Người dùng gửi một bản yêu cầu chi tiết ("8 BẢN DARK PIANO NHẸ NHÀNG ĐỂ NGHE TRƯỚC KHI NGỦ"): Dark Academia với ambient
tối giản; cô tịch, hoài niệm, bí ẩn nhưng bình yên; piano ở quãng trung, không trầm nặng, không bass thấp hay quãng tám
trầm; tối đa 1-2 nhạc cụ phụ nhỏ hơn piano; 48-60 bpm; giai điệu ngắn, ít nốt, có nghỉ; nhấn mềm, đều; hòa âm thứ chuyển
chậm; không cao trào, không chạy ngón, không tăng tốc; mỗi lần lặp đổi một chút; 4-6 phút.

Thêm vào mã (không đổi bài cũ):
- Kiểu `hoc-vien`: tay trái từ D3 (`bass_low` 50), hợp âm cuối rải từ quãng trung, không quãng tám (`ending_low`,
  `ending_octave`), giai điệu 34-46, ít rubato (`human` 0,5).
- Năm cách đệm quãng trung: `dyad` (hai nốt nhẹ), `pair` (một nốt phách 1, một nốt cao hơn phách 3), `waltz` (một nốt
  phách 1 không bass, hai nốt phách 2-3), `slowarp` (rải chậm bằng nốt đen), `chord` (ba nốt rải nhẹ một lần).
- `lines` của một đoạn: câu viết tay cho viola giảm âm (`violas-muted`), clarinet (VSCO, CC0) hay guitar nylon, chỉ trong
  khoảng nghỉ của piano; lớp `pad` (hai nốt mỗi hợp âm, G3 trở lên, dưới giai điệu, vào ra chậm).
- `dark/soft_model.py` (dựng cùng `piano_model.py`): pad mềm và guitar dây nylon, làm từ âm bồi, không thu âm. Với LAION
  CLAP: guitar "a classical nylon string guitar" 100 % (đàn hạc, hộp nhạc, piano 0 %); pad "a soft ambient synth pad"
  100 % (organ nhà thờ, drone 0 %).
- `render_samples.py`: `wow` (dao động cao độ của băng cũ, 3 cent, 0,31 Hz, cộng 0,6 cent rung nhanh), không hiss, không
  crackle.

| Bài | Giọng, nhịp | Piano, phối | Đệm | Mô-típ |
|---|---|---|---|---|
| `trang-sach-cuoi` (The Last Page) | Rê thứ, 54 bpm | Piano nỉ độc tấu | `dyad` | A-G-F rồi lắng, đáp thấp hơn một quãng năm |
| `nha-sau-suong` (A House Beyond the Fog) | Fa thăng thứ, 48 bpm | Piano nỉ, pad rất mỏng | `deep` | Từng nốt, từng cụm hai nốt, ngân rồi nghỉ |
| `la-thu-chua-gui` (Letters Never Sent) | Đô thứ, 56 bpm | Salamander dịu, viola giảm âm trong khoảng nghỉ | `flow` | G-Ab-G, Eb; viola giữ một nốt dài |
| `phong-doc-vang` (The Empty Reading Room) | Son thứ, 52 bpm | Piano đứng gần, clarinet đáp 2-3 nốt ở hai đoạn | `sparse` | Bb-A-G, G |
| `lang-sau-tuyet` (Stillness After Snow) | Mi thứ, 50 bpm | Salamander una corda (lớp nhẹ nhất, 2,6 kHz) | `pair` | Câu ngắn quãng trung-cao, đôi khi hai nốt cùng nhau |
| `valse-lang-quen` (A Forgotten Waltz) | La thứ, nhịp ba, 58 bpm | Kawai dịu, dàn dây giảm âm rất mỏng ở vài đoạn | `waltz` | Hai, ba nốt mỗi ô, đung đưa |
| `anh-phai` (Faded Photographs) | Si thứ, 55 bpm | Piano đứng dịu qua băng cũ rất nhẹ | `slowarp` | D-C#-B chấm dôi; trở lại trên hợp âm khác |
| `den-con-sang` (The Lamp Left On) | Fa thứ, 53 bpm | Piano nỉ, guitar nylon 2-3 nốt cuối câu | `chord` | C-Ab-F, F; hợp âm Db, Ab ấm |

Mỗi bài 56 ô (`valse-lang-quen` 84): mở đầu 4 ô, A, A2 (đổi nốt kết, khoảng nghỉ), B (đổi màu, cùng độ mạnh), A biến thể,
B2, A rút bớt nốt, kết 4 ô (valse 8) chậm dần; 4:10-4:52. Đã soát: không nốt piano nào dưới D3, không quãng tám dưới C4,
không hai nốt cách nửa cung ngân cùng lúc quá một phách (giữa mọi bè). Ba chỗ đã sửa vì vậy: valse bỏ quãng bảy trưởng
(Fmaj7, Cmaj7 thành F, C) cho dàn dây khỏi cọ; `phong-doc-vang` Ebmaj7 thành Eb (nốt D không nằm dưới bass Eb);
`la-thu-chua-gui` ô kết thứ 3 đổi giai điệu (Eb-D cọ với Eb của tay trái).

## Dạ khúc thư viện cũ: tám bài theo ý mình, chỉ piano, kiểu `thu-vien` (vòng 41)

Người dùng về bộ Dark Academia (vòng 40): "tôi thấy không hay, bạn hãy sáng tác theo ý của bạn và dùng bộ sound phù hợp".
Âm thanh: cây grand người dùng thích cho nhạc ngủ (`ke-chuyen-gan`: gần, phòng vang rộng, tiếng vọng nhẹ), piano một mình
(kiểu người dùng thấy dễ nghe nhất ở album 7), bỏ những gì làm tiếng nặng, ù: không Rhodes, bỏ phần nâng âm trầm của
`EQ_KEYS` (`EQ_SOFT_MID`: −3 dB ở 80 Hz, phẳng từ 250 Hz, phần cao dịu như trước), tay trái từ C3 không quãng tám, hợp âm
cuối rải từ quãng trung, tiếng vọng nhẹ hơn. Giai điệu viết thành câu hát dài (câu hỏi, câu đáp), mỗi lần trở lại đổi một
chút; khẽ, phồng nhẹ ở đoạn giữa, không cao trào.

| Bài | Giọng, nhịp | Đệm | Ý |
|---|---|---|---|
| `hoa-ep` (Pressed Flowers) | Mi thứ, nhịp ba, 56 bpm | `waltz` | Đung đưa giữa C và Em, nốt dài trôi (B, rồi G-A-B lên E) |
| `muc-da-kho` (Ink Gone Dry) | Rê thứ, 56 bpm | `flow` | Câu hát dạ khúc: A lên D rồi thở dài xuống; câu đáp lên G5 |
| `buom-dem` (A Moth at the Window) | Si thứ, 56 bpm | `arp` | Hình chập chờn F#-E-F# rồi đậu trên D |
| `thuong-xuan` (Ivy on the Stone) | Son thứ, nhịp ba, 54 bpm | `flow` | Leo từng bậc từ D4 tới Eb5 qua tám ô rồi lùi về G |
| `sonnet-dang-do` (An Unfinished Sonnet) | Fa thứ, 52 bpm | `slowarp` | Câu hỏi dừng ở C, câu đáp rẽ sang Db, lần sau mới về nhà |
| `gio-nhung` (Velvet Hours) | Fa thăng thứ, 54 bpm | `flow` | Viết lại (xem dưới): rơi từ C# về F#, câu đáp cao hơn một quãng ba |
| `bui-phim-dan` (Dust on the Keys) | La thứ, 54 bpm | `flow` | Giai điệu nốt đen như hộp nhạc cũ (E-C-A-C) |
| `ngu-ngon-thu-vien` (Goodnight, Old Library) | Đô thứ, 48 bpm | `flow` | Lời ru nốt trắng (Eb-G, Ab-C); hợp âm cuối Đô trưởng |

Đã soát: không hai nốt cách nửa cung ngân cùng lúc quá một phách. Ba chỗ đã sửa vì vậy: `hoa-ep` Cmaj7 thành C (quãng bảy
chỉ còn ở giai điệu, tay trái khỏi đặt B sát C), `buom-dem` Gmaj7 thành G và hình chập chờn F#-G-F# thành F#-E-F# (G5
cọ với F#4 của tay trái), `gio-nhung` ô đầu Ab thành Bb (Ab4 trên G3).

Người dùng: "các bài ổn, bài 6 không hay". `gio-nhung` viết lại: bản đầu (thánh ca chậm ở Đô thứ, 48 bpm, nốt trắng và
nốt tròn trên hợp âm rải một lần, `chord`) quá đứng yên; bản mới ở Fa thăng thứ, 54 bpm, `flow` như những bài người dùng
thấy ổn, một câu hát rơi từ C# về F#, câu đáp bắt đầu cao hơn một quãng ba (F#5); đoạn giữa La trưởng; 4:10.

## Album 9, "Small Hours Alone / Một mình giờ khuya": piano nỉ độc tấu, kiểu `ni-trung` (vòng 42)

Người dùng: "Tôi muốn sáng tác nhạc dark piano độc tấu để nghe thư giãn trước khi ngủ. Toàn bộ bản nhạc chỉ sử dụng một
tiếng Soft Felt Piano ... Piano chơi nhẹ chủ yếu ở quãng trung, đôi lúc lên trung cao; hạn chế nốt bass thấp ... Giai
điệu ít nốt, chậm, buồn nhẹ và cô tịch, phần đệm thưa, âm lượng ổn định, không cao trào. Dùng reverb mềm vừa phải ...
giữ từng nốt rõ và không gây ù."

Kiểu `ni-trung`: cây piano đứng lót nỉ người dùng chọn ở album 7 (`ke-chuyen-ni`), rõ hơn một chút (cắt cao từ 1,9 kHz
thay vì 1,5 kHz), bớt âm trầm (`EQ_SOFT_MID` 0,8), tay trái từ C3 không quãng tám, hợp âm cuối rải từ quãng trung; bỏ
tiếng vọng để từng nốt rõ; phòng mềm hơn, ngắn hơn (2,8 s, gửi 0,24); đánh khẽ, đều (30-44).

Mười khoảnh khắc một mình lúc khuya. Giai điệu ít nốt (phần lớn nốt trắng), chậm 50-56 bpm, câu hỏi và câu đáp, mỗi
lần trở lại đổi một chút; mọi đoạn cùng một độ mạnh (0,23-0,28). Đệm thưa, mỗi bài một kiểu: `dyad`, `slowarp`, `waltz`,
`deep`, `pair`, `chord`.

| Bài | Giọng, nhịp | Đệm | Ý |
|---|---|---|---|
| `tra-mot-nguoi` (Tea for One) | Rê thứ, 52 bpm | `dyad` | A-F rồi lên D và xuống |
| `o-cua-sang-den` (One Window Lit) | La thứ, 54 bpm | `slowarp` | Chờ trên E rồi bước xuống C |
| `hoi-tho-tren-kinh` (Breath on the Glass) | Mi thứ, nhịp ba, 56 bpm | `waltz` | G-B lên E rồi lắng |
| `den-duong-qua-rem` (Streetlight Through the Blinds) | Si thứ, 52 bpm | `deep` | Rơi D-C#-B, hợp âm át thứ |
| `trang-tren-san-go` (Moonlight on the Floorboards) | Fa thăng thứ, nhịp ba, 54 bpm | `waltz` | A-C# vươn lên F# rồi xuống |
| `bong-tren-tran` (Shadows on the Ceiling) | Son thứ, 50 bpm | `dyad` | D-Bb rồi G một mình, nghỉ dài |
| `can-ho-lang-im` (The Quiet Apartment) | Đô thứ, 54 bpm | `slowarp` | Eb-D-C rồi một C dài |
| `nha-ben-tat-den` (The Neighbor's Light Goes Out) | Fa thứ, 50 bpm | `pair` | C-Ab rồi F, nốt trắng |
| `nghi-ngoi-truoc-ngu` (Thoughts Before Sleep) | Đô thăng thứ, nhịp ba, 52 bpm | `waltz` | Xoay quanh G#-E và C# |
| `mot-minh-cung-on` (Alone, and Alright) | Son trưởng, 50 bpm | `chord` | D-B-G, bài trưởng duy nhất, đoạn giữa Mi thứ |

Đã soát: không nốt nào dưới C3, không quãng tám trầm, không hai nốt cách nửa cung ngân cùng lúc quá một phách (một chỗ
đã sửa: `o-cua-sang-den` ô cuối của A rút gọn, A4 trên hợp âm E, thành G#4 thay vì A4).

Người dùng, sau khi nghe album 9 trên `ni-trung`: "tôi muốn sound piano nghe dễ chịu hơn giống các bài album trước" (vòng
43). Cả mười bài sang `thu-vien`, âm thanh của album trước (Dạ khúc thư viện cũ): cây grand gần, phòng vang rộng 4,8 s,
tiếng vọng nhẹ, không Rhodes, không nâng âm trầm, tay trái từ C3; giai điệu và cách đệm giữ nguyên. Với LAION CLAP, trên
`ni-trung` cả mười bài là "a soft felt piano, intimate and muted" 100 %, "each note clear and distinct" 99-100 %, nhưng
chín bài nghiêng về "tense and unsettling" (79-99 %).

Người dùng: "tôi muốn âm thanh nhẹ nhàng liền mạch hơn, giống nhạc để ngủ hơn" (vòng 44). Kiểu mới `thu-vien-ngu`:
`thu-vien` với tiếng vọng mềm của các album ngủ người dùng thích (của `ke-chuyen-gan`: một phách sau, 0,22, mỗi lần
0,4, tối dần từ 2,2 kHz) để các nốt nối vào nhau, đánh khẽ hơn một chút (30-50). Mọi đoạn của mười bài đổi sang tay
trái rải đều không ngắt (`flow`), như ở các album đó; giai điệu giữ nguyên. Đã soát lại: không nốt dưới C3, không hai
nốt cách nửa cung ngân cùng lúc.

Người dùng: "tôi muốn tiếng vọng ít hơn, nhẹ nhàng hơn" (vòng 45). `thu-vien-ngu` sửa lại: tiếng vọng còn một nửa (0,11,
mỗi lần lặp 0,3, tối dần từ 1,8 kHz; `thu-vien` gốc là 0,16), đánh khẽ hơn nữa (giai điệu 28-46, tay trái khẽ hơn 6),
đỉnh tiếng đàn tròn hơn một chút (lọc từ 3,6 kHz thay vì 4,2). Tay trái vẫn `flow`, giai điệu giữ nguyên. Đã soát lại:
không hai nốt cách nửa cung ngân cùng lúc.

Người dùng: "tôi muốn ít trầm hơn, ít nốt mạnh quá, nhạc dễ ngủ hơn" (vòng 46). Đo lại thì nốt đánh mạnh nhất là nốt
trầm của tay trái (đầu mỗi hợp âm và giữa ô nhịp: trung vị 35, 95 % dưới 43, mạnh nhất 48), mạnh hơn cả giai điệu (32,
40, 46); ở bản thu chính thức, phần lớn những chỗ âm lượng vọt lên hơn 9 dB là ở dải trầm. `thu-vien-ngu` sửa lại:
nốt trầm không còn nhấn (`bass_accent` 0) và khẽ hơn các nốt phía trên 5 (`bass_soft`; còn 28, 34), giai điệu phồng
theo câu một nửa (`melody_swell` 3) và nốt cao nổi một nửa (`melody_lift` 0,35), không phím nào mạnh quá 40
(`velocity_cap`), tiếng búa mềm hơn (30 ms), âm trầm giảm thêm (`EQ_SOFT_LOW`: -8 dB ở 80 Hz, -5 ở 150, -2,5 ở 250). Tay
trái vẫn từ C3: thử từ D3 hay E3 thì dưới các giai điệu này tay trái hay chỉ còn một nốt để đưa (77 và 140 trên 630
hợp âm, so với 25). Mười bài chậm lại 4 bpm (46-52). Các kiểu khác giữ nguyên (đã so MIDI của 25 bài khác: không đổi).

Sau vòng 46, đo bản thu chính thức: so với độ to cả bài, âm trầm dưới 200 Hz giảm 3-5 dB ở cả mười bài, chỗ to nhất
thấp hơn ở tám bài; riêng "Nghĩ ngợi trước khi ngủ" có chỗ to nhất cao hơn (+6,2 dB so với độ to cả bài, các bài khác
+3,2 đến +5,2), ở những chỗ giai điệu (A4, C#5) và nốt C#4 của tay trái gõ cùng lúc ở mức 37-40. Bài này riêng không
phím nào mạnh quá 36 (`velocity_cap` trong bài); chín bài kia giữ nguyên.

Người dùng: "tôi muốn âm thanh nhẹ nhàng hơn nữa, dịu hơn nữa, và bạn chỉ làm mẫu 2 bài để tôi nghe nhanh" (vòng 47).
`thu-vien-ngu` sửa lại: mọi phím gõ khẽ hơn (giai điệu 26-40 và không còn bị giữ ở mức 30 mà ở 24, theo khoá mới
`melody_floor`; tay trái khẽ hơn 8; không phím nào mạnh quá 36; hợp âm cuối 24), để đàn grand vang bằng các mẫu khẽ,
tối hơn; tiếng búa mềm hơn nữa (50 ms); đỉnh tiếng đàn tròn hơn (lọc từ 2,6 kHz thay vì 3,6, và `EQ_SOFTER`: dải cao
giảm thêm 2 dB ở 2 kHz, 4 dB ở 5 kHz); âm trầm, tiếng vọng và phòng giữ nguyên. Đo MIDI mười bài: giai điệu 29 / 34 /
36 (trung vị, 95 %, cao nhất), tay trái 26 / 33 / 36, không hai nốt cách nửa cung ngân cùng lúc. Làm mẫu trước hai bài:
"Trà một người" và "Nghĩ ngợi trước khi ngủ". Các kiểu khác giữ nguyên (đã so MIDI và cách trộn của 145 bài khác:
không đổi).

Người dùng, sau khi nghe hai bài mẫu: "Muốn dịu hơn nữa" (vòng 48). Đo hai bài mẫu vòng 47: dải 2-4 kHz giảm 4,6-4,9 dB,
4-8 kHz giảm 5,5 dB, tiếng xì ở chỗ lặng không tăng. `thu-vien-ngu` sửa lại: gõ khẽ hơn nữa (giai điệu 24-36, giữ ở
22; tay trái khẽ hơn 10; không phím nào mạnh quá 33; hợp âm cuối 22), tiếng búa mềm hơn nữa (80 ms), đỉnh tiếng đàn
tròn hơn nữa (lọc từ 2 kHz, và `EQ_SOFTEST`: dải cao giảm thêm 1,5 dB ở 2 kHz, 3 dB ở 5 kHz); âm trầm, tiếng vọng và
phòng giữ nguyên. "Nghĩ ngợi trước khi ngủ" cũng hạ mức riêng của bài xuống 33. Đo MIDI mười bài: giai điệu 26 / 32 /
33, tay trái 24 / 31 / 33. Lại làm mẫu hai bài ấy trước. Các kiểu khác giữ nguyên (đã so MIDI và cách trộn: không đổi).

Người dùng, sau hai bài mẫu vòng 48: "tôi thấy là do sound piano chưa dịu, hãy đổi sang loại sound khác dịu hơn" (vòng
49). Ba mẫu ngắn (khoảng 2 phút: mở đầu, đoạn đầu, đoạn giữa Fa trưởng và đoạn kết của "Trà cho một người"), cùng nốt,
cùng tiếng vọng và phòng của album, mỗi mẫu một tiếng đàn khác: A `tra-mot-nguoi-mau-a`, đàn mô phỏng piano dạ
`model-dream` (tiếng M2 người dùng đã chọn cho "Đêm dịu"); B `tra-mot-nguoi-mau-b`, piano dạ grand ấm `model-grand`; hai
mẫu này gõ ở lớp giữa của đàn mô phỏng (37-52, cách gõ của album nâng lên 14, giữ khoảng cách giữa các nốt), giữ màu
tiếng của đàn, chỉ giảm âm trầm; C `tra-mot-nguoi-mau-c`, grand Kawai của VCSL (CC0), ấm hơn Salamander, chỉnh như
vòng 47. Người dùng chọn xong thì cả album đổi theo và bỏ ba mẫu này.

Người dùng, sau ba mẫu: "tôi vẫn thích sound cũ hơn, nhưng nhẹ nhàng như bài 9" (vòng 50). Giữ grand Salamander như
vòng 48, bỏ ba mẫu A, B, C. Đo lại thì bài 9 ("Nghĩ ngợi trước khi ngủ") không thưa nốt hơn hay đều hơn các bài khác
(1,5-1,9 nốt một giây như cả album) mà tối hơn: ở bản thu vòng 48, dải 2-4 kHz của "Trà cho một người" sáng hơn bài 9
3,7 dB. Mỗi bài giờ được chỉnh để không sáng hơn bài 9, bằng một dải cao hạ từ 1 kHz (khoá mới `piano_shelf` trong bài,
giữ nguyên màu tiếng của kiểu), tính từ phổ của bản thu vòng 46 đổi theo màu tiếng vòng 48 sao cho cả dải 1-2 kHz và
2-4 kHz không vượt bài 9: "Trà cho một người" -4 dB, "Căn hộ lặng im" -3, "Đèn đường qua rèm" và "Một mình cũng ổn"
-2,5, "Bóng trên trần" -2, "Ô cửa sáng đèn" -1,5; ba bài kia vốn đã tối bằng hoặc hơn bài 9, giữ nguyên.

## Album 10, "Songs the Night Remembers / Những khúc ca đêm còn nhớ": giai điệu hay hơn (vòng 51)

Người dùng: "sáng tác thêm album mới giai điệu hay hơn". Âm thanh giữ đúng album 9 người dùng đã duyệt (`thu-vien-ngu`:
grand Salamander gõ khẽ, tay trái từ C3 lắc đều `flow`, mỗi bài không sáng hơn "Nghĩ ngợi trước khi ngủ"); thay đổi là
cách viết giai điệu. Giai điệu album 9 gần như chỉ có nốt đen và nốt trắng chấm (2+1 hay 3 phách), ít nốt ngoài hợp âm,
câu ngắn lặp lại. Album 10 viết mỗi bài như một bài hát:

- một ý nhạc chính (motif) có nhịp riêng dễ nhớ (nốt nghịch phách, chấm dôi, móc đơn đi lên), nhắc lại và chuyển cao độ
  (sequence);
- câu hỏi, câu đáp: bốn ô đầu dừng lơ lửng (trên hợp âm át hay giọng trưởng song song), bốn ô sau về chủ âm;
- bước nhảy quãng 6 hay quãng 4 đi lên rồi đi xuống từng bậc, nốt treo và nốt dựa trên phách mạnh tan xuống (Asus4 về
  A7, nốt 11 về nốt 3), mỗi đoạn một đỉnh duy nhất;
- đoạn tương phản ở giọng trưởng song song, điệp khúc trở lại ba bốn lần, lần sau hát bè quãng ba, quãng sáu ở các nốt
  dài; kết bài nhắc lại ý chính, chậm dần.

Độ mạnh vẫn đều (0,23-0,29), không cao trào lớn. Làm mẫu trước hai bài, mỗi bài một nhịp:

| Bài | Giọng, nhịp | Hình thức | Ý chính |
|---|---|---|---|
| `gui-nguoi-phuong-xa` (A Song for Someone Far Away / Bài hát gửi người phương xa) | Rê thứ, 50 bpm | Dạo, phiên khúc, điệp khúc, phiên khúc, điệp khúc bè, cầu Ebmaj7, điệp khúc, kết | Điệp khúc nhảy quãng 6 lên trên phách hai rồi đi xuống (A-F-E-D), một Son cao duy nhất |
| `valse-radio-cu` (A Waltz on the Old Radio / Khúc valse trên radio cũ) | Son thứ, nhịp ba, 50 bpm | A, A', B, B', A bè, A', B, A, kết | Ba bậc lên rồi nhảy quãng 4 tới Mib dài (G-A-Bb, Eb); đoạn giữa Sib trưởng hát sau phách đầu |

Bài nhịp bốn của album 9 đều cần hạ dải cao (trung bình 2,2 dB), bài nhịp ba thì không, nên "Bài hát gửi người phương xa"
hạ sẵn 2,5 dB từ 1 kHz (`piano_shelf`); sẽ đo lại sau khi thu. Đã soát: không nốt nào dưới C3, MIDI gõ như album 9 (giai
điệu trung vị 26-27, cao nhất 33), không hai nốt cách nửa cung ngân cùng lúc quá nửa phách (một chỗ đã sửa trong
`valse-radio-cu`: Mib5 trên Ebmaj7 chạm Rê4 của tay trái, đổi thành Rê5).

## Học từ các phiên khác (vòng 51)

Người dùng: "hãy học hỏi các kĩ năng của các phiên khác", rồi "học hỏi kĩ năng của phiên bolero". Đã đọc (chỉ đọc, không chép
mã của kho riêng): phiên "Dark music – kiểu khác" (nhánh `dark-khac`), phiên gốc và phiên bossa nova, các phiên bolero (phối
khí thông minh, Kontakt, phối lại bài Suno, bộ master bolero, nghiên cứu thị trường), các phiên jazz, tiếng mưa, tiếng lửa.
Những điều dùng từ nay:

- Hợp âm tránh vòng quá phổ biến (i-VI-iv-V, i-VI-III-VII, i-VII-VI-V, I-V-vi-IV ...): ba bài của phiên `dark-khac` bị
  YouTube Content ID khớp nhầm, đều trên vòng i-VI-iv-V. Mỗi bài mới được dò trước khi đẩy lên (công cụ dò trong máy làm
  việc); thêm hợp âm `6`, `69`, `maj9`, `maj7#11` cho màu.
- Dạo đầu bằng chính giai điệu của bài (người dùng ở phiên bolero: "giai điệu mới không hay bằng giai điệu cũ"), đoạn nối
  nhắc lại dạo đầu; không dừng hẫng ("dừng ở chỗ 8 giây nghe rất khựng").
- Câu đáp: chính cây piano đáp lại ở chỗ giai điệu ngân dài (khoá `answer` của đoạn, nhỏ hơn giai điệu), mỗi lần nhắc lại đổi
  một chút, để cả bài không đều quá ("các nhạc cụ khác sẽ đáp lại ... để nghe cả bài không bị đều quá").
- Tay trái bỏ nốt cách nửa cung dưới giai điệu hay câu đáp (`lh_clear`), để pedal không giữ hai nốt cọ nhau.
- Cân hai tai chặt hơn (`balance_db` 0,5 dB; chuẩn của phiên gốc: không lệch quá 1 dB): bản mẫu album 10 "Bài hát gửi người
  phương xa" lệch 1,1 dB.
- Cách hỏi người dùng: mỗi lần một câu hỏi; so sánh hai bản cùng một đoạn, to bằng nhau; chưa ai nghe thì không nói là hay;
  trang nghe có nút Thích / Tạm được / Không thích khi có nhiều bài để chọn.

Các bài cũ không đổi: đã soạn lại cả 157 bài với mã mới, MIDI và mix.json giống hệt.

## Dark Academia, năm bài nhẹ nhàng, dễ chịu, buồn mà không đáng sợ: kiểu `hoc-duong` (vòng 52)

Người dùng: "hãy sáng tạo cho tôi 5 bài nhạc dark academia, giai điệu nhẹ nhàng, dễ chịu, buồn mà không đáng sợ". Âm thanh:
album 9 người dùng đã duyệt (`thu-vien-ngu`), cộng câu đáp, `lh_clear` và cân hai tai 0,5 dB (`hoc-duong`). Giai điệu viết
như các bài nhạc cổ điển thời lãng mạn (dạ khúc, valse, khúc dạo): mô-típ rõ, câu hỏi câu đáp, một đỉnh mỗi đoạn; hợp âm có
màu (add9, m9, maj7, nốt treo) và đi theo vòng quãng năm, bass đi xuống; không hợp âm giảm, không nốt trầm sâu, nên buồn mà
không đáng sợ; hai bài kết bằng hợp âm trưởng.

| Bài | Giọng, nhịp | Ý chính |
|---|---|---|
| `ban-hoc-duoi-nen` (Candlelight Study / Bàn học dưới ánh nến) | Mi thứ, 56 bpm | Dạ khúc: giữ B rồi xoay quanh như ngọn nến (B, C-B-A-B), bass đi xuống E-D-C-B; đoạn giữa Son trưởng theo vòng quãng năm; kết Mi trưởng |
| `valse-thu-kho` (The Archivist's Waltz / Khúc valse thư khố) | La thứ, nhịp ba, 54 bpm | Mỗi ô một nốt dài rồi bước xuống (C-B, B-A), leo A-B-C lên F; đoạn giữa Đô trưởng, bass đi xuống |
| `mua-thu-san-truong` (Autumn in the Old Courtyard / Mùa thu sân trường cũ) | Si thứ, 56 bpm | Lá rơi: ba nốt nhanh và một nốt dài, mỗi ô thấp hơn một bậc; gió nâng lên D-E-F#, G |
| `le-sach-cu` (Margins of an Old Book / Ghi chú bên lề sách cũ) | Fa trưởng, nhịp ba, 50 bpm | Vào sau phách đầu, một bước chấm dôi rồi một nốt dài cả ô; lần sau có bè trong đi chậm dưới nốt dài |
| `ngoi-but-nua-dem` (The Fountain Pen at Midnight / Ngòi bút lúc nửa đêm) | Son thứ, 56 bpm | Viết thư: câu ngắn có dấu phẩy (D, Bb-C, D dài); đoạn giữa Si giáng chạy móc đơn; kết Son trưởng |

Đã soát: không vòng hợp âm phổ biến nào (công cụ dò), không hai nốt cách nửa cung ngân cùng lúc quá nửa phách (ba chỗ đã sửa
trong `valse-thu-kho`: nốt A trên bass G# và C trên bass B, hợp âm đổi ở phách ba), tay trái từ C3, mỗi bài 4:30-4:50.

Người dùng, sau khi nghe năm bài (vòng 53): "bài 3 bạn thử cho âm thanh gần tai hơn 1 chút". `mua-thu-san-truong` gửi vào
phòng vang 0,18 thay vì 0,25 (vang ít hơn khoảng 3 dB) và tiếng vọng nhẹ hơn (0,07 thay vì 0,11), như cách các vòng 29 và 32
đã đưa piano lại gần; nốt, độ mạnh, màu tiếng và phòng giữ nguyên (đã so MIDI và mix.json: chỉ hai số này đổi).

Người dùng, sau bản thử: "tôi thích bản gan hon, hãy sửa lại các bản khác" (vòng 54). Cách đưa lại gần của vòng 53 thành của
chính kiểu `hoc-duong` (gửi vào phòng vang 0,18, tiếng vọng 0,07), cho cả năm bài; `mua-thu-san-truong` bỏ khoá riêng (soạn ra
y hệt bản vòng 53). Bốn bài kia chỉ đổi hai số ấy (đã so MIDI và mix.json); 157 bài cũ không đổi. Trên trang nghe, người dùng
đã chấm (với bản xa hơn) "Bàn học dưới ánh nến" tạm được, "Khúc valse thư khố" thích.

## Dark Academia, năm bài tiếp: giai điệu du dương, buồn nhẹ, không nặng nề (vòng 55)

Người dùng: "hãy sản xuất thêm 5 bài tiếp, gia điệu nhẹ nhàng du dương, buồn nhẹ mà không kinh dị, nặng nề". Trên trang nghe
của năm bài trước, người dùng chấm "Khúc valse thư khố" thích và "Bàn học dưới ánh nến" tạm được: lần này giai điệu viết liền
hơn, ít nốt trang trí, có thêm hai điệu valse (nhịp ba) như bài được thích; âm thanh `hoc-duong` gần tai như vòng 54. Hợp âm
có nhiều màu trưởng (hợp âm mượn Fm6, Abm6 cho tiếng thở dài ngọt, không u tối), không hợp âm giảm, không nốt trầm sâu; bài
nhịp bốn hạ dải cao 3 dB từ 1 kHz, bài nhịp ba 2 dB (bản gần tai trong hơn bản cũ một chút). Các bài viết từ câu nhạc bằng
một tập lệnh trong máy làm việc (`gen_da2.py`), rồi dò như năm bài trước.

| Bài | Giọng, nhịp | Ý chính |
|---|---|---|
| `van-co-ben-cua-so` (Chess by the Window / Ván cờ bên cửa sổ) | La thứ, 58 bpm | Chuỗi quãng năm đi xuống, mỗi hai ô một vòng chấm dôi đi lên rồi một nốt dài rơi từng bậc, mỗi cặp thấp hơn một cung; đoạn giữa Đô trưởng có Fm6; kết La trưởng |
| `valse-chieu-mua` (A Waltz for a Rainy Afternoon / Valse chiều mưa) | Rê thứ, nhịp ba, 56 bpm | Như valse được thích: mỗi ô một nốt dài rồi một bước, bass đi xuống D-C-Bb-A; đoạn giữa đi xuống theo quãng năm |
| `trang-sach-lat-gio` (Pages in the Wind / Trang sách lật trong gió) | Son trưởng, nhịp ba, 56 bpm | Giai điệu chảy bằng móc đơn như trang sách lật, mỗi gợn thấp hơn một bậc; đoạn giữa Mi thứ buồn nhẹ |
| `tieng-dan-phong-ben` (Music from the Next Room / Tiếng đàn phòng bên) | Fa thăng thứ, 54 bpm | Câu hát leo từng bậc tới nốt dài, nốt treo trên C#7; đoạn giữa La trưởng leo Bm9, C#m7, Dmaj7 |
| `la-thu-niem-sap` (A Letter Sealed with Wax / Lá thư niêm sáp) | Mi giáng trưởng, 54 bpm | Như thánh ca chảy: leo hợp âm Eb lên G cao; thở dài qua Abm6 (Eb-Cb-Bb); đoạn giữa Đô thứ, bass đi xuống C-Bb-Ab-G |

Đã soát: không vòng hợp âm phổ biến nào (ba chỗ đã đổi ở chỗ nối các đoạn: valse dùng Gm/Bb thay Bbmaj7, giữ bass đi xuống;
"Trang sách" Am9-D7 thay Cmaj7-D7 trước đoạn Mi thứ; "Tiếng đàn phòng bên" đoạn giữa bắt đầu Bm9; "Lá thư" Fm7/Ab thay
Abmaj7, giữ bass), không hai nốt cách nửa cung ngân cùng lúc, tay trái từ C3, mỗi bài 4:30-4:50.

## Album "Candlelight and Old Pages / Ánh nến và trang sách cũ": mười bài Dark Academia (vòng 56)

Người dùng: "hãy đóng gói 10 bài thành 1 album". Mười bài của vòng 52-55, đều bản gần tai `hoc-duong` người dùng chọn, giữ
thứ tự như trên trang nghe (bài 1-10), kết bằng bài giọng trưởng "Lá thư niêm sáp". Tệp WAV lấy nguyên mẫu từ bản thu FLAC
(16-bit, 44,1 kHz, đã ở -16 LUFS, đỉnh thật -1,5 dBTP, nên không đổi một mẫu nào), thẻ chỉ có tên bài; tổng 45:55, hai phần
zip (dưới 400 MiB mỗi phần, phần nào cũng có bìa và Tracklist). Bìa vẽ mới bằng SVG (không ảnh chụp, không tranh của ai):
bàn học đêm, ngọn nến, chồng sách với lọ mực, lá thư niêm sáp, cuốn sách mở và cây bút máy, kệ sách, cửa sổ vòm có trăng
khuyết. Ghi công Salamander Grand Piano (Alexander Holm, CC BY 3.0) trong Tracklist.

| Số | English title | Tên tiếng Việt | Giọng | BPM | Dài |
|---|---|---|---|---|---|
| 01 | Candlelight Study | Bàn học dưới ánh nến | E minor | 56 | 4:36 |
| 02 | The Archivist's Waltz | Khúc valse thư khố | A minor, 3/4 | 54 | 4:38 |
| 03 | Autumn in the Old Courtyard | Mùa thu sân trường cũ | B minor | 56 | 4:36 |
| 04 | Margins of an Old Book | Ghi chú bên lề sách cũ | F major, 3/4 | 50 | 4:30 |
| 05 | The Fountain Pen at Midnight | Ngòi bút lúc nửa đêm | G minor | 56 | 4:36 |
| 06 | Chess by the Window | Ván cờ bên cửa sổ | A minor | 58 | 4:27 |
| 07 | A Waltz for a Rainy Afternoon | Valse chiều mưa | D minor, 3/4 | 56 | 4:29 |
| 08 | Pages in the Wind | Trang sách lật trong gió | G major, 3/4 | 56 | 4:29 |
| 09 | Music from the Next Room | Tiếng đàn phòng bên | F# minor | 54 | 4:47 |
| 10 | A Letter Sealed with Wax | Lá thư niêm sáp | Eb major | 54 | 4:47 |

## Chơi như nghệ sĩ: `perform.py`, kiểu `nghe-si` và "Người thắp đèn cuối cùng" (vòng 57)

Người dùng gửi một bài tham khảo và muốn: "u buồn nhưng dễ chịu; bí ẩn nhưng không kinh dị; có giai điệu nhưng không gây mất
tập trung; có cảm xúc biểu diễn như nghệ sĩ piano thật; không lặp đi lặp lại một công thức sáng tác", làm trước một bài. Chỉ
đo âm thanh và cách chơi của bài đó (trong máy làm việc, không đưa vào đây), không lấy giai điệu hay hoà âm: valse chậm,
nhịp đều (lệch 3 %), giai điệu gõ mạnh hơn nốt trong hợp âm rất nhiều, trầm khẽ nhất, câu to câu nhỏ cách nhau 11 LU (các
bài trước 6), mỗi lần trở lại đổi cách đệm.

- `dark/perform.py`: bài viết từng nốt cho hai tay, từng bè (`voices`), mỗi đoạn một cách đệm riêng, rồi được chơi như
  người: nhịp thở theo đúng độ dài từng câu (không còn bốn ô một câu), chần chừ trước nốt cao nhất, nghỉ lấy hơi, giữ nốt;
  giai điệu nổi trên nốt đệm (11) và trầm (12); hợp âm lệch nhau vài phần trăm giây, có chỗ rải; nốt hoa mỹ lách vào trước
  phách; câu chạy bắt đầu chậm, dồn rồi lắng; pedal thay ngay sau khi hợp âm mới vang, và nhả nhanh khi giai điệu bước nửa
  cung (nốt cũ không rít với nốt mới). MIDI tính bằng mili giây.
- Kiểu `nghe-si`: Salamander, gõ từ khẽ tới vừa (33-56, đúng các lớp mẫu đẹp của đàn), không tiếng vọng, phòng 4,8 s gửi 0,2,
  màu tiếng chỉnh theo phổ trung bình của bài tham khảo (`EQ_ARTIST`).
- `nguoi-thap-den` (The Last Lamplighter / Người thắp đèn cuối cùng), Đô thứ, nhịp ba, 75 ô, khoảng 3:35, tám đoạn: sương
  (quãng năm chồng, hai đốm lửa), bước chân (valse thưa, câu 5 + 6 ô), đi xa hơn (tay trái chảy), những ngọn đèn (Lab, Si,
  Rê, mỗi ngọn sáng thêm một quãng ba; chủ đề ở quãng tám; câu chạy rơi xuống một nốt Si), quảng trường (bè hợp xướng Mi
  trưởng quanh nốt Si đó), tuyết (giai điệu ở tay trái), nhớ lại (như hộp nhạc), ngọn đèn cuối: nốt cuối cùng mới là Đô
  trưởng. 167 bài cũ soạn ra y như trước.

## Ba bản V2 của "Người thắp đèn cuối cùng": piano nỉ, tiết chế, đàn dây rất khẽ (vòng 58)

Người dùng: bản đầu "khá tốt, đặc biệt về sáng tác, hòa âm và khả năng phát triển chủ đề", nhưng còn thiên về Romantic và
Cinematic; muốn "Dark Academia Ambient Neoclassical Piano: intimate, melancholic, mysterious, comforting, understated,
emotionally restrained", nghe được ba tiếng liền khi đọc sách. Giữ bản gốc `nguoi-thap-den`, làm ba bản cùng độ lớn
(-16 LUFS):

- `nguoi-thap-den-v2a`: MIDI y nguyên từng byte (`"like": "nguoi-thap-den"`), chỉ đổi âm thanh sang kiểu `nghe-si-ni`:
  piano đứng Yamaha của VCSL (CC0) bọc nỉ, chỉ dùng lớp mẫu đánh khẽ, lót dưới 4 dB bằng Salamander ở những lớp khẽ nhất
  (`soft_layers`, `retuned`), búa êm hơn (20-30 ms), ấm dưới 350 Hz, tối từ 1 kHz, bass không đưa vào phòng; phòng sâu
  mới `deep` (`render_samples.deep_ir`: tiếng dội từng bức tường của một gian 23 x 14,5 x 8,5 m rồi đuôi vang tắt hai nấc,
  tính ra chứ không phải bản thu).
- `nguoi-thap-den-v2b`: âm thanh ấy, viết lại cách đàn: đoạn những ngọn đèn 195 nốt còn 122 (-37 %), không quãng tám, không
  câu chạy, chủ đề về quãng giữa, có chỗ thở sau mỗi ngọn đèn; đoạn ấy không còn to hơn các đoạn quanh nó (bản gốc to hơn
  3 dB); bước chân, tuyết, nhớ lại giữ nguyên nốt, chỉ gõ khẽ hơn; giai điệu nổi trên đệm 8 thay vì 11.
- `nguoi-thap-den-v2c`: V2B y nguyên, thêm một bè dây kéo liền (cello hoặc viola, không bao giờ cả hai), khẽ hơn piano
  khoảng 18 dB (`strings` theo tên đoạn, `Performance.bow`): cello đi xuống từng bậc, viola giữ nốt chung khi đèn đổi giọng,
  cello hát chủ đề thấp một quãng tám; đoạn sương, nốt Si đơn độc và nốt cuối để piano một mình.

## V3: cùng một bản MIDI trên những cây piano thật (vòng 59)

Người dùng và ChatGPT so V2B với bài tham khảo: phần viết đã đạt, nhưng "tiếng đàn V2 đang hơi đục, thiếu chi tiết, thiếu độ
trong và độ tự nhiên của piano acoustic"; 1,5-5 kHz của V2B là -37,0 dB so với cả bài, bài tham khảo -26,6 (đo lại độc lập:
đúng). "Không tăng EQ một cách máy móc", đóng băng MIDI của V2B, chỉ làm lại tiếng đàn và không gian.

Vì sao V2 đục (đo được): cả hai cây đàn chỉ chơi lớp mẫu khẽ nhất dù gõ mạnh hay nhẹ (hai mẫu luân phiên của lớp ấy lệch nhau
tới 25 dB ở dải cao; từ lực 25 lên 51 chỉ to thêm 1,7 dB); EQ cắt 5 dB quanh 2 kHz; hai đàn vào lệch nhau 9 ms, lại bị làm mềm
20-30 ms; tiếng vang chỉ khẽ hơn đàn 2,6 dB. Hai đàn chồng nhau có triệt pha nhưng nhẹ (12 % số nốt mất hơn 1,5 dB ở âm cơ bản).

Năm bản, cùng một tệp `piano.mid` với V2B (trùng từng byte), không đàn dây, -16 LUFS, đỉnh dưới -1,5 dBTP, cùng một phòng nhỏ
(11 x 7,5 x 4,2 m, 2 giây, tiếng phòng khẽ hơn đàn khoảng 11 dB):

| Bản | Kiểu | Đàn |
|---|---|---|
| `nguoi-thap-den-v3a` | `that-grand` | Chỉ Salamander (CC-BY 3.0, Alexander Holm), bảng lực gốc của thư viện, không làm mềm đầu nốt; chỉ bớt 2 dB dưới 100 Hz |
| `nguoi-thap-den-v3b` | `that-upright` | Chỉ Yamaha đứng của VCSL (CC0): sáu lần thu mỗi nốt trả lời theo lực đánh |
| `nguoi-thap-den-v3c` | `that-doi` | Bộ V2 tinh chỉnh: upright lo 95-1300 Hz, Salamander (đảo cực) lo phần còn lại, vào cùng lúc; chỉ 1 % số nốt còn mất hơn 1,5 dB ở âm cơ bản (V2: 12 %); làm mềm 4 ms |
| `nguoi-thap-den-v3d` | `that-ni` | Meta Piano 1.0.1 (Meta Open Sound, CC0), "felt-damped upright", 88 phím x 4 lực |
| `nguoi-thap-den-v3d2` | `that-ni-cu` | Upright Fuchs & Möhr có dải nỉ trước dây, Tom Guder thu (public domain), 88 phím x 2 lực, lên dây lại từng phím |

`dark/recorded_pianos.py` (bước "Real uprights" của Actions) tải ba cây upright về lúc dựng, không lưu mẫu nào ở đây: mỗi lực
đánh được trả lời bằng lần thu gõ mạnh gần đúng như thế (đánh mạnh thì sáng vì chính cây đàn sáng, không vì EQ), các phím cạnh
nhau được kéo về gần nhau, tiếng thịch của thùng đàn dưới mỗi nốt (20-60 Hz) được cắt, hai kênh bớt ngược pha để loa điện thoại không nuốt nốt, tiếng xì chỉ hạ 12 dB chứ không cắt sạch
(cắt sạch thì nghe như đồ giả). `render_samples.py` có thêm: cỡ phòng (`size`), làm trễ một bè (`delay_ms`), đảo cực
(`flip`), trần đỉnh riêng (`ceiling_db`, `most_limiting_db`). 171 bài cũ soạn ra y như trước.
