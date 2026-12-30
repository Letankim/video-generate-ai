import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Divider,
  Form,
  Input,
  Row,
  Select,
  Slider,
  Space,
  Switch,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  BulbOutlined,
  CopyOutlined,
  RocketOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import { apiFetch, getVoiceSettings, MeResponse, MusicTrack } from '../lib/api';
import { MUSIC_OPTIONS_FALLBACK } from '../data/templates';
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

const ACCENT_THEMES = [
  { id: 'amber_cyan', name: 'Vàng Hổ Phách & Xanh Băng', bg: '#000000', wire: 'rgba(226,232,240,0.40)', primary: '#eab308', secondary: '#38bdf8', pink: '#ec4899', danger: '#ef4444' },
  { id: 'violet_ice', name: 'Tím Đêm & Xanh Băng', bg: '#03030a', wire: 'rgba(216,180,254,0.34)', primary: '#a78bfa', secondary: '#67e8f9', pink: '#f472b6', danger: '#fb7185' },
  { id: 'crimson_gold', name: 'Đỏ Điện Ảnh & Vàng Kim', bg: '#050204', wire: 'rgba(248,250,252,0.30)', primary: '#f59e0b', secondary: '#fb7185', pink: '#f43f5e', danger: '#ef4444' },
  { id: 'emerald_mint', name: 'Xanh Ngọc & Bạc Hà', bg: '#010605', wire: 'rgba(209,250,229,0.32)', primary: '#34d399', secondary: '#38bdf8', pink: '#fbbf24', danger: '#f87171' },
  { id: 'monochrome_gold', name: 'Tối Giản Trắng & Vàng Ấm', bg: '#000000', wire: 'rgba(255,255,255,0.40)', primary: '#fde047', secondary: '#e2e8f0', pink: '#fbbf24', danger: '#ef4444' },
];

const HOST_STYLES = [
  { value: 'nam_hoodie', label: 'Nam áo khoác hoodie' },
  { value: 'nam_ao_choang', label: 'Nam áo choàng tối giản' },
  { value: 'nu_ao_choang', label: 'Nữ áo choàng thanh lịch' },
  { value: 'nu_len', label: 'Nữ áo len ấm áp' },
];

const SCENES = [
  { id: 'hanh_lang_vo_tan', label: 'Hành lang vô tận' },
  { id: 'can_phong_trong', label: 'Căn phòng trống có cửa' },
  { id: 'phong_dem_suy_tu', label: 'Phòng đêm suy tư' },
  { id: 'tram_xe_dem', label: 'Trạm xe đêm' },
  { id: 'san_thuong_dem', label: 'Sân thượng đêm' },
  { id: 'cau_thang_xoan', label: 'Cầu thang xoắn' },
  { id: 'thu_vien_bong_toi', label: 'Thư viện bóng tối' },
  { id: 'ga_tau_dem', label: 'Ga tàu đêm' },
  { id: 'cua_so_mua', label: 'Cửa sổ mưa' },
  { id: 'con_duong_ngan_sao', label: 'Đường ngàn sao' },
  { id: 'san_khau_anh_sang', label: 'Sân khấu ánh sáng' },
  { id: 'ban_lam_viec_dem', label: 'Bàn làm việc đêm' },
];

const METAPHORS = [
  { id: 'con_lac', label: 'Con lắc' },
  { id: 'dau_x', label: 'Dấu X gạch bỏ' },
  { id: 'thanh_nang_luong', label: 'Thanh năng lượng' },
  { id: 'so_sanh', label: 'So sánh đối chiếu' },
  { id: 'dien_thoai_dem', label: 'Điện thoại 0:00' },
  { id: 'ban_co', label: 'Bàn cờ bế tắc' },
  { id: 'khoi_lap_phuong', label: 'Khối lập phương' },
  { id: 'cua_anh_sang', label: 'Cửa ánh sáng' },
  { id: 'can_bang', label: 'Cán cân lệch' },
  { id: 'vong_lap', label: 'Vòng lặp' },
  { id: 'do_thi_song', label: 'Đồ thị sóng' },
  { id: 'la_ban', label: 'La bàn' },
];

const TEMPLATES = [
  {
    id: 'phong_trong',
    label: 'Đừng Giữ Cửa Cho Căn Phòng Trống',
    music: 'tram_lang',
    theme: 'amber_cyan',
    host: 'nam_hoodie',
    script: `TIÊU ĐỀ: Đừng Giữ Cửa Cho Căn Phòng Trống
NHẠC: tram_lang
NHÂN VẬT: nam_hoodie
MÀU: amber_cyan

CẢNH: hanh_lang_vo_tan | con_lac | trái: giữ lại | phải: buông tay | nhãn: không có hồi kết | pose: dung
[thở dài] Thực ra đau hơn cả việc kết thúc... là cứ dây dưa không có hồi kết.
Nói yêu thì không thấy hi vọng, nói buông thì lại nhớ đến cồn cào.

CẢNH: can_phong_trong | dau_x | nhãn: câu trả lời đủ rõ để đi; lý do đủ đẹp để ở lại | pose: mo_cua
[dịu dàng] Cái bẫy lớn nhất không nằm ở người kia, mà ở chỗ bạn tự biến mình thành người giữ cửa cho một căn phòng đã trống rỗng.

CẢNH: can_phong_trong | thanh_nang_luong | nhãn: thời gian; sự tỉnh táo | pose: dung
Mỗi ngày bạn chờ đợi, nó lặng lẽ rút cạn cả thời gian lẫn sự tỉnh táo của bạn từng chút một.

CẢNH: phong_dem_suy_tu | dien_thoai_dem | giờ: 0:00 | nhãn: phản xạ thói quen | pose: chi_tay
[thì thầm] Đừng nhầm lẫn giữa "không đành lòng" và "xứng đáng". Nỗi nhớ lúc nửa đêm chỉ là thói quen chưa kịp nguội.

CẢNH: tram_xe_dem | ban_co | nhãn: thu hồi bàn cờ | pose: hai_nguoi
Rời khỏi một ván cờ bế tắc không phải là thua. Đó là giữ nguyên danh dự sống trước khi bị bào mòn đến cạn kiệt.

CẢNH: con_duong_ngan_sao | cua_anh_sang | pose: quay_lung
[ấm áp] Bạn không chậm trễ. Bạn không hỏng. Bạn vẫn đang trở thành phiên bản bình an hơn của chính mình.`,
  },
  {
    id: 'kiet_suc',
    label: 'Cố Gắng Quá Nhiều Mà Vẫn Kiệt Sức',
    music: 'lofi_chill',
    theme: 'violet_ice',
    host: 'nam_ao_choang',
    script: `TIÊU ĐỀ: Cố Gắng Quá Nhiều Mà Vẫn Kiệt Sức
NHẠC: lofi_chill
NHÂN VẬT: nam_ao_choang
MÀU: violet_ice

CẢNH: ban_lam_viec_dem | vong_lap | nhãn: guồng quay vô tận | pose: suy_ngam
[thở dài] Có những ngày bạn bận từ sáng tới đêm... nhưng ngồi lại vẫn chẳng thấy mình tiến lên bao nhiêu.

CẢNH: cau_thang_xoan | thanh_nang_luong | nhãn: năng lượng tinh thần; sự tập trung | pose: dung
Thứ bào mòn bạn nhanh nhất không phải là khối lượng việc, mà là phải gồng lên chứng minh mình ổn mỗi giờ.

CẢNH: cua_so_mua | can_bang | trái: kỳ vọng người khác | phải: giới hạn bản thân | pose: chi_tay
[dịu dàng] Khi cán cân luôn nghiêng về phía người khác, phần nhẹ bẫng bị bỏ quên lại chính là bạn.

CẢNH: thu_vien_bong_toi | la_ban | nhãn: hướng đi thật | pose: dung
Nghỉ một nhịp không làm bạn tụt lại. Nó chỉ giúp chiếc la bàn bên trong kịp dừng rung trước khi bạn bước tiếp.

CẢNH: san_khau_anh_sang | cua_anh_sang | pose: quay_lung
[ấm áp] Đi chậm cũng được, miễn là bạn đang đi về phía khiến lòng mình còn muốn thức dậy mỗi sáng.`,
  },
  {
    id: 'nua_dem',
    label: 'Nửa Đêm 0:00 Và Những Câu Hỏi Cũ',
    music: 'lang_man',
    theme: 'crimson_gold',
    host: 'nu_ao_choang',
    script: `TIÊU ĐỀ: Nửa Đêm 0:00 Và Những Câu Hỏi Cũ
NHẠC: lang_man
NHÂN VẬT: nu_ao_choang
MÀU: crimson_gold

CẢNH: phong_dem_suy_tu | dien_thoai_dem | giờ: 0:00 | nhãn: chưa ngủ | pose: dung
[thì thầm] Ban ngày ta đóng vai rất giỏi. Chỉ đến đúng 0:00, những điều tưởng đã quên mới khẽ gõ cửa trở lại.

CẢNH: cua_so_mua | do_thi_song | nhãn: biên độ cảm xúc | pose: suy_ngam
Tâm trí con người giống như mặt nước sau mưa. Càng cố lấy tay đè phẳng, sóng lại càng xô mạnh hơn.

CẢNH: ga_tau_dem | so_sanh | trái: hối tiếc cũ | phải: cơ hội mới | pose: chi_tay
Đau không phải vì chuyến tàu đã chạy, mà vì ta cứ đứng mãi ở sân ga nhìn theo bảng giờ cũ.

CẢNH: san_thuong_dem | khoi_lap_phuong | nhãn: khoảng lặng bình yên | pose: dung
[dịu dàng] Có những câu trả lời không cần tìm trong đêm. Cứ đặt điện thoại xuống, sáng mai mọi thứ sẽ nhẹ đi một nửa.

CẢNH: con_duong_ngan_sao | cua_anh_sang | pose: quay_lung
[cười nhẹ] Ngủ ngon nhé. Ngày mai vẫn còn rộng lắm để bạn bắt đầu lại.`,
  },
  {
    id: 'roi_van_co',
    label: 'Bản Lĩnh Khi Dám Rời Khỏi Ván Cờ',
    music: 'tram_lang',
    theme: 'emerald_mint',
    host: 'nu_len',
    script: `TIÊU ĐỀ: Bản Lĩnh Khi Dám Rời Khỏi Ván Cờ
NHẠC: tram_lang
NHÂN VẬT: nu_len
MÀU: emerald_mint

CẢNH: tram_xe_dem | ban_co | nhãn: ván cờ bế tắc | pose: hai_nguoi
[nghiêm] Người trưởng thành không phải người cố thắng mọi ván cờ, mà là người biết ván nào không đáng để tiếp tục.

CẢNH: hanh_lang_vo_tan | dau_x | nhãn: sợ mất mát; sợ bắt đầu lại | pose: dung
Thứ giữ chân ta lâu nhất chưa bao giờ là tình cảm sâu đậm... mà là nỗi tiếc công sức đã bỏ ra.

CẢNH: thu_vien_bong_toi | khoi_lap_phuong | nhãn: giá trị tự thân | pose: chi_tay
[dịu dàng] Tự tôn giống như một khối sáng nhỏ bên trong. Bạn càng nhượng bộ sai chỗ, ánh sáng ấy càng mờ đi.

CẢNH: san_thuong_dem | la_ban | nhãn: chọn lại chính mình | pose: dung
Bước ra khỏi nơi không thuộc về mình, ban đầu hơi lạnh, nhưng gió thật bao giờ cũng giúp ta tỉnh táo hơn.

CẢNH: san_khau_anh_sang | cua_anh_sang | pose: quay_lung
[ấm áp] Chọn dừng đúng lúc cũng là một dạng dũng cảm rất đẹp.`,
  },
];

function parseFirstScene(script: string) {
  const lines = script.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  let title = 'Góc Suy Ngẫm Đêm Khuya';
  let scene = 'hanh_lang_vo_tan';
  let metaphor = 'con_lac';
  let left = 'giữ lại';
  let right = 'buông tay';
  let subtitle = '';
  let sceneCount = 0;

  for (const l of lines) {
    const mt = l.match(/^(?:TIÊU\s*ĐỀ|TÊN)\s*:\s*(.+)$/i);
    if (mt) {
      title = mt[1].trim();
      continue;
    }
    const ms = l.match(/^CẢNH\s*:\s*(.+)$/i);
    if (ms) {
      sceneCount += 1;
      if (sceneCount === 1) {
        const parts = ms[1].split('|').map((s) => s.trim());
        scene = parts[0] || scene;
        metaphor = parts[1] || metaphor;
        for (const p of parts.slice(2)) {
          const kv = p.match(/^([^:]+):\s*(.+)$/);
          if (!kv) continue;
          const k = kv[1].trim().toLowerCase();
          if (k === 'trái' || k === 'trai') left = kv[2].trim();
          if (k === 'phải' || k === 'phai') right = kv[2].trim();
        }
      }
      continue;
    }
    if (!subtitle && sceneCount === 1 && !/^(NHẠC|NHÂN VẬT|MÀU|CẢNH)\s*:/i.test(l)) {
      subtitle = l.replace(/\[[^\]\n]{1,48}\]/g, '').trim();
    }
  }
  const words = lines
    .filter((l) => !/^(TIÊU ĐỀ|TÊN|NHẠC|NHÂN VẬT|MÀU|CẢNH)\s*:/i.test(l))
    .join(' ')
    .replace(/\[[^\]\n]{1,48}\]/g, '')
    .split(/\s+/)
    .filter(Boolean).length;
  const estSec = Math.max(10, Math.round(words / 3.8 + sceneCount * 0.8));
  return { title, scene, metaphor, left, right, subtitle, sceneCount, words, estSec };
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
  const [music, setMusic] = useState(TEMPLATES[0].music);
  const [musicVol, setMusicVol] = useState(42);
  const [voice, setVoice] = useState('vina:Quang Sơn');
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>('midnight_essay');
  const [speed, setSpeed] = useState(0.97);
  const [showBrand, setShowBrand] = useState(true);
  const [brandText, setBrandText] = useState('GÓC SUY NGẪM');
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [aiModal, setAiModal] = useState(false);
  const taRef = useRef<any>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const parsed = useMemo(() => parseFirstScene(script), [script]);
  const themeObj = ACCENT_THEMES.find((t) => t.id === accentTheme) || ACCENT_THEMES[0];

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: false, vieneuPrefix: 'vieneu:', customElevenLabsId: voiceDefaults.elevenlabsVoiceId }),
    [voices, clones, voiceDefaults.elevenlabsVoiceId]
  );

  // Live animated preview canvas matching the real engine
  useEffect(() => {
    const cv = canvasRef.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    if (!ctx) return;
    let raf = 0;
    const draw = (now: number) => {
      const t = now * 0.001;
      const W = cv.width;
      const H = cv.height;
      ctx.fillStyle = themeObj.bg;
      ctx.fillRect(0, 0, W, H);
      const rg = ctx.createRadialGradient(W * 0.5, H * 0.5, 10, W * 0.5, H * 0.5, W * 0.6);
      rg.addColorStop(0, themeObj.primary + '28');
      rg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = rg;
      ctx.fillRect(0, 0, W, H);

      // Perspective wireframe preview
      ctx.strokeStyle = themeObj.wire;
      ctx.lineWidth = 1.2;
      const vx = W * 0.5;
      const vy = H * 0.48;
      if (parsed.scene.includes('hanh_lang') || parsed.scene.includes('cau_thang')) {
        const drift = (t * 0.25) % 1;
        for (let i = 0; i < 6; i++) {
          const s = Math.pow((i + drift) / 6, 1.5);
          const rw = W * (0.14 + s * 0.95);
          const rh = H * (0.12 + s * 0.85);
          ctx.globalAlpha = 0.15 + 0.5 * s;
          ctx.strokeRect(vx - rw / 2, vy - rh / 2, rw, rh);
        }
        ctx.globalAlpha = 1;
      } else {
        const bw = W * 0.52;
        const bh = H * 0.42;
        ctx.strokeRect(vx - bw / 2, vy - bh / 2, bw, bh);
        [
          [vx - bw / 2, vy - bh / 2, 0, 0],
          [vx + bw / 2, vy - bh / 2, W, 0],
          [vx - bw / 2, vy + bh / 2, 0, H],
          [vx + bw / 2, vy + bh / 2, W, H],
        ].forEach(([x1, y1, x2, y2]) => {
          ctx.beginPath();
          ctx.moveTo(x1, y1);
          ctx.lineTo(x2, y2);
          ctx.stroke();
        });
      }

      // Animated neon metaphor snippet
      const cx = W * 0.52;
      const cy = H * 0.54;
      if (parsed.metaphor.includes('con_lac')) {
        const swing = Math.sin(t * 2.1) * 0.55;
        const arm = Math.min(W, H) * 0.34;
        const bx = cx + Math.sin(swing) * arm;
        const by = cy - H * 0.16 + Math.cos(swing) * arm;
        const col = swing < -0.1 ? themeObj.pink : swing > 0.1 ? themeObj.primary : themeObj.secondary;
        ctx.strokeStyle = 'rgba(255,255,255,0.85)';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(cx, cy - H * 0.16);
        ctx.lineTo(bx, by);
        ctx.stroke();
        ctx.strokeStyle = col;
        ctx.lineWidth = 3;
        ctx.shadowColor = col;
        ctx.shadowBlur = 14;
        ctx.beginPath();
        ctx.arc(bx, by, 14, 0, Math.PI * 2);
        ctx.stroke();
        ctx.shadowBlur = 0;
        ctx.font = '700 12px "Be Vietnam Pro", sans-serif';
        ctx.fillStyle = themeObj.pink;
        ctx.textAlign = 'center';
        ctx.fillText(parsed.left, cx - W * 0.18, cy + 16);
        ctx.fillStyle = themeObj.primary;
        ctx.fillText(parsed.right, cx + W * 0.18, cy + 16);
      } else if (parsed.metaphor.includes('dien_thoai')) {
        ctx.strokeStyle = themeObj.secondary;
        ctx.lineWidth = 2.5;
        ctx.shadowColor = themeObj.secondary;
        ctx.shadowBlur = 16;
        ctx.strokeRect(cx - 28, cy - 48, 56, 96);
        ctx.shadowBlur = 0;
        ctx.fillStyle = '#fff';
        ctx.font = '700 14px "Be Vietnam Pro", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('0:00', cx, cy - 6);
      } else {
        ctx.strokeStyle = themeObj.primary;
        ctx.lineWidth = 2.5;
        ctx.shadowColor = themeObj.primary;
        ctx.shadowBlur = 14;
        ctx.beginPath();
        ctx.arc(cx, cy, 32 + Math.sin(t * 2) * 3, 0, Math.PI * 2);
        ctx.stroke();
        ctx.shadowBlur = 0;
      }

      // Stylized minimal host silhouette preview
      const hx = W * 0.18;
      const fy = H * 0.90;
      ctx.fillStyle = hostStyle.startsWith('nu') ? '#9a6b52' : '#4b5563';
      ctx.fillRect(hx - 16, fy - 76, 32, 42);
      ctx.fillStyle = '#1e2d4d';
      ctx.fillRect(hx - 13, fy - 34, 11, 30);
      ctx.fillRect(hx + 2, fy - 34, 11, 30);
      ctx.fillStyle = '#f2c8a8';
      ctx.beginPath();
      ctx.arc(hx, fy - 90, 14, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#2b1e16';
      ctx.beginPath();
      ctx.arc(hx, fy - 94, 14.5, Math.PI, Math.PI * 2);
      ctx.fill();

      // Top brand outline & subtitle
      if (showBrand && brandText) {
        ctx.font = '900 16px "Be Vietnam Pro", sans-serif';
        ctx.textAlign = 'center';
        ctx.strokeStyle = 'rgba(248,250,252,0.88)';
        ctx.lineWidth = 1.2;
        ctx.strokeText(brandText.toUpperCase(), W / 2, H * 0.08);
      }
      if (parsed.subtitle) {
        ctx.font = 'italic 700 12px "Be Vietnam Pro", sans-serif';
        ctx.fillStyle = '#fff';
        ctx.textAlign = 'center';
        ctx.fillText(parsed.subtitle.slice(0, 56), W / 2, H * 0.21);
      }
      raf = requestAnimationFrame(draw);
    };
    raf = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(raf);
  }, [parsed, themeObj, hostStyle, showBrand, brandText]);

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
                <span>Xem trước trực tiếp · Wireframe Đêm Khuya</span>
                <Tag color="geekblue" style={{ margin: 0 }}>{parsed.sceneCount} cảnh</Tag>
                <Tag style={{ margin: 0 }}>~{parsed.estSec}s</Tag>
              </Space>
            }
            extra={
              <Space wrap>
                <Button
                  size="small"
                  icon={<CopyOutlined />}
                  onClick={() => {
                    navigator.clipboard.writeText(buildExternalAIPrompt({ engine: 'triet_ly', musicList }));
                    message.success('Đã chép Prompt Triết Lý Neon (đủ 12 cảnh, 12 ẩn dụ & thẻ giọng đọc)!');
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
            <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 14 }}>
              <canvas
                ref={canvasRef}
                width={aspect === 'doc' ? 270 : 560}
                height={aspect === 'doc' ? 480 : 315}
                style={{
                  width: aspect === 'doc' ? 220 : '100%',
                  maxWidth: aspect === 'doc' ? 220 : 560,
                  borderRadius: 12,
                  border: '1px solid rgba(148,163,184,0.28)',
                  background: '#000',
                }}
              />
            </div>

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
              rows={13}
              style={{ marginTop: 8, fontFamily: 'ui-monospace, Consolas, monospace', fontSize: 12.5 }}
            />

            <Divider style={{ margin: '12px 0' }} />
            <Space direction="vertical" size={8} style={{ width: '100%' }}>
              <Space wrap size={[4, 4]}>
                <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Chèn cảnh wireframe:</Typography.Text>
                {SCENES.map((s) => (
                  <Tag key={s.id} style={{ cursor: 'pointer', margin: 0, fontSize: 11 }} onClick={() => handleInsert(`\n\nCẢNH: ${s.id} | con_lac | trái: giữ lại | phải: buông tay | pose: dung\n`)}>
                    {s.label}
                  </Tag>
                ))}
              </Space>
              <Space wrap size={[4, 4]}>
                <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Đồ họa ẩn dụ neon:</Typography.Text>
                {METAPHORS.map((m) => (
                  <Tag key={m.id} color="cyan" style={{ cursor: 'pointer', margin: 0, fontSize: 11 }} onClick={() => handleInsert(` | ${m.id} `)}>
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

            <Form.Item label="Bảng màu ánh sáng Neon">
              <Select
                value={accentTheme}
                onChange={setAccentTheme}
                options={ACCENT_THEMES.map((t) => ({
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

            <Form.Item label="Giọng đọc (Mặc định Nam trầm ấm)">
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
