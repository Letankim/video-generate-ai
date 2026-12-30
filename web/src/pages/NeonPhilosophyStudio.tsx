import React, { useMemo, useRef, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Divider,
  Drawer,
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
  CopyOutlined,
  PlusOutlined,
  RocketOutlined,
  SearchOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import { apiFetch, getVoiceSettings, MeResponse, MusicTrack } from '../lib/api';
import { MUSIC_OPTIONS_FALLBACK } from '../data/templates';
import {
  expandPhilosophyScenes,
  PHILOSOPHY_ACCENTS,
  PHILOSOPHY_BASE_COUNT,
  PHILOSOPHY_DOMAINS,
  PHILOSOPHY_METAPHOR_COUNT,
  PHILOSOPHY_METAPHORS,
  PHILOSOPHY_TOTAL_SCENES,
  PHILOSOPHY_VARIANT_COUNT,
  PHILOSOPHY_VARIANTS,
} from '../data/philosophyCatalog';
import { buildVoiceSelectOptions, VOICE_STYLE_OPTIONS, VoiceStyleId } from '../lib/voiceCatalog';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VoiceTagToolbar } from '../components/VoiceTagToolbar';

interface Props {
  me: MeResponse | null;
  musicList: MusicTrack[];
  voices: string[];
  clones: string[];
  activeJob: string | null;
  onJobStarted: (id: string) => void;
  onJobReset: () => void;
  onVideoCreated: () => void;
}

const DEFAULT_CLONE_FILE = 'triet_ly_dem_khuya.wav';
const DEFAULT_MUSIC_KEY = 'triet_ly_dem_khuya';

const HOST_STYLES = [
  { value: 'nam_hoodie', label: 'Nam áo khoác hoodie' },
  { value: 'nam_ao_choang', label: 'Nam áo choàng tối giản' },
  { value: 'nu_ao_choang', label: 'Nữ áo choàng thanh lịch' },
  { value: 'nu_len', label: 'Nữ áo len ấm áp' },
];

const QUICK_BASE_SCENES = [
  { id: 'hanh_lang_vo_tan', label: 'Hành lang vô tận' },
  { id: 'can_phong_trong', label: 'Căn phòng trống' },
  { id: 'hanh_lang_guong', label: 'Hành lang gương' },
  { id: 'vuon_tre_gio', label: 'Rừng trúc trong gió' },
  { id: 'bo_bien_dem', label: 'Bờ biển đêm' },
  { id: 'cua_so_mua', label: 'Cửa sổ mưa' },
  { id: 'tram_xe_dem', label: 'Trạm xe đêm' },
  { id: 'ga_tau_dem', label: 'Ga tàu đêm' },
  { id: 'san_thuong_dem', label: 'Sân thượng đêm' },
  { id: 'quan_ca_phe_khuya', label: 'Quán cà phê khuya' },
  { id: 'cau_sat_qua_song', label: 'Cầu sắt qua sông' },
  { id: 'con_duong_ngan_sao', label: 'Đường ngàn sao' },
];

const TEMPLATES = [
  {
    id: 'phong_trong',
    label: 'Đừng Giữ Cửa Cho Căn Phòng Trống',
    music: DEFAULT_MUSIC_KEY,
    theme: 'amber_cyan',
    host: 'nam_hoodie',
    script: `TIÊU ĐỀ: Đừng Giữ Cửa Cho Căn Phòng Trống
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nam_hoodie
MÀU: amber_cyan

CẢNH: hanh_lang_vo_tan__mua_kinh__amber_cyan | con_lac | trái: giữ lại | phải: buông tay | nhãn: không có hồi kết | pose: dung
[thở dài] Thực ra đau hơn cả việc kết thúc... là cứ dây dưa không có hồi kết.
Nói yêu thì không thấy hi vọng, nói buông thì lại nhớ đến cồn cào.

CẢNH: can_phong_trong__suong_khuya__amber_cyan | dau_x | nhãn: câu trả lời đủ rõ để đi; lý do đủ đẹp để ở lại | pose: mo_cua
[dịu dàng] Cái bẫy lớn nhất không nằm ở người kia, mà ở chỗ bạn tự biến mình thành người giữ cửa cho một căn phòng đã trống rỗng.

CẢNH: hanh_lang_guong__phan_chieu__amber_cyan | dong_ho_cat | nhãn: thời gian; sự tỉnh táo | pose: suy_ngam
Mỗi ngày bạn chờ đợi, chiếc đồng hồ cát bên trong lặng lẽ rút cạn cả thời gian lẫn sự tỉnh táo của bạn từng chút một.

CẢNH: phong_dem_suy_tu__den_don_doc__amber_cyan | tin_nhan_chua_gui | giờ: 0:00 | nhãn: phản xạ thói quen | pose: chi_tay
[thì thầm] Đừng nhầm lẫn giữa "không đành lòng" và "xứng đáng". Tin nhắn gõ rồi xóa lúc nửa đêm chỉ là thói quen chưa kịp nguội.

CẢNH: cau_sat_qua_song__suong_khuya__amber_cyan | ban_co | nhãn: thu hồi bàn cờ | pose: hai_nguoi
Rời khỏi một ván cờ bế tắc không phải là thua. Đó là giữ nguyên danh dự sống trước khi bị bào mòn đến cạn kiệt.

CẢNH: con_duong_ngan_sao__bui_sao__amber_cyan | cua_anh_sang | pose: quay_lung
[ấm áp] Bạn không chậm trễ. Bạn không hỏng. Bạn vẫn đang trở thành phiên bản bình an hơn của chính mình.`,
  },
  {
    id: 'kiet_suc',
    label: 'Cố Gắng Quá Nhiều Mà Vẫn Kiệt Sức',
    music: DEFAULT_MUSIC_KEY,
    theme: 'violet_ice',
    host: 'nam_ao_choang',
    script: `TIÊU ĐỀ: Cố Gắng Quá Nhiều Mà Vẫn Kiệt Sức
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nam_ao_choang
MÀU: violet_ice

CẢNH: ban_lam_viec_dem__nguoc_sang__violet_ice | vien_pin | nhãn: cạn dần | pose: suy_ngam
[thở dài] Có những ngày bạn bận từ sáng tới đêm... nhưng ngồi lại vẫn chẳng thấy mình tiến lên bao nhiêu.

CẢNH: cau_thang_xoan__goc_rong__violet_ice | chiec_long | nhãn: áp lực tự đặt | pose: dung
Thứ bào mòn bạn nhanh nhất không phải là khối lượng việc, mà là phải gồng lên chứng minh mình ổn mỗi giờ.

CẢNH: cua_so_mua__mua_kinh__violet_ice | can_bang | trái: kỳ vọng người khác | phải: giới hạn bản thân | pose: chi_tay
[dịu dàng] Khi cán cân luôn nghiêng về phía người khác, phần nhẹ bẫng bị bỏ quên lại chính là bạn.

CẢNH: vuon_tre_gio__suong_khuya__violet_ice | ngon_nen | nhãn: giữ lửa bình tĩnh | pose: dung
Nghỉ một nhịp không làm bạn tụt lại. Nó chỉ giúp ngọn nến nhỏ bên trong kịp đứng yên trước gió lớn.

CẢNH: san_khau_anh_sang__binh_minh__violet_ice | cua_anh_sang | pose: quay_lung
[ấm áp] Đi chậm cũng được, miễn là bạn đang đi về phía khiến lòng mình còn muốn thức dậy mỗi sáng.`,
  },
  {
    id: 'nua_dem',
    label: 'Nửa Đêm 0:00 Và Những Câu Hỏi Cũ',
    music: DEFAULT_MUSIC_KEY,
    theme: 'cobalt_rose',
    host: 'nu_ao_choang',
    script: `TIÊU ĐỀ: Nửa Đêm 0:00 Và Những Câu Hỏi Cũ
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nu_ao_choang
MÀU: cobalt_rose

CẢNH: phong_dem_suy_tu__trang_xanh__cobalt_rose | dien_thoai_dem | giờ: 0:00 | nhãn: chưa ngủ | pose: dung
[thì thầm] Ban ngày ta đóng vai rất giỏi. Chỉ đến đúng 0:00, những điều tưởng đã quên mới khẽ gõ cửa trở lại.

CẢNH: bo_bien_dem__phan_chieu__cobalt_rose | do_thi_song | nhãn: biên độ cảm xúc | pose: suy_ngam
Tâm trí con người giống như mặt nước sau mưa. Càng cố lấy tay đè phẳng, sóng lại càng xô mạnh hơn.

CẢNH: ga_tau_dem__mua_kinh__cobalt_rose | con_duong_re_nhanh | trái: hối tiếc cũ | phải: cơ hội mới | pose: chi_tay
Đau không phải vì chuyến tàu đã chạy, mà vì ta cứ đứng mãi ở sân ga nhìn theo bảng giờ cũ.

CẢNH: ban_cong_thanh_pho__bui_sao__cobalt_rose | ngoi_nha_noi_tam | nhãn: khoảng lặng bình yên | pose: dung
[dịu dàng] Có những câu trả lời không cần tìm trong đêm. Cứ đặt điện thoại xuống, sáng mai mọi thứ sẽ nhẹ đi một nửa.

CẢNH: con_duong_ngan_sao__binh_minh__cobalt_rose | cua_anh_sang | pose: quay_lung
[cười nhẹ] Ngủ ngon nhé. Ngày mai vẫn còn rộng lắm để bạn bắt đầu lại.`,
  },
  {
    id: 'roi_van_co',
    label: 'Bản Lĩnh Khi Dám Rời Khỏi Ván Cờ',
    music: DEFAULT_MUSIC_KEY,
    theme: 'emerald_mint',
    host: 'nu_len',
    script: `TIÊU ĐỀ: Bản Lĩnh Khi Dám Rời Khỏi Ván Cờ
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nu_len
MÀU: emerald_mint

CẢNH: quan_ca_phe_khuya__bong_dai__emerald_mint | mat_na | nhãn: buông lớp gồng | pose: hai_nguoi
[nghiêm] Người trưởng thành không phải người cố thắng mọi ván cờ, mà là người biết ván nào không đáng để tiếp tục.

CẢNH: hanh_lang_chung_cu__suong_khuya__emerald_mint | cuon_so_thoi_gian | nhãn: tiếc công sức cũ | pose: dung
Thứ giữ chân ta lâu nhất chưa bao giờ là tình cảm sâu đậm... mà là nỗi tiếc những trang sổ đã viết dở.

CẢNH: thu_vien_co__ho_phach__emerald_mint | tam_guong | nhãn: đối thoại thật | pose: chi_tay
[dịu dàng] Đối diện với tấm gương không dễ, nhưng chỉ khi thôi tự lừa dối mình, bạn mới thôi đánh mất chính mình.

CẢNH: dinh_doi_ngam_sao__chan_troi__emerald_mint | la_ban | nhãn: chọn lại hướng đi | pose: dung
Bước ra khỏi nơi không thuộc về mình, ban đầu hơi lạnh, nhưng gió thật bao giờ cũng giúp ta tỉnh táo hơn.

CẢNH: san_khau_trong__den_don_doc__emerald_mint | cua_anh_sang | pose: quay_lung
[ấm áp] Chọn dừng đúng lúc cũng là một dạng dũng cảm rất đẹp.`,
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
    .filter((l) => !/^(TIÊU ĐỀ|TÊN|NHẠC|NHÂN VẬT|MÀU|CẢNH)\s*:/i.test(l))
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
}) => {
  const voiceDefaults = getVoiceSettings();
  const [script, setScript] = useState(TEMPLATES[0].script);
  const [aspect, setAspect] = useState<'ngang' | 'doc'>('ngang');
  const [accentTheme, setAccentTheme] = useState(TEMPLATES[0].theme);
  const [hostStyle, setHostStyle] = useState(TEMPLATES[0].host);
  const [music, setMusic] = useState(DEFAULT_MUSIC_KEY);
  const [musicVol, setMusicVol] = useState(42);
  const [voice, setVoice] = useState(`vina:clone:${DEFAULT_CLONE_FILE}`);
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>('midnight_essay');
  const [speed, setSpeed] = useState(0.97);
  const [showBrand, setShowBrand] = useState(true);
  const [brandText, setBrandText] = useState('GÓC SUY NGẪM');
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [aiModal, setAiModal] = useState(false);

  // Drawer Kho 3.600+ Bối cảnh & 24 Ẩn dụ Neon
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [drawerTab, setDrawerTab] = useState<'scenes' | 'metaphors'>('scenes');
  const [qScene, setQScene] = useState('');
  const [filterDomain, setFilterDomain] = useState<string>('all');
  const [filterVariant, setFilterVariant] = useState<string>('all');
  const [filterAccent, setFilterAccent] = useState<string>('all');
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

  const domainLabelMap = useMemo(() => {
    const m: Record<string, string> = {};
    for (const d of PHILOSOPHY_DOMAINS) m[d.id] = d.label;
    return m;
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
          accent_theme: accentTheme,
          host_style: hostStyle,
          show_brand: showBrand,
          brand: showBrand ? brandText : '',
        }),
      });
      onJobStarted(res.id);
      message.success(`Đã gửi lệnh dựng Triết Lý Neon #${res.id}`);
    } catch (e: any) {
      setSubmitErr(e.message);
      message.error('Không gửi được lệnh dựng — xem lỗi bên trên.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Row gutter={[16, 16]}>
      <Col xs={24} xl={15}>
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
              <Space wrap>
                <BulbOutlined style={{ color: '#eab308' }} />
                <span>Biên kịch Triết Lý Neon</span>
                <Tag color="cyan" style={{ margin: 0 }}>{PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')}+ bối cảnh</Tag>
                <Tag color="purple" style={{ margin: 0 }}>{PHILOSOPHY_METAPHOR_COUNT} ẩn dụ neon</Tag>
                <Tag color="geekblue" style={{ margin: 0 }}>{parsed.sceneCount} cảnh</Tag>
                <Tag style={{ margin: 0 }}>~{parsed.estSec}s</Tag>
              </Space>
            }
            extra={
              <Space wrap>
                <Button
                  size="small"
                  icon={<AppstoreOutlined />}
                  onClick={() => {
                    setDrawerTab('scenes');
                    setDrawerOpen(true);
                  }}
                >
                  Kho {PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')}+ Bối cảnh &amp; Ẩn dụ
                </Button>
                <Button
                  size="small"
                  icon={<CopyOutlined />}
                  onClick={() => {
                    navigator.clipboard.writeText(buildExternalAIPrompt({ engine: 'triet_ly', musicList }));
                    message.success(`Đã chép Prompt Triết Lý Neon (đủ ${PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')}+ cảnh, ${PHILOSOPHY_METAPHOR_COUNT} ẩn dụ & thẻ giọng đọc)!`);
                  }}
                >
                  Chép Prompt AI ngoài
                </Button>
                <Button size="small" type="primary" icon={<ThunderboltOutlined />} onClick={() => setAiModal(true)}>
                  Đạo diễn AI
                </Button>
              </Space>
            }
          >
            <Alert
              type="info"
              showIcon
              style={{ marginBottom: 12 }}
              message="Âm thanh & bối cảnh chuyên biệt cho Triết Lý Đêm Khuya"
              description={`Mặc định dùng giọng mẫu khô sạch (${DEFAULT_CLONE_FILE}), nhạc nền gốc Triết Lý Đêm Khuya stereo và không chèn âm thanh chuyển cảnh để giữ mạch cảm xúc liền mạch. Kết xuất từ ${PHILOSOPHY_BASE_COUNT} kiến trúc wireframe × ${PHILOSOPHY_VARIANT_COUNT} biến thể khí quyển × ${PHILOSOPHY_ACCENTS.length} bảng màu = ${PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')} bối cảnh cùng ${PHILOSOPHY_METAPHOR_COUNT} ẩn dụ neon chuyển động.`}
            />

            <Space wrap size={[6, 6]} style={{ marginBottom: 10 }}>
              <Typography.Text type="secondary" style={{ fontSize: 12 }}>Kịch bản mẫu:</Typography.Text>
              {TEMPLATES.map((tpl) => (
                <Tag
                  key={tpl.id}
                  color="blue"
                  style={{ cursor: 'pointer', margin: 0 }}
                  onClick={() => {
                    setScript(tpl.script);
                    setMusic(tpl.music);
                    setAccentTheme(tpl.theme);
                    setHostStyle(tpl.host);
                    message.success(`Đã nạp mẫu: ${tpl.label}`);
                  }}
                >
                  {tpl.label}
                </Tag>
              ))}
            </Space>

            <VoiceTagToolbar onInsert={(tk) => handleInsert(`${tk} `)} />

            <Input.TextArea
              ref={taRef}
              value={script}
              onChange={(e) => setScript(e.target.value)}
              rows={15}
              style={{ marginTop: 8, fontFamily: 'ui-monospace, Consolas, monospace', fontSize: 12.5 }}
            />

            <Divider style={{ margin: '12px 0' }} />
            <Space direction="vertical" size={8} style={{ width: '100%' }}>
              <Space wrap size={[4, 4]}>
                <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Chèn nhanh cảnh wireframe:</Typography.Text>
                {QUICK_BASE_SCENES.map((s) => (
                  <Tag
                    key={s.id}
                    style={{ cursor: 'pointer', margin: 0, fontSize: 11 }}
                    onClick={() => handleInsert(`\n\nCẢNH: ${s.id} | con_lac | trái: giữ lại | phải: buông tay | pose: dung\n`)}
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
                <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Đồ họa ẩn dụ neon ({PHILOSOPHY_METAPHOR_COUNT}):</Typography.Text>
                {PHILOSOPHY_METAPHORS.map((m) => (
                  <Tag
                    key={m.id}
                    color="cyan"
                    style={{ cursor: 'pointer', margin: 0, fontSize: 11 }}
                    onClick={() => handleInsert(` | ${m.id} `)}
                  >
                    {m.label}
                  </Tag>
                ))}
              </Space>
            </Space>
          </Card>
        </Space>
      </Col>

      <Col xs={24} xl={9}>
        <Card title="Thiết lập Triết Lý Neon Studio">
          <Form layout="vertical">
            <Row gutter={12}>
              <Col span={12}>
                <Form.Item label="Khung hình xuất">
                  <Select
                    value={aspect}
                    onChange={setAspect}
                    options={[
                      { value: 'ngang', label: 'Ngang 16:9 (Chuẩn luận điểm)' },
                      { value: 'doc', label: 'Dọc 9:16 (Toàn màn hình)' },
                    ]}
                  />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item label="Phong cách nhân vật">
                  <Select value={hostStyle} onChange={setHostStyle} options={HOST_STYLES} />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item label={`Bảng màu ánh sáng Neon (${PHILOSOPHY_ACCENTS.length} tông)`}>
              <Select
                value={accentTheme}
                onChange={setAccentTheme}
                options={PHILOSOPHY_ACCENTS.map((t) => ({
                  value: t.id,
                  label: (
                    <Space size={8}>
                      <span style={{ width: 12, height: 12, borderRadius: '50%', background: t.primary, display: 'inline-block' }} />
                      <span>{t.name}</span>
                    </Space>
                  ),
                }))}
              />
            </Form.Item>

            <Form.Item label="Giọng đọc (Mặc định giọng mẫu tách từ video gốc)">
              <Select
                value={voice}
                onChange={setVoice}
                options={voiceOptions}
                showSearch
                optionFilterProp="label"
                popupMatchSelectWidth={false}
              />
            </Form.Item>

            <Form.Item label="Phong cách diễn xuất">
              <Select value={voiceStyle} onChange={setVoiceStyle} options={VOICE_STYLE_OPTIONS} />
            </Form.Item>

            <Row gutter={12}>
              <Col span={12}>
                <Form.Item label="Nhịp đọc">
                  <Select
                    value={speed}
                    onChange={setSpeed}
                    options={[
                      { value: 0.93, label: 'Chậm lắng (0.93×)' },
                      { value: 0.97, label: 'Radio Đêm Khuya (0.97×)' },
                      { value: 1.0, label: 'Tự nhiên (1.0×)' },
                      { value: 1.06, label: 'Nhanh rõ (1.06×)' },
                    ]}
                  />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item label="Nhạc nền">
                  <Select value={music} onChange={setMusic} options={musicOptions} showSearch optionFilterProp="label" />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item label={`Âm lượng nhạc nền: ${musicVol}%`}>
              <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
            </Form.Item>

            <Form.Item style={{ marginBottom: showBrand ? 10 : 14 }}>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <Typography.Text strong>Hiện tiêu đề viền rỗng đầu video</Typography.Text>
                <Switch checked={showBrand} onChange={setShowBrand} checkedChildren="Hiện" unCheckedChildren="Ẩn" />
              </Space>
            </Form.Item>
            {showBrand && (
              <Form.Item label="Chữ đầu khung hình">
                <Input value={brandText} onChange={(e) => setBrandText(e.target.value)} maxLength={42} placeholder="GÓC SUY NGẪM" />
              </Form.Item>
            )}

            <Button
              type="primary"
              size="large"
              block
              className="render-cta-btn"
              icon={<RocketOutlined />}
              loading={submitting}
              onClick={handleRender}
            >
              Kết xuất Video Triết Lý Neon MP4
            </Button>
          </Form>
        </Card>
      </Col>

      <Drawer
        title={
          <Space>
            <AppstoreOutlined />
            <span>Kho {PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')}+ Bối cảnh Wireframe &amp; {PHILOSOPHY_METAPHOR_COUNT} Ẩn dụ Neon</span>
          </Space>
        }
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        width={680}
      >
        <Tabs
          activeKey={drawerTab}
          onChange={(k) => setDrawerTab(k as 'scenes' | 'metaphors')}
          items={[
            {
              key: 'scenes',
              label: `Bối cảnh Wireframe (${filteredScenes.length.toLocaleString('vi-VN')}/${PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')})`,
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
                                handleInsert(`\n\nCẢNH: ${item.id} | con_lac | trái: giữ lại | phải: buông tay | pose: dung\n`);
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
              label: `Ẩn dụ Neon (${PHILOSOPHY_METAPHOR_COUNT})`,
              children: (
                <List
                  size="small"
                  dataSource={PHILOSOPHY_METAPHORS}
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
                            handleInsert(` | ${m.id} `);
                            message.success(`Đã chèn ẩn dụ neon: ${m.label}`);
                          }}
                        >
                          Chèn
                        </Button>,
                      ]}
                    >
                      <List.Item.Meta
                        title={<Typography.Text strong>{m.label}</Typography.Text>}
                        description={<Typography.Text code style={{ fontSize: 11 }}>{m.id}</Typography.Text>}
                      />
                    </List.Item>
                  )}
                />
              ),
            },
          ]}
        />
      </Drawer>

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="triet_ly"
        me={me}
        musicList={musicList}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
          if (res.recommendedVoice) setVoice(res.recommendedVoice);
        }}
      />
    </Row>
  );
};
