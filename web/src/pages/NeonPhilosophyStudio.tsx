import React, { useMemo, useRef, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Collapse,
  Divider,
  Drawer,
  Dropdown,
  Empty,
  Form,
  Input,
  List,
  Pagination,
  Row,
  Select,
  Slider,
  Space,
  Switch,
  Tabs,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  AppstoreOutlined,
  BulbOutlined,
  CheckCircleOutlined,
  ControlOutlined,
  CopyOutlined,
  MoreOutlined,
  PictureOutlined,
  PlusOutlined,
  RocketOutlined,
  SearchOutlined,
  TeamOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import {
  apiFetch,
  getVoiceSettings,
  getWatermarkPrefs,
  MeResponse,
  MusicTrack,
  saveWatermarkPrefs,
  WatermarkSelection,
} from '../lib/api';
import { MUSIC_OPTIONS_FALLBACK } from '../data/templates';
import {
  expandPhilosophyScenes,
  PHILOSOPHY_ACCENTS,
  PHILOSOPHY_ACCESSORIES,
  PHILOSOPHY_ACCESSORY_COUNT,
  PHILOSOPHY_ARCH_COUNT,
  PHILOSOPHY_BASE_COUNT,
  PHILOSOPHY_DOMAINS,
  PHILOSOPHY_METAPHOR_COUNT,
  PHILOSOPHY_METAPHOR_STYLE_COUNT,
  PHILOSOPHY_METAPHOR_STYLES,
  PHILOSOPHY_METAPHORS,
  PHILOSOPHY_OUTFIT_COUNT,
  PHILOSOPHY_OUTFITS,
  PHILOSOPHY_POSE_COUNT,
  PHILOSOPHY_POSES,
  PHILOSOPHY_POSITION_COUNT,
  PHILOSOPHY_POSITIONS,
  PHILOSOPHY_TOTAL_ELEMENTS,
  PHILOSOPHY_TOTAL_SCENES,
  PHILOSOPHY_VARIANT_COUNT,
  PHILOSOPHY_VARIANTS,
} from '../data/philosophyCatalog';
import { buildVoiceSelectOptions, VOICE_SPEED_OPTIONS, VOICE_STYLE_OPTIONS, VoiceStyleId } from '../lib/voiceCatalog';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VoiceTagToolbar } from '../components/VoiceTagToolbar';
import { WatermarkSelector } from '../components/WatermarkSelector';
import { ExternalPromptModal } from '../components/ExternalPromptModal';

interface Props {
  me: MeResponse | null;
  musicList: MusicTrack[];
  voices: string[];
  clones: string[];
  activeJob: string | null;
  onJobStarted: (id: string) => void;
  onJobReset: () => void;
  onVideoCreated: () => void;
  onOpenSettings?: () => void;
}

const DEFAULT_CLONE_FILE = 'triet_ly_dem_khuya.wav';
const DEFAULT_MUSIC_KEY = 'triet_ly_dem_khuya';

const QUICK_BASE_SCENES = [
  { id: 'hanh_lang_vo_tan', label: 'Hành lang vô tận' },
  { id: 'hai_dang_vach_da', label: 'Hải đăng vách đá' },
  { id: 'pho_den_long_hoi_an', label: 'Phố đèn lồng Hội An' },
  { id: 'con_hem_mua_dem', label: 'Hẻm nhỏ đêm mưa' },
  { id: 'deo_nui_sang_som', label: 'Đèo núi sương mờ' },
  { id: 'san_chua_tinh_tam', label: 'Sân chùa dưới trăng' },
  { id: 'dai_thien_van_dem', label: 'Đài thiên văn đêm' },
  { id: 'cau_go_ben_ho', label: 'Cầu gỗ mặt hồ' },
  { id: 'duong_mon_rung_thong', label: 'Rừng thông Đà Lạt' },
  { id: 'thap_dong_ho_co', label: 'Tháp đồng hồ cổ' },
  { id: 'vong_quay_dem_vang', label: 'Vòng quay đêm vắng' },
  { id: 'nha_kinh_uon_cay', label: 'Nhà kính đêm' },
];

const TEMPLATES = [
  {
    id: 'phong_trong',
    label: 'Đừng Giữ Cửa Cho Căn Phòng Trống',
    music: DEFAULT_MUSIC_KEY,
    theme: 'amber_cyan',
    host: 'nam_hoodie',
    accessory: 'khan_choang',
    script: `TIÊU ĐỀ: Đừng Giữ Cửa Cho Căn Phòng Trống
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nam_hoodie
PHỤ KIỆN: khan_choang
MÀU: amber_cyan

CẢNH: hanh_lang_vo_tan__mua_kinh__amber_cyan | con_lac | trái: giữ lại | phải: buông tay | nhãn: không có hồi kết | pose: dung | vị trí: trai
Thực ra đau hơn cả việc kết thúc là cứ dây dưa không có hồi kết.
Nói yêu thì không thấy hy vọng, nói buông thì lại nhớ đến cồn cào.

CẢNH: can_phong_trong__suong_khuya__amber_cyan | dau_x | nhãn: câu trả lời đủ rõ để đi; lý do đủ đẹp để ở lại | pose: mo_cua | vị trí: phai
Cái bẫy lớn nhất không nằm ở người kia, mà ở chỗ bạn tự biến mình thành người giữ cửa cho một căn phòng đã trống rỗng.

CẢNH: thap_dong_ho_co__phan_chieu__amber_cyan | dong_ho_kim | nhãn: thời gian đang trôi | kiểu: vong_song | pose: suy_ngam | vị trí: goc_trai_sau
Mỗi ngày bạn chờ đợi, thời gian lẫn sự tỉnh táo của bạn cứ lặng lẽ rời đi từng nhịp một.

CẢNH: con_hem_mua_dem__mua_kinh__amber_cyan | chiec_o_mua | nhãn: phản xạ thói quen | phụ kiện: o_trong_suot | pose: buoc_di | vị trí: phai
Đừng nhầm lẫn giữa không đành lòng và xứng đáng. Đứng mãi dưới mái hiên cũ chỉ khiến lòng ướt thêm thôi.

CẢNH: cau_sat_qua_song__suong_khuya__amber_cyan | ban_co | nhãn: thu hồi bàn cờ | pose: hai_nguoi | vị trí: doi_dien
Rời khỏi một ván cờ bế tắc không phải là thua. Đó là giữ nguyên danh dự sống trước khi bị bào mòn đến cạn kiệt.

CẢNH: hai_dang_vach_da__bui_sao__amber_cyan | ngon_hai_dang | nhãn: hướng về phía trước | pose: quay_lung | vị trí: xa_trung_tam
Bạn không chậm trễ. Bạn không hỏng. Bạn vẫn đang trở thành phiên bản bình an hơn của chính mình.`,
  },
  {
    id: 'kiet_suc',
    label: 'Cố Gắng Quá Nhiều Mà Vẫn Kiệt Sức',
    music: DEFAULT_MUSIC_KEY,
    theme: 'violet_ice',
    host: 'nam_vest_dem',
    accessory: 'kinh_tron',
    script: `TIÊU ĐỀ: Cố Gắng Quá Nhiều Mà Vẫn Kiệt Sức
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nam_vest_dem
PHỤ KIỆN: kinh_tron
MÀU: violet_ice

CẢNH: thang_may_kinh_dem__nguoc_sang__violet_ice | vien_pin | nhãn: cạn dần | kiểu: hologram | pose: khoanh_tay | vị trí: trai
Có những ngày bạn bận từ sáng tới đêm, nhưng ngồi lại vẫn chẳng thấy mình tiến lên bao nhiêu.

CẢNH: cau_thang_xoan__goc_rong__violet_ice | banh_rang | nhãn: chạy chậm lại | kiểu: khung_kinh | pose: suy_ngam | vị trí: phai
Thứ bào mòn bạn nhanh nhất không phải là khối lượng việc, mà là phải gồng lên chứng minh mình ổn mỗi giờ.

CẢNH: cua_so_mua__mua_kinh__violet_ice | giot_nuoc_tran | nhãn: giới hạn bản thân | pose: cam_ly_ca_phe | vị trí: trai
Khi cái ly đã đầy quá mức, thêm một lời kỳ vọng nhỏ thôi cũng đủ làm bạn vỡ òa.

CẢNH: san_chua_tinh_tam__suong_khuya__violet_ice | chiec_neo | nhãn: giữ lửa bình tĩnh | nhân vật: nam_ao_dai | pose: om_nguc | vị trí: giua_duoi
Nghỉ một nhịp không làm bạn tụt lại. Nó chỉ giúp tâm trí kịp neo lại yên bình trước gió lớn.

CẢNH: deo_nui_sang_som__binh_minh__violet_ice | mat_troi_moc | nhãn: ngày mới dịu dàng | pose: gio_tay_don_gio | vị trí: xa_trung_tam
Đi chậm cũng được, miễn là bạn đang đi về phía khiến lòng mình còn muốn thức dậy mỗi sáng.`,
  },
  {
    id: 'nua_dem',
    label: 'Nửa Đêm 0:00 Và Những Câu Hỏi Cũ',
    music: DEFAULT_MUSIC_KEY,
    theme: 'cobalt_rose',
    host: 'nu_ao_dai_trang',
    accessory: 'den_long',
    script: `TIÊU ĐỀ: Nửa Đêm 0:00 Và Những Câu Hỏi Cũ
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nu_ao_dai_trang
PHỤ KIỆN: den_long
MÀU: cobalt_rose

CẢNH: pho_den_long_hoi_an__trang_xanh__cobalt_rose | dien_thoai_dem | giờ: 0:00 | nhãn: chưa ngủ | pose: cam_dien_thoai | vị trí: trai
Ban ngày ta đóng vai rất giỏi. Chỉ đến đúng nửa đêm, những điều tưởng đã quên mới khẽ gõ cửa trở lại.

CẢNH: cau_go_ben_ho__phan_chieu__cobalt_rose | chiec_thuyen | nhãn: buông nhẹ mặt nước | kiểu: vong_song | pose: ngoi_tram_tu | vị trí: phai
Tâm trí con người giống như mặt hồ sau mưa. Càng cố lấy tay đè phẳng, sóng lại càng xô mạnh hơn.

CẢNH: cua_khoi_hanh_san_bay__mua_kinh__cobalt_rose | canh_chim | nhãn: chuyến bay mới | kiểu: hat_sang | pose: nhin_len | vị trí: goc_trai_sau
Đau không phải vì chuyến tàu đã chạy, mà vì ta cứ đứng mãi ở sân ga nhìn theo bảng giờ cũ.

CẢNH: nha_kinh_uon_cay__bui_sao__cobalt_rose | ngoi_nha_noi_tam | nhãn: khoảng lặng bình yên | pose: om_nguc | vị trí: giua_duoi
Có những câu trả lời không cần tìm trong đêm. Cứ đặt điện thoại xuống, sáng mai mọi thứ sẽ nhẹ đi một nửa.

CẢNH: dai_thien_van_dem__tuyet_roi__cobalt_rose | ngoi_sao_bang | nhãn: bắt đầu lại | pose: quay_lung | vị trí: xa_trung_tam
Ngủ ngon nhé. Ngày mai vẫn còn rộng lắm để bạn bắt đầu lại.`,
  },
  {
    id: 'roi_van_co',
    label: 'Bản Lĩnh Khi Dám Rời Khỏi Ván Cờ',
    music: DEFAULT_MUSIC_KEY,
    theme: 'emerald_mint',
    host: 'nu_nghe_si',
    accessory: 'mu_noi',
    script: `TIÊU ĐỀ: Bản Lĩnh Khi Dám Rời Khỏi Ván Cờ
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nu_nghe_si
PHỤ KIỆN: mu_noi
MÀU: emerald_mint

CẢNH: quan_ca_phe_khuya__bong_dai__emerald_mint | mat_na | nhãn: buông lớp gồng | pose: hai_nguoi | vị trí: doi_dien
Người trưởng thành không phải người cố thắng mọi ván cờ, mà là người biết ván nào không đáng để tiếp tục.

CẢNH: duong_mon_rung_thong__gio_cuon__emerald_mint | chiec_la_roi | nhãn: rời khỏi điều cũ | kiểu: toi_gian | pose: buoc_di | vị trí: trai
Thứ giữ chân ta lâu nhất chưa bao giờ là tình cảm sâu đậm, mà là nỗi tiếc những tháng ngày đã dở dang.

CẢNH: vom_nha_tho_co__ho_phach__emerald_mint | chiec_chia_khoa | nhãn: mở khóa tự do | kiểu: hat_sang | pose: chi_tay | vị trí: phai
Đối diện với sự thật không dễ, nhưng chỉ khi thôi tự lừa dối mình, bạn mới tìm lại chiếc chìa khóa bình an.

CẢNH: doi_cat_dem_sao__hoang_hon_tim__emerald_mint | vong_tron_an_toan | trái: vùng quen | phải: bước ra | pose: gio_tay_don_gio | vị trí: goc_phai_sau
Bước ra khỏi nơi không thuộc về mình ban đầu hơi lạnh, nhưng gió thật bao giờ cũng giúp ta tỉnh táo hơn.

CẢNH: dinh_doi_ngam_sao__den_don_doc__emerald_mint | cua_anh_sang | pose: quay_lung | vị trí: giua_duoi
Chọn dừng đúng lúc cũng là một dạng dũng cảm rất đẹp.`,
  },
];

function parseScriptSummary(script: string) {
  const lines = script.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  let title = 'Góc Suy Ngẫm Đêm Khuya';
  let sceneCount = 0;

  for (const l of lines) {
    const mt = l.match(/^(?:TIÊU\s*ĐỀ|TÊN)\s*:\s*(.+)$/i);
    if (mt) {
      title = mt[1].trim();
      continue;
    }
    if (/^CẢNH\s*:\s*(.+)$/i.test(l)) {
      sceneCount += 1;
    }
  }
  const words = lines
    .filter((l) => !/^(TIÊU ĐỀ|TÊN|NHẠC|NHÂN VẬT|PHỤ KIỆN|MÀU|CẢNH)\s*:/i.test(l))
    .join(' ')
    .replace(/\[[^\]\n]{1,48}\]/g, '')
    .split(/\s+/)
    .filter(Boolean).length;
  const estSec = Math.max(10, Math.round(words / 3.8 + sceneCount * 0.8));
  return { title, sceneCount, words, estSec };
}

function normSearch(s: string) {
  return s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .toLowerCase();
}

export const NeonPhilosophyStudio: React.FC<Props> = ({
  me,
  musicList,
  voices,
  clones,
  activeJob,
  onJobStarted,
  onJobReset,
  onVideoCreated,
  onOpenSettings,
}) => {
  const voiceDefaults = getVoiceSettings();
  const [watermark, setWatermark] = useState<WatermarkSelection>(() => getWatermarkPrefs());
  const handleWatermarkChange = (next: WatermarkSelection) => {
    setWatermark(next);
    saveWatermarkPrefs(next);
  };
  const [script, setScript] = useState(TEMPLATES[0].script);
  const [aspect, setAspect] = useState<'ngang' | 'doc'>('ngang');
  const [accentTheme, setAccentTheme] = useState(TEMPLATES[0].theme);
  const [hostStyle, setHostStyle] = useState(TEMPLATES[0].host);
  const [hostAccessory, setHostAccessory] = useState(TEMPLATES[0].accessory);
  const [music, setMusic] = useState(DEFAULT_MUSIC_KEY);
  const [musicVol, setMusicVol] = useState(28);
  const [voice, setVoice] = useState(`vina:clone:${DEFAULT_CLONE_FILE}`);
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>('midnight_essay');
  const [speed, setSpeed] = useState(1.08);
  const [strictVoiceLock, setStrictVoiceLock] = useState(true);
  const [showBrand, setShowBrand] = useState(true);
  const [brandText, setBrandText] = useState('GÓC SUY NGẪM');
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [aiModal, setAiModal] = useState(false);
  const [promptModal, setPromptModal] = useState(false);

  // Drawer Kho 14.400+ Bối cảnh, 48 Ẩn dụ × 6 kiểu, 24 Nhân vật × 12 Phụ kiện, 16 Tư thế × 12 Vị trí
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [drawerTab, setDrawerTab] = useState<'scenes' | 'metaphors' | 'characters' | 'staging'>('scenes');
  const [qScene, setQScene] = useState('');
  const [filterDomain, setFilterDomain] = useState<string>('all');
  const [filterVariant, setFilterVariant] = useState<string>('all');
  const [filterAccent, setFilterAccent] = useState<string>('all');
  const [qMetaphor, setQMetaphor] = useState('');
  const [selectedMetStyle, setSelectedMetStyle] = useState<string>('co_dien');
  const [selectedAccForInsert, setSelectedAccForInsert] = useState<string>('khong');
  const [page, setPage] = useState(1);
  const PAGE_SIZE = 24;

  const taRef = useRef<any>(null);

  const parsed = useMemo(() => parseScriptSummary(script), [script]);

  const allExpandedScenes = useMemo(() => expandPhilosophyScenes(), []);

  const filteredScenes = useMemo(() => {
    const q = normSearch(qScene.trim());
    return allExpandedScenes.filter((s) => {
      if (filterDomain !== 'all' && s.domain !== filterDomain) return false;
      if (filterVariant !== 'all' && s.variantId !== filterVariant) return false;
      if (filterAccent !== 'all' && s.accentId !== filterAccent) return false;
      if (!q) return true;
      return normSearch(`${s.id} ${s.label} ${s.variantLabel} ${s.accentName}`).includes(q);
    });
  }, [allExpandedScenes, qScene, filterDomain, filterVariant, filterAccent]);

  const pagedScenes = useMemo(() => {
    const start = (page - 1) * PAGE_SIZE;
    return filteredScenes.slice(start, start + PAGE_SIZE);
  }, [filteredScenes, page]);

  const filteredMetaphors = useMemo(() => {
    const q = normSearch(qMetaphor.trim());
    if (!q) return PHILOSOPHY_METAPHORS;
    return PHILOSOPHY_METAPHORS.filter((m) => normSearch(`${m.id} ${m.label} ${m.group}`).includes(q));
  }, [qMetaphor]);

  const domainLabelMap = useMemo(() => {
    const m: Record<string, string> = {};
    for (const d of PHILOSOPHY_DOMAINS) m[d.id] = d.label;
    return m;
  }, []);

  const outfitSelectOptions = useMemo(() => {
    const groups = new Map<string, { label: string; value: string }[]>();
    for (const o of PHILOSOPHY_OUTFITS) {
      if (!groups.has(o.group)) groups.set(o.group, []);
      groups.get(o.group)!.push({ value: o.id, label: o.label });
    }
    return Array.from(groups.entries()).map(([label, options]) => ({ label, options }));
  }, []);

  const mergedClones = useMemo(() => {
    const set = new Set(clones || []);
    set.add(DEFAULT_CLONE_FILE);
    return Array.from(set);
  }, [clones]);

  const musicOptions = useMemo(() => {
    const base = musicList.length ? [...musicList] : [...MUSIC_OPTIONS_FALLBACK];
    if (!base.some((m) => m.key === DEFAULT_MUSIC_KEY)) {
      base.unshift({
        key: DEFAULT_MUSIC_KEY,
        ten: 'Triết Lý Đêm Khuya (Nhạc nền gốc)',
        mo_ta: 'Nhạc nền điện ảnh sâu lắng chuẩn phong cách Triết Lý Đêm Khuya',
      });
    }
    return base.map((m) => ({ value: m.key, label: m.ten }));
  }, [musicList]);

  const voiceOptions = useMemo(
    () =>
      buildVoiceSelectOptions(voices, mergedClones, {
        multiRole: false,
        vieneuPrefix: 'vieneu:',
        customElevenLabsId: voiceDefaults.elevenlabsVoiceId,
        philosophyMode: true,
      }),
    [voices, mergedClones, voiceDefaults.elevenlabsVoiceId]
  );

  const handleInsert = (snippet: string) => {
    const el: HTMLTextAreaElement | undefined = taRef.current?.resizableTextArea?.textArea;
    if (!el) {
      setScript((prev) => `${prev.trimEnd()}\n${snippet}`);
      return;
    }
    const start = el.selectionStart ?? script.length;
    const end = el.selectionEnd ?? script.length;
    const next = `${script.slice(0, start)}${snippet}${script.slice(end)}`;
    setScript(next);
    requestAnimationFrame(() => {
      el.focus();
      const pos = start + snippet.length;
      el.setSelectionRange(pos, pos);
    });
  };

  const handleRender = async () => {
    if (parsed.sceneCount === 0) {
      message.warning('Kịch bản cần ít nhất 1 dòng CẢNH: để dựng video.');
      return;
    }
    setSubmitting(true);
    setSubmitErr(null);
    try {
      const res = await apiFetch<{ id: string }>('/api/tl/tao', {
        method: 'POST',
        body: JSON.stringify({
          script,
          khung: aspect,
          nhac: music,
          nhac_vol: musicVol,
          voice,
          voice_style: voiceStyle,
          elevenlabs_voice_id: getVoiceSettings().elevenlabsVoiceId || undefined,
          toc_do: speed,
          strict_voice_lock: strictVoiceLock,
          accent_theme: accentTheme,
          host_style: hostStyle,
          host_accessory: hostAccessory,
          show_brand: showBrand,
          brand: showBrand ? brandText : '',
          watermark: watermark.enabled ? watermark : { enabled: false },
        }),
      });
      onJobStarted(res.id);
      message.success(`Đã gửi lệnh dựng Video Triết Lý #${res.id}`);
    } catch (e: any) {
      setSubmitErr(e.message);
      message.error('Không gửi được lệnh dựng — xem lỗi bên trên.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Row gutter={[16, 16]}>
      <Col xs={24} lg={15} xl={16}>
        <Space direction="vertical" size={16} style={{ width: '100%' }}>
          {activeJob && (
            <JobProgressCard
              engine="triet_ly"
              jobId={activeJob}
              onReset={onJobReset}
              onDone={() => onVideoCreated()}
            />
          )}
          {submitErr && <Alert type="error" showIcon closable message={submitErr} onClose={() => setSubmitErr(null)} />}

          <Card
            title={
              <Space size={8}>
                <BulbOutlined style={{ color: '#eab308' }} />
                <span>Biên kịch Triết Lý</span>
              </Space>
            }
            extra={
              <Space size={6}>
                <Tag color="geekblue" style={{ margin: 0 }}>{parsed.sceneCount} cảnh</Tag>
                <Tag style={{ margin: 0 }}>~{parsed.estSec}s</Tag>
              </Space>
            }
          >
            <div className="studio-toolbar">
              <Select
                placeholder={`Chọn 1 trong ${TEMPLATES.length} kịch bản mẫu`}
                style={{ minWidth: 180, maxWidth: '100%', flex: '1 1 220px' }}
                onChange={(id) => {
                  const tpl = TEMPLATES.find((x) => x.id === id);
                  if (!tpl) return;
                  setScript(tpl.script);
                  setMusic(tpl.music);
                  setAccentTheme(tpl.theme);
                  setHostStyle(tpl.host);
                  setHostAccessory(tpl.accessory);
                  message.success(`Đã nạp mẫu: ${tpl.label}`);
                }}
                options={TEMPLATES.map((tpl) => ({ value: tpl.id, label: tpl.label }))}
              />
              <div className="studio-toolbar-actions">
                <Button type="primary" icon={<CopyOutlined />} onClick={() => setPromptModal(true)}>
                  Chép Prompt AI ngoài
                </Button>
                <Dropdown
                  trigger={['click']}
                  placement="bottomRight"
                  menu={{
                    items: [
                      {
                        key: 'ai_director',
                        icon: <ThunderboltOutlined />,
                        label: 'Đạo diễn AI',
                        onClick: () => setAiModal(true),
                      },
                      { type: 'divider' },
                      {
                        key: 'tab_scenes',
                        icon: <PictureOutlined />,
                        label: `Kho ${PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')} Bối cảnh`,
                        onClick: () => { setDrawerTab('scenes'); setDrawerOpen(true); },
                      },
                      {
                        key: 'tab_metaphors',
                        icon: <BulbOutlined />,
                        label: `Kho ${PHILOSOPHY_METAPHOR_COUNT} Ẩn dụ × ${PHILOSOPHY_METAPHOR_STYLE_COUNT} kiểu`,
                        onClick: () => { setDrawerTab('metaphors'); setDrawerOpen(true); },
                      },
                      {
                        key: 'tab_characters',
                        icon: <TeamOutlined />,
                        label: `Kho ${PHILOSOPHY_OUTFIT_COUNT} Nhân vật × ${PHILOSOPHY_ACCESSORY_COUNT} phụ kiện`,
                        onClick: () => { setDrawerTab('characters'); setDrawerOpen(true); },
                      },
                      {
                        key: 'tab_staging',
                        icon: <ControlOutlined />,
                        label: `Kho ${PHILOSOPHY_POSE_COUNT} Tư thế × ${PHILOSOPHY_POSITION_COUNT} vị trí`,
                        onClick: () => { setDrawerTab('staging'); setDrawerOpen(true); },
                      },
                    ],
                  }}
                >
                  <Button icon={<MoreOutlined />} aria-label="Thêm công cụ" />
                </Dropdown>
              </div>
            </div>

            <VoiceTagToolbar onInsert={(tk) => handleInsert(`${tk} `)} />

            <Input.TextArea
              ref={taRef}
              spellCheck={false}
              className="script-editor"
              value={script}
              onChange={(e) => setScript(e.target.value)}
              rows={15}
              style={{ marginTop: 8 }}
            />

            <div className="editor-metrics-bar">
              <span><strong>{parsed.sceneCount}</strong> cảnh</span>
              <span><strong>{parsed.words}</strong> từ</span>
              <span>Ước lượng <strong>~{parsed.estSec}s</strong></span>
            </div>

            <Collapse
              ghost
              size="small"
              style={{ marginTop: 8 }}
              items={[
                {
                  key: 'quick_insert',
                  label: <Typography.Text type="secondary" style={{ fontSize: 12 }}>Chèn nhanh cảnh &amp; ẩn dụ (tùy chọn)</Typography.Text>,
                  children: (
                    <Space direction="vertical" size={8} style={{ width: '100%' }}>
                      <Space wrap size={[4, 4]}>
                        <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Chèn nhanh cảnh:</Typography.Text>
                        {QUICK_BASE_SCENES.map((s) => (
                          <Tag
                            key={s.id}
                            style={{ cursor: 'pointer', margin: 0, fontSize: 11 }}
                            onClick={() => handleInsert(`\n\nCẢNH: ${s.id} | con_lac | trái: giữ lại | phải: buông tay | pose: dung | vị trí: tu_dong\n`)}
                          >
                            {s.label}
                          </Tag>
                        ))}
                        <Tag
                          color="geekblue"
                          style={{ cursor: 'pointer', margin: 0, fontSize: 11 }}
                          onClick={() => {
                            setDrawerTab('scenes');
                            setDrawerOpen(true);
                          }}
                        >
                          + Xem đủ {PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')} cảnh...
                        </Tag>
                      </Space>
                      <Space wrap size={[4, 4]}>
                        <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Ẩn dụ nổi bật ({PHILOSOPHY_METAPHOR_COUNT}):</Typography.Text>
                        {PHILOSOPHY_METAPHORS.slice(0, 14).map((m) => (
                          <Tag
                            key={m.id}
                            color="cyan"
                            style={{ cursor: 'pointer', margin: 0, fontSize: 11 }}
                            onClick={() => handleInsert(` | ${m.id} `)}
                          >
                            {m.label}
                          </Tag>
                        ))}
                        <Tag
                          color="purple"
                          style={{ cursor: 'pointer', margin: 0, fontSize: 11 }}
                          onClick={() => {
                            setDrawerTab('metaphors');
                            setDrawerOpen(true);
                          }}
                        >
                          + Xem đủ {PHILOSOPHY_METAPHOR_COUNT} ẩn dụ &amp; {PHILOSOPHY_METAPHOR_STYLE_COUNT} kiểu...
                        </Tag>
                      </Space>
                    </Space>
                  ),
                },
              ]}
            />
          </Card>
        </Space>
      </Col>

      <Col xs={24} lg={9} xl={8}>
        <Card title="Thiết lập video" className="studio-settings-card studio-settings-sticky">
          {parsed.sceneCount === 0 ? (
            <Alert
              type="warning"
              showIcon
              style={{ marginBottom: 12 }}
              message={<span style={{ fontSize: 12.5 }}>Chưa có cảnh nào (thêm ít nhất 1 dòng CẢNH: ...)</span>}
            />
          ) : (
            <div style={{ marginBottom: 10 }}>
              <Tag icon={<CheckCircleOutlined />} color="success" style={{ margin: 0 }}>
                {parsed.sceneCount} cảnh · ~{parsed.estSec}s
              </Tag>
            </div>
          )}
          <Button
            type="primary"
            size="large"
            block
            className="render-cta-btn"
            icon={<RocketOutlined />}
            loading={submitting}
            onClick={handleRender}
            style={{ marginBottom: 14 }}
          >
            Tạo video
          </Button>
          <Form layout="vertical">
            <Row gutter={12}>
              <Col xs={24} sm={12}>
                <Form.Item label="Khung hình">
                  <Select
                    style={{ width: '100%' }}
                    value={aspect}
                    onChange={setAspect}
                    popupMatchSelectWidth={false}
                    options={[
                      { value: 'ngang', label: 'Ngang 16:9' },
                      { value: 'doc', label: 'Dọc 9:16' },
                    ]}
                  />
                </Form.Item>
              </Col>
              <Col xs={24} sm={12}>
                <Form.Item label="Bảng màu">
                  <Select
                    style={{ width: '100%' }}
                    value={accentTheme}
                    onChange={setAccentTheme}
                    options={PHILOSOPHY_ACCENTS.map((t) => ({
                      value: t.id,
                      label: (
                        <Space size={8}>
                          <span style={{ width: 11, height: 11, borderRadius: '50%', background: t.primary, display: 'inline-block' }} />
                          <span>{t.name}</span>
                        </Space>
                      ),
                    }))}
                    popupMatchSelectWidth={false}
                  />
                </Form.Item>
              </Col>
            </Row>

            <Row gutter={12}>
              <Col xs={24} sm={12}>
                <Form.Item label="Nhân vật">
                  <Select
                    style={{ width: '100%' }}
                    value={hostStyle}
                    onChange={setHostStyle}
                    options={outfitSelectOptions}
                    showSearch
                    optionFilterProp="label"
                    popupMatchSelectWidth={false}
                  />
                </Form.Item>
              </Col>
              <Col xs={24} sm={12}>
                <Form.Item label="Phụ kiện">
                  <Select
                    style={{ width: '100%' }}
                    value={hostAccessory}
                    onChange={setHostAccessory}
                    options={PHILOSOPHY_ACCESSORIES.map((a) => ({ value: a.id, label: a.label }))}
                    showSearch
                    optionFilterProp="label"
                    popupMatchSelectWidth={false}
                  />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item label="Giọng đọc">
              <Select
                value={voice}
                onChange={setVoice}
                options={voiceOptions}
                showSearch
                optionFilterProp="label"
                popupMatchSelectWidth={false}
              />
            </Form.Item>

            <Row gutter={12}>
              <Col span={12}>
                <Form.Item label="Phong cách đọc">
                  <Select value={voiceStyle} onChange={setVoiceStyle} options={VOICE_STYLE_OPTIONS} popupMatchSelectWidth={false} />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item label="Tốc độ đọc">
                  <Select
                    value={VOICE_SPEED_OPTIONS.some((o) => Math.abs(o.value - speed) < 0.005) ? speed : 1.0}
                    onChange={(v) => setSpeed(Number(v))}
                    options={VOICE_SPEED_OPTIONS}
                    popupMatchSelectWidth={false}
                  />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item label="Nhạc nền">
              <Select value={music} onChange={setMusic} options={musicOptions} showSearch optionFilterProp="label" popupMatchSelectWidth={false} />
            </Form.Item>

            <Form.Item label={`Âm lượng nhạc: ${musicVol}%`}>
              <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
            </Form.Item>

            <Form.Item style={{ marginBottom: 10 }}>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <Typography.Text strong>Khóa đồng nhất giọng tuyệt đối</Typography.Text>
                <Switch checked={strictVoiceLock} onChange={setStrictVoiceLock} checkedChildren="Bật" unCheckedChildren="Tắt" />
              </Space>
            </Form.Item>

            <Form.Item style={{ marginBottom: showBrand ? 10 : 14 }}>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <Typography.Text strong>Hiện chữ đầu video</Typography.Text>
                <Switch checked={showBrand} onChange={setShowBrand} checkedChildren="Hiện" unCheckedChildren="Ẩn" />
              </Space>
            </Form.Item>
            {showBrand && (
              <Form.Item label="Chữ đầu video">
                <Input value={brandText} onChange={(e) => setBrandText(e.target.value)} maxLength={42} placeholder="GÓC SUY NGẪM" />
              </Form.Item>
            )}

            <WatermarkSelector value={watermark} onChange={handleWatermarkChange} onOpenSettings={onOpenSettings} />
          </Form>
        </Card>
      </Col>

      <Drawer
        title={
          <Space>
            <AppstoreOutlined />
            <span>Kho {PHILOSOPHY_TOTAL_ELEMENTS.toLocaleString('vi-VN')}+ Thành phần Triết Lý Studio</span>
          </Space>
        }
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        width={760}
      >
        <Tabs
          activeKey={drawerTab}
          onChange={(k) => setDrawerTab(k as 'scenes' | 'metaphors' | 'characters' | 'staging')}
          items={[
            {
              key: 'scenes',
              label: `Bối cảnh (${filteredScenes.length.toLocaleString('vi-VN')})`,
              children: (
                <Space direction="vertical" size={12} style={{ width: '100%' }}>
                  <Input
                    allowClear
                    prefix={<SearchOutlined />}
                    placeholder="Tìm theo tên cảnh, biến thể khí quyển hoặc mã ID..."
                    value={qScene}
                    onChange={(e) => {
                      setQScene(e.target.value);
                      setPage(1);
                    }}
                  />
                  <Row gutter={[8, 8]}>
                    <Col xs={24} sm={8}>
                      <Select
                        style={{ width: '100%' }}
                        value={filterDomain}
                        onChange={(v) => {
                          setFilterDomain(v);
                          setPage(1);
                        }}
                        options={[
                          { value: 'all', label: `Tất cả lĩnh vực (${PHILOSOPHY_DOMAINS.length})` },
                          ...PHILOSOPHY_DOMAINS.map((d) => ({ value: d.id, label: d.label })),
                        ]}
                      />
                    </Col>
                    <Col xs={24} sm={8}>
                      <Select
                        style={{ width: '100%' }}
                        value={filterVariant}
                        onChange={(v) => {
                          setFilterVariant(v);
                          setPage(1);
                        }}
                        options={[
                          { value: 'all', label: `Tất cả khí quyển (${PHILOSOPHY_VARIANT_COUNT})` },
                          ...PHILOSOPHY_VARIANTS.map((v) => ({ value: v.id, label: v.label })),
                        ]}
                      />
                    </Col>
                    <Col xs={24} sm={8}>
                      <Select
                        style={{ width: '100%' }}
                        value={filterAccent}
                        onChange={(v) => {
                          setFilterAccent(v);
                          setPage(1);
                        }}
                        options={[
                          { value: 'all', label: `Tất cả bảng màu (${PHILOSOPHY_ACCENTS.length})` },
                          ...PHILOSOPHY_ACCENTS.map((a) => ({ value: a.id, label: a.name })),
                        ]}
                      />
                    </Col>
                  </Row>

                  {pagedScenes.length === 0 ? (
                    <Empty description="Không tìm thấy bối cảnh phù hợp." />
                  ) : (
                    <List
                      size="small"
                      dataSource={pagedScenes}
                      renderItem={(item) => (
                        <List.Item
                          actions={[
                            <Button
                              key="add"
                              size="small"
                              type="primary"
                              ghost
                              icon={<PlusOutlined />}
                              onClick={() => {
                                handleInsert(`\n\nCẢNH: ${item.id} | con_lac | trái: giữ lại | phải: buông tay | pose: dung | vị trí: tu_dong\n`);
                                message.success(`Đã chèn bối cảnh: ${item.label}`);
                              }}
                            >
                              Chèn
                            </Button>,
                          ]}
                        >
                          <List.Item.Meta
                            title={
                              <Space wrap size={6}>
                                <span
                                  style={{
                                    width: 10,
                                    height: 10,
                                    borderRadius: '50%',
                                    background: item.accentPrimary,
                                    display: 'inline-block',
                                  }}
                                />
                                <Typography.Text strong style={{ fontSize: 13 }}>{item.label}</Typography.Text>
                              </Space>
                            }
                            description={
                              <Space wrap size={[4, 4]}>
                                <Tag style={{ margin: 0, fontSize: 11 }}>{domainLabelMap[item.domain] || item.domain}</Tag>
                                <Tag color="blue" style={{ margin: 0, fontSize: 11 }}>{item.accentName}</Tag>
                                <Typography.Text code style={{ fontSize: 11 }}>{item.id}</Typography.Text>
                              </Space>
                            }
                          />
                        </List.Item>
                      )}
                    />
                  )}

                  <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                    <Pagination
                      size="small"
                      current={page}
                      pageSize={PAGE_SIZE}
                      total={filteredScenes.length}
                      showSizeChanger={false}
                      onChange={setPage}
                    />
                  </div>
                </Space>
              ),
            },
            {
              key: 'metaphors',
              label: `Ẩn dụ (${PHILOSOPHY_METAPHOR_COUNT} × ${PHILOSOPHY_METAPHOR_STYLE_COUNT})`,
              children: (
                <Space direction="vertical" size={12} style={{ width: '100%' }}>
                  <Row gutter={[8, 8]}>
                    <Col xs={24} sm={14}>
                      <Input
                        allowClear
                        prefix={<SearchOutlined />}
                        placeholder="Tìm hình ảnh ẩn dụ hoặc nhóm..."
                        value={qMetaphor}
                        onChange={(e) => setQMetaphor(e.target.value)}
                      />
                    </Col>
                    <Col xs={24} sm={10}>
                      <Select
                        style={{ width: '100%' }}
                        value={selectedMetStyle}
                        onChange={setSelectedMetStyle}
                        options={PHILOSOPHY_METAPHOR_STYLES.map((st) => ({ value: st.id, label: `Kiểu: ${st.label}` }))}
                      />
                    </Col>
                  </Row>
                  <List
                    size="small"
                    dataSource={filteredMetaphors}
                    renderItem={(m) => (
                      <List.Item
                        actions={[
                          <Button
                            key="add"
                            size="small"
                            type="primary"
                            ghost
                            icon={<PlusOutlined />}
                            onClick={() => {
                              const stPart = selectedMetStyle === 'co_dien' ? '' : ` | kiểu: ${selectedMetStyle}`;
                              handleInsert(` | ${m.id}${stPart} `);
                              message.success(`Đã chèn ẩn dụ: ${m.label}`);
                            }}
                          >
                            Chèn
                          </Button>,
                        ]}
                      >
                        <List.Item.Meta
                          title={
                            <Space size={6}>
                              <Typography.Text strong>{m.label}</Typography.Text>
                              <Tag style={{ margin: 0, fontSize: 11 }}>{m.group}</Tag>
                            </Space>
                          }
                          description={<Typography.Text code style={{ fontSize: 11 }}>{m.id}</Typography.Text>}
                        />
                      </List.Item>
                    )}
                  />
                </Space>
              ),
            },
            {
              key: 'characters',
              label: `Nhân vật (${PHILOSOPHY_OUTFIT_COUNT} × ${PHILOSOPHY_ACCESSORY_COUNT})`,
              children: (
                <Space direction="vertical" size={12} style={{ width: '100%' }}>
                  <Row gutter={[8, 8]} align="middle">
                    <Col xs={24} sm={12}>
                      <Typography.Text type="secondary" style={{ fontSize: 12 }}>Phụ kiện đi kèm khi chèn riêng cho từng cảnh:</Typography.Text>
                    </Col>
                    <Col xs={24} sm={12}>
                      <Select
                        style={{ width: '100%' }}
                        value={selectedAccForInsert}
                        onChange={setSelectedAccForInsert}
                        options={PHILOSOPHY_ACCESSORIES.map((a) => ({ value: a.id, label: a.label }))}
                      />
                    </Col>
                  </Row>
                  <List
                    size="small"
                    dataSource={PHILOSOPHY_OUTFITS}
                    renderItem={(o) => (
                      <List.Item
                        actions={[
                          <Button
                            key="default"
                            size="small"
                            onClick={() => {
                              setHostStyle(o.id);
                              if (selectedAccForInsert !== 'khong') setHostAccessory(selectedAccForInsert);
                              message.success(`Đã đặt nhân vật mặc định: ${o.label}`);
                            }}
                          >
                            Mặc định
                          </Button>,
                          <Button
                            key="insert"
                            size="small"
                            type="primary"
                            ghost
                            icon={<PlusOutlined />}
                            onClick={() => {
                              const accPart = selectedAccForInsert === 'khong' ? '' : ` | phụ kiện: ${selectedAccForInsert}`;
                              handleInsert(` | nhân vật: ${o.id}${accPart} `);
                              message.success(`Đã chèn nhân vật cho cảnh: ${o.label}`);
                            }}
                          >
                            Chèn cảnh
                          </Button>,
                        ]}
                      >
                        <List.Item.Meta
                          title={
                            <Space size={8}>
                              <span style={{ width: 12, height: 12, borderRadius: 3, background: o.coat, border: '1px solid rgba(255,255,255,0.28)', display: 'inline-block' }} />
                              <Typography.Text strong>{o.label}</Typography.Text>
                              <Tag color={o.group === 'Truyền thống' ? 'gold' : o.group === 'Nữ' ? 'magenta' : 'blue'} style={{ margin: 0, fontSize: 11 }}>{o.group}</Tag>
                            </Space>
                          }
                          description={<Typography.Text code style={{ fontSize: 11 }}>{o.id}</Typography.Text>}
                        />
                      </List.Item>
                    )}
                  />
                </Space>
              ),
            },
            {
              key: 'staging',
              label: `Tư thế & Vị trí (${PHILOSOPHY_POSE_COUNT} × ${PHILOSOPHY_POSITION_COUNT})`,
              children: (
                <Space direction="vertical" size={16} style={{ width: '100%' }}>
                  <div>
                    <Typography.Text strong style={{ display: 'block', marginBottom: 8 }}>
                      Tư thế nhân vật ({PHILOSOPHY_POSE_COUNT} động tác)
                    </Typography.Text>
                    <Space wrap size={[6, 6]}>
                      {PHILOSOPHY_POSES.map((po) => (
                        <Tag
                          key={po.id}
                          color="cyan"
                          style={{ cursor: 'pointer', margin: 0, padding: '4px 10px' }}
                          onClick={() => {
                            handleInsert(` | pose: ${po.id} `);
                            message.success(`Đã chèn tư thế: ${po.label}`);
                          }}
                        >
                          {po.label} ({po.id})
                        </Tag>
                      ))}
                    </Space>
                  </div>
                  <Divider style={{ margin: '4px 0' }} />
                  <div>
                    <Typography.Text strong style={{ display: 'block', marginBottom: 8 }}>
                      Vị trí dàn dựng &amp; góc máy ({PHILOSOPHY_POSITION_COUNT} bố cục chống đè)
                    </Typography.Text>
                    <List
                      size="small"
                      dataSource={PHILOSOPHY_POSITIONS}
                      renderItem={(pos) => (
                        <List.Item
                          actions={[
                            <Button
                              key="add"
                              size="small"
                              type="primary"
                              ghost
                              icon={<PlusOutlined />}
                              onClick={() => {
                                handleInsert(` | vị trí: ${pos.id} `);
                                message.success(`Đã chèn vị trí: ${pos.label}`);
                              }}
                            >
                              Chèn
                            </Button>,
                          ]}
                        >
                          <List.Item.Meta
                            title={<Typography.Text strong>{pos.label}</Typography.Text>}
                            description={
                              <Space size={6} wrap>
                                <Typography.Text type="secondary" style={{ fontSize: 12 }}>{pos.desc}</Typography.Text>
                                <Typography.Text code style={{ fontSize: 11 }}>{pos.id}</Typography.Text>
                              </Space>
                            }
                          />
                        </List.Item>
                      )}
                    />
                  </div>
                </Space>
              ),
            },
          ]}
        />
      </Drawer>

      <ExternalPromptModal
        open={promptModal}
        onClose={() => setPromptModal(false)}
        engine="triet_ly"
        musicList={musicList}
        onApplyScript={(s) => {
          setScript(s);
          message.success('Đã đưa kịch bản vào Triết Lý Studio!');
        }}
      />

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="triet_ly"
        me={me}
        musicList={musicList}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
          if (res.recommendedVoice && !voice) setVoice(res.recommendedVoice);
        }}
      />
    </Row>
  );
};
