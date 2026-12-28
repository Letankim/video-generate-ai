import type { SceneTime } from './sceneCatalog';

export interface IllustratedSceneItem {
  id: string;
  keyword: string;
  label: string;
  group: string;
  time: SceneTime;
  illustrated: true;
  isNew?: boolean;
  thumbUrl: string;
}

/** 48 studio-grade hand-drawn 2D illustrated JPG backgrounds in tong_tai/nen/ (2420x1351). */
export const ILLUSTRATED_SCENES: IllustratedSceneItem[] = [
  // Văn phòng & Phòng họp (10)
  { id: 'vp_open_space', keyword: 'văn phòng mở', label: 'Văn phòng mở Startup (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/vp_open_space.jpg' },
  { id: 'vp_tang_ca_dem', keyword: 'văn phòng tăng ca đêm', label: 'Văn phòng tăng ca đêm (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'dem', illustrated: true, isNew: true, thumbUrl: '/kt/nen/vp_tang_ca_dem.jpg' },
  { id: 'vp_hanh_lang', keyword: 'hành lang văn phòng', label: 'Hành lang kính & thang máy (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/vp_hanh_lang.jpg' },
  { id: 'vp_pantry', keyword: 'pantry văn phòng', label: 'Góc nghỉ Pantry & cà phê (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'chieu', illustrated: true, isNew: true, thumbUrl: '/kt/nen/vp_pantry.jpg' },
  { id: 'vp_le_tan', keyword: 'sảnh lễ tân', label: 'Sảnh lễ tân hạng A (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/vp_le_tan.jpg' },
  { id: 'vp_hop_kinh', keyword: 'phòng họp kính', label: 'Phòng họp vách kính sáng (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/vp_hop_kinh.jpg' },
  { id: 'vp_hop_hd_dem', keyword: 'phòng họp hội đồng đêm', label: 'Phòng họp hội đồng đêm (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'dem', illustrated: true, isNew: true, thumbUrl: '/kt/nen/vp_hop_hd_dem.jpg' },
  { id: 'vp_ban_cong', keyword: 'ban công văn phòng', label: 'Ban công văn phòng chiều (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'chieu', illustrated: true, isNew: true, thumbUrl: '/kt/nen/vp_ban_cong.jpg' },
  { id: 'phong_tong_tai', keyword: 'phòng tổng tài', label: 'Phòng tổng tài panorama (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'sang', illustrated: true, thumbUrl: '/kt/nen/phong_tong_tai.jpg' },
  { id: 'phong_hop', keyword: 'phòng họp công ty', label: 'Phòng họp công ty (Tranh HD)', group: 'Tranh vẽ tay HD · Văn phòng', time: 'sang', illustrated: true, thumbUrl: '/kt/nen/phong_hop.jpg' },

  // Cà phê & Ẩm thực Việt (5)
  { id: 'quan_ca_phe', keyword: 'quán cà phê', label: 'Quán cà phê ban ngày (Tranh HD)', group: 'Tranh vẽ tay HD · Ẩm thực & Cà phê', time: 'sang', illustrated: true, thumbUrl: '/kt/nen/quan_ca_phe.jpg' },
  { id: 'cafe_mua_dem', keyword: 'quán cà phê mưa', label: 'Quán cà phê đêm mưa (Tranh HD)', group: 'Tranh vẽ tay HD · Ẩm thực & Cà phê', time: 'mua', illustrated: true, isNew: true, thumbUrl: '/kt/nen/cafe_mua_dem.jpg' },
  { id: 'cafe_san_vuon', keyword: 'cà phê sân vườn', label: 'Cà phê sân vườn nắng sớm (Tranh HD)', group: 'Tranh vẽ tay HD · Ẩm thực & Cà phê', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/cafe_san_vuon.jpg' },
  { id: 'quan_pho_viet', keyword: 'quán phở việt', label: 'Quán phở Việt Nam buổi sáng (Tranh HD)', group: 'Tranh vẽ tay HD · Ẩm thực & Cà phê', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/quan_pho_viet.jpg' },
  { id: 'nha_hang_sang', keyword: 'nhà hàng sang', label: 'Nhà hàng Việt sang trọng (Tranh HD)', group: 'Tranh vẽ tay HD · Ẩm thực & Cà phê', time: 'dem', illustrated: true, isNew: true, thumbUrl: '/kt/nen/nha_hang_sang.jpg' },

  // Nhà ở, Biệt thự & Tết Việt (10)
  { id: 'chung_cu_sang', keyword: 'chung cư hiện đại', label: 'Phòng khách chung cư sáng (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/chung_cu_sang.jpg' },
  { id: 'penthouse_dem', keyword: 'penthouse đêm', label: 'Penthouse kính tràn đêm (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'dem', illustrated: true, isNew: true, thumbUrl: '/kt/nen/penthouse_dem.jpg' },
  { id: 'bep_hien_dai', keyword: 'bếp hiện đại', label: 'Phòng bếp đảo hiện đại (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/bep_hien_dai.jpg' },
  { id: 'home_office', keyword: 'phòng làm việc tại nhà', label: 'Góc làm việc tại nhà (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/home_office.jpg' },
  { id: 'phong_ngu_hien_dai', keyword: 'phòng ngủ hiện đại', label: 'Phòng ngủ tối giản chiều (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'chieu', illustrated: true, isNew: true, thumbUrl: '/kt/nen/phong_ngu_hien_dai.jpg' },
  { id: 'ban_cong_cc_dem', keyword: 'ban công chung cư đêm', label: 'Ban công chung cư đêm (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'dem', illustrated: true, isNew: true, thumbUrl: '/kt/nen/ban_cong_cc_dem.jpg' },
  { id: 'hanh_lang_cc', keyword: 'hành lang chung cư', label: 'Hành lang căn hộ chung cư (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/hanh_lang_cc.jpg' },
  { id: 'san_nha_que_tet', keyword: 'sân nhà quê tết', label: 'Sân nhà quê đón Tết (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/san_nha_que_tet.jpg' },
  { id: 'biet_thu_trong', keyword: 'biệt thự', label: 'Phòng khách biệt thự (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'sang', illustrated: true, thumbUrl: '/kt/nen/biet_thu_trong.jpg' },
  { id: 'cong_biet_thu_mua', keyword: 'cổng biệt thự', label: 'Cổng biệt thự đêm mưa (Tranh HD)', group: 'Tranh vẽ tay HD · Nhà ở & Tết Việt', time: 'mua', illustrated: true, thumbUrl: '/kt/nen/cong_biet_thu_mua.jpg' },

  // Y tế & Làm đẹp (5)
  { id: 'phong_benh_vip', keyword: 'phòng bệnh vip', label: 'Phòng bệnh hạng sang (Tranh HD)', group: 'Tranh vẽ tay HD · Y tế & Spa', time: 'sang', illustrated: true, thumbUrl: '/kt/nen/phong_benh_vip.jpg' },
  { id: 'hanh_lang_bv_dem', keyword: 'hành lang bệnh viện đêm', label: 'Hành lang bệnh viện đêm (Tranh HD)', group: 'Tranh vẽ tay HD · Y tế & Spa', time: 'dem', illustrated: true, isNew: true, thumbUrl: '/kt/nen/hanh_lang_bv_dem.jpg' },
  { id: 'phong_kham_bs', keyword: 'phòng khám bác sĩ', label: 'Phòng khám tư vấn bác sĩ (Tranh HD)', group: 'Tranh vẽ tay HD · Y tế & Spa', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/phong_kham_bs.jpg' },
  { id: 'phong_cap_cuu', keyword: 'phòng cấp cứu', label: 'Phòng hồi sức cấp cứu ICU (Tranh HD)', group: 'Tranh vẽ tay HD · Y tế & Spa', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/phong_cap_cuu.jpg' },
  { id: 'nha_thuoc_spa', keyword: 'spa chăm sóc da', label: 'Phòng Spa & Dược mỹ phẩm (Tranh HD)', group: 'Tranh vẽ tay HD · Y tế & Spa', time: 'chieu', illustrated: true, isNew: true, thumbUrl: '/kt/nen/nha_thuoc_spa.jpg' },

  // Giáo dục & Đời sống sinh viên (4)
  { id: 'lop_hoc_hien_dai', keyword: 'lớp học hiện đại', label: 'Lớp học hiện đại tràn nắng (Tranh HD)', group: 'Tranh vẽ tay HD · Giáo dục', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/lop_hoc_hien_dai.jpg' },
  { id: 'thu_vien_sach', keyword: 'thư viện đại học', label: 'Thư viện đại học (Tranh HD)', group: 'Tranh vẽ tay HD · Giáo dục', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/thu_vien_sach.jpg' },
  { id: 'san_truong_vn', keyword: 'sân trường việt nam', label: 'Sân trường Việt Nam cổ (Tranh HD)', group: 'Tranh vẽ tay HD · Giáo dục', time: 'chieu', illustrated: true, isNew: true, thumbUrl: '/kt/nen/san_truong_vn.jpg' },
  { id: 'ky_tuc_xa_sv', keyword: 'ký túc xá sinh viên', label: 'Ký túc xá sinh viên tối (Tranh HD)', group: 'Tranh vẽ tay HD · Giáo dục', time: 'dem', illustrated: true, isNew: true, thumbUrl: '/kt/nen/ky_tuc_xa_sv.jpg' },

  // Tiệc cưới, Khách sạn & Kịch tính (6)
  { id: 'le_duong', keyword: 'lễ đường', label: 'Lễ đường đám cưới (Tranh HD)', group: 'Tranh vẽ tay HD · Sự kiện & Kịch tính', time: 'sang', illustrated: true, thumbUrl: '/kt/nen/le_duong.jpg' },
  { id: 'sanh_tiec', keyword: 'sảnh tiệc', label: 'Sảnh tiệc sang trọng (Tranh HD)', group: 'Tranh vẽ tay HD · Sự kiện & Kịch tính', time: 'dem', illustrated: true, thumbUrl: '/kt/nen/sanh_tiec.jpg' },
  { id: 'phong_co_dau', keyword: 'phòng cô dâu', label: 'Phòng trang điểm cô dâu (Tranh HD)', group: 'Tranh vẽ tay HD · Sự kiện & Kịch tính', time: 'sang', illustrated: true, thumbUrl: '/kt/nen/phong_co_dau.jpg' },
  { id: 'cua_khach_san', keyword: 'cửa khách sạn', label: 'Trước cửa khách sạn đêm (Tranh HD)', group: 'Tranh vẽ tay HD · Sự kiện & Kịch tính', time: 'dem', illustrated: true, thumbUrl: '/kt/nen/cua_khach_san.jpg' },
  { id: 'ham_xe', keyword: 'hầm xe', label: 'Hầm để xe tòa nhà (Tranh HD)', group: 'Tranh vẽ tay HD · Sự kiện & Kịch tính', time: 'dem', illustrated: true, thumbUrl: '/kt/nen/ham_xe.jpg' },
  { id: 'nha_kho_hoang', keyword: 'nhà kho hoang', label: 'Nhà kho bỏ hoang đêm (Tranh HD)', group: 'Tranh vẽ tay HD · Sự kiện & Kịch tính', time: 'dem', illustrated: true, thumbUrl: '/kt/nen/nha_kho_hoang.jpg' },

  // Cổ trang & Cung đình Đại Việt (8)
  { id: 'dai_dien', keyword: 'đại điện hoàng cung', label: 'Đại điện hoàng cung (Tranh HD)', group: 'Tranh vẽ tay HD · Cổ trang & Cung đình Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/dai_dien.jpg' },
  { id: 'ngu_hoa_vien', keyword: 'ngự hoa viên', label: 'Ngự hoa viên / Vườn thượng uyển (Tranh HD)', group: 'Tranh vẽ tay HD · Cổ trang & Cung đình Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/ngu_hoa_vien.jpg' },
  { id: 'nha_lao_co', keyword: 'nhà lao', label: 'Nhà lao / Ngục tối (Tranh HD)', group: 'Tranh vẽ tay HD · Cổ trang & Cung đình Việt', time: 'dem', illustrated: true, isNew: true, thumbUrl: '/kt/nen/nha_lao_co.jpg' },
  { id: 'khue_phong', keyword: 'khuê phòng', label: 'Khuê phòng / Tẩm cung (Tranh HD)', group: 'Tranh vẽ tay HD · Cổ trang & Cung đình Việt', time: 'chieu', illustrated: true, isNew: true, thumbUrl: '/kt/nen/khue_phong.jpg' },
  { id: 'san_hoang_cung', keyword: 'sân hoàng cung', label: 'Sân hoàng cung / Ngọ môn (Tranh HD)', group: 'Tranh vẽ tay HD · Cổ trang & Cung đình Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/san_hoang_cung.jpg' },
  { id: 'pho_co', keyword: 'phố cổ xưa', label: 'Phố cổ xưa / Kinh thành (Tranh HD)', group: 'Tranh vẽ tay HD · Cổ trang & Cung đình Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/pho_co.jpg' },
  { id: 'dao_quan', keyword: 'đạo quán', label: 'Đạo quán / Chùa cổ trên núi (Tranh HD)', group: 'Tranh vẽ tay HD · Cổ trang & Cung đình Việt', time: 'sang', illustrated: true, isNew: true, thumbUrl: '/kt/nen/dao_quan.jpg' },
  { id: 'hieu_thuoc_nam', keyword: 'hiệu thuốc nam', label: 'Hiệu thuốc nam / Y quán cổ (Tranh HD)', group: 'Tranh vẽ tay HD · Cổ trang & Cung đình Việt', time: 'chieu', illustrated: true, isNew: true, thumbUrl: '/kt/nen/hieu_thuoc_nam.jpg' },
];
