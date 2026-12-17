// Dữ liệu 20 vùng luyện cấp Lv1-200 — dùng chung cho hub maps.html và các trang zone.
export const ZONES = [
 {n:"Hẻm Núi Doanh Trại", theme:"canyon",  ground:["#c9a86a","#b8945a","#d8bc82"], accent:0xb8542e, prop:"tent",    mobs:["Sơn Tặc","Lính Doanh Trại","Sói Hẻm Núi"], boss:"Sơn Tặc Vương"},
 {n:"Rừng Trúc Xanh",      theme:"bamboo",  ground:["#7fae56","#6d9c48","#93c06a"], accent:0x2e7d4f, prop:"bamboo",  mobs:["Trúc Yêu","Hầu Rừng","Kiếm Khách Lạc"], boss:"Trúc Lâm Lão Yêu"},
 {n:"Đồng Cỏ Giang Nam",  theme:"grass",   ground:["#9cbf62","#8ab254","#b0d07a"], accent:0xe0a83a, prop:"tree",    mobs:["Trâu Điên","Ong Độc","Cướp Đồng"], boss:"Ngưu Ma Vương"},
 {n:"Bãi Cát Sông Hoàng", theme:"sand",    ground:["#e0c184","#d4ae6e","#ecd09a"], accent:0x3a8ab8, prop:"rock",    mobs:["Cua Cát","Thủy Tặc","Rắn Sa Mạc"], boss:"Hoàng Hà Thủy Quái"},
 {n:"Rừng Thông Tuyết",    theme:"snow",    ground:["#e8f0f4","#d8e6ee","#f4f9fc"], accent:0x5a86b8, prop:"pine",    mobs:["Sói Tuyết","Yêu Tinh Băng","Thợ Săn Ma"], boss:"Tuyết Sơn Lang Vương"},
 {n:"Đầm Lầy U Minh",     theme:"swamp",   ground:["#6a7a4a","#5a6a3e","#7c8c58"], accent:0x8ac83a, prop:"dead",    mobs:["Cóc Độc","Ma Trơi","Đỉa Khổng Lồ"], boss:"Đầm Lầy Quỷ Mẫu"},
 {n:"Sa Mạc Cát Vàng",    theme:"desert",  ground:["#e8c87a","#dcb562","#f2d894"], accent:0xc8641e, prop:"cactus",  mobs:["Bọ Cạp Cát","Mộc Nãi Y","Cướp Sa Mạc"], boss:"Sa Mạc Chi Vương"},
 {n:"Núi Lửa Dung Nham",  theme:"lava",    ground:["#63463e","#553a34","#72524a"], accent:0xff5a1e, prop:"lava",    mobs:["Quỷ Lửa","Đá Sống","Dơi Dung Nham"], boss:"Hỏa Diệm Ma Quân"},
 {n:"Đảo Ngọc Biển Đông", theme:"island",  ground:["#e6d49a","#dcc684","#f2e4b2"], accent:0x1e9ab8, prop:"palm",    mobs:["Cướp Biển","Cua Khổng Lồ","Hải Yêu"], boss:"Hải Tặc Thuyền Trưởng"},
 {n:"Nghĩa Địa Hoang",    theme:"grave",   ground:["#7a7a6e","#6a6a5e","#8a8a7c"], accent:0x9a7ac8, prop:"grave",   mobs:["Cương Thi","Hồn Ma","Quạ Đen"], boss:"Thi Vương Ngàn Năm"},
 {n:"Thung Lũng Hoa Đào", theme:"peach",   ground:["#a8c878","#96ba66","#bad68c"], accent:0xf28ab8, prop:"cherry",  mobs:["Đào Hoa Yêu","Bướm Độc","Hồ Ly Tinh"], boss:"Đào Hoa Tiên Tử Hắc Hóa"},
 {n:"Hầm Mỏ Cổ",          theme:"mine",    ground:["#6e5a48","#5e4c3c","#7e6a56"], accent:0xf2c83a, prop:"crystal", mobs:["Dơi Hầm","Golem Đá","Thợ Mỏ Ma"], boss:"Mỏ Cổ Cự Nhân"},
 {n:"Cao Nguyên Gió",     theme:"plateau", ground:["#b8a878","#a89868","#c8b888"], accent:0x7ab8e0, prop:"rock",    mobs:["Ưng Gió","Ngựa Hoang Điên","Du Mục Tặc"], boss:"Cao Nguyên Ưng Vương"},
 {n:"Rừng Mưa Nhiệt Đới", theme:"jungle",  ground:["#4e8a3e","#407838","#5e9c4c"], accent:0xe03a6a, prop:"tree",    mobs:["Báo Rừng","Rắn Hổ Mang","Thổ Dân Hắc Ám"], boss:"Rừng Sâu Hổ Vương"},
 {n:"Thành Cổ Bỏ Hoang",  theme:"ruins",   ground:["#a89a80","#988a70","#b8aa92"], accent:0xb83a2e, prop:"pillar",  mobs:["Lính Cổ Hồn","Tượng Đá Sống","Kẻ Trộm Mộ"], boss:"Cổ Thành Thủ Hộ Giả"},
 {n:"Băng Cung Cực Bắc",  theme:"ice",     ground:["#cfe8f4","#bcdcf0","#e2f2fa"], accent:0x3a6ad8, prop:"ice",     mobs:["Gấu Băng","Băng Yêu","Kỵ Sĩ Băng"], boss:"Băng Cung Nữ Hoàng"},
 {n:"Hỏa Diệm Sơn",       theme:"fire",    ground:["#8a4a30","#7a3e28","#9a5a3a"], accent:0xff8a1e, prop:"lava",    mobs:["Hỏa Ngưu","Quỷ Diệm","Phượng Hoàng Hắc"], boss:"Hỏa Diệm Sơn Thần"},
 {n:"Thiên Sơn Tuyết Liên",theme:"tian",   ground:["#dcecf2","#c8dde8","#ecf6fa"], accent:0xe05a8a, prop:"pine",    mobs:["Tuyết Liên Yêu","Kiếm Tiên Lạc","Đại Bàng Tuyết"], boss:"Thiên Sơn Đồng Lão Hắc Hóa"},
 {n:"Hoàng Cung Cấm Địa", theme:"palace",  ground:["#b8a888","#a89878","#c8b898"], accent:0xd8a81e, prop:"pillar",  mobs:["Cấm Vệ Quân","Thái Giám Ám Vệ","Thích Khách Cung"], boss:"Cấm Địa Đại Nội Tổng Quản"},
 {n:"Ma Giới Chi Môn",    theme:"demon",   ground:["#6a5878","#5c4c6a","#7a6888"], accent:0xc83aff, prop:"crystal", mobs:["Ma Binh","Quỷ Tướng","Hắc Long Nhỏ"], boss:"Ma Giới Chi Chủ"},
];
export const zoneRange = i => [i*10+1, i*10+10];           // vùng i (0-based): Lv i*10+1 .. i*10+10
export const bossLevel = i => i*10+10;                      // boss Lv10,20,...,200
export const SAVE_KEY = "truong-an-save-v1";
export function loadSave(){ try{ const s=JSON.parse(localStorage.getItem(SAVE_KEY)||"{}");
  return {lv:Math.min(200,Math.max(1,s.lv||1)), xp:s.xp||0, gold:s.gold||0,
    bestCombo:s.bestCombo||0, kills:s.kills||0, questStage:s.questStage||0,
    equip:s.equip||{sword:0,armor:0,boots:0}}; }
  catch(e){ return {lv:1,xp:0,gold:0,bestCombo:0,kills:0,questStage:0,equip:{sword:0,armor:0,boots:0}}; } }
export function storeSave(s){ try{ localStorage.setItem(SAVE_KEY, JSON.stringify(s)); }catch(e){} }
