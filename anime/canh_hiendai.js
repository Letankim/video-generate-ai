// KHO CẢNH HIỆN ĐẠI / STUDIO / CÔNG NGHỆ (8 cảnh 3D WebGL2 dựng hoàn toàn bằng code)
(function(){
const cu=(g,s,x,y,co_,c='#fff',f='T',w=900)=>{g.font=`${w} ${co_}px ${f}`;g.fillStyle=c;g.textAlign='center';g.textBaseline='middle';g.fillText(s,x,y);};
const o_=(g,x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h);};

KHO.van_phong_ai={ten:'Văn phòng Startup & AI',kenh:'hien_dai',buoi:['nhaSang','dem'],den:[0,3.1,2.2],sang:1.6,troi:1,loc:'sang',nui:0,thu:['nam',-.45,2.3,.2],cam:{y:1.4,z:-1.2,hor:940},cs:.65,cw:[1.5,1.8,5.2],hat:{nhaSang:['bui'],dem:['bui']},
 anh(g){o_(g,0,0,1200,480,'#0f172a');cu(g,'AI STUDIO PRO',600,180,108,'#38bdf8');cu(g,'Sáng tạo Video tự động',600,320,56,'#fde047','T',700);
  o_(g,1220,0,760,480,'#0b192c');for(let i=0;i<6;i++){const h=90+i*48;o_(g,1270+i*112,420-h,74,h,i===5?'#22c55e':'#38bdf8');}},
 dung(L,b){const d=b==='dem';phongHop(L,{x:3.2,z:5.2,t:d?'#1e293b':'#e8eef5',s:d?'#0f172a':'#cbd5e1',sm:.3,c:[-2.4,.8,2.4,2.6],tr_:d?'#111827':'#f1f5f9'});
  bien(L,-1.9,1.35,5.08,1.9,2.55,uv(0,0,1200,480),1,'#1e293b');
  L.hop(-0.4,0,3.1,2.2,.68,3.85,'#475569',0,{b:1});L.hop(-0.5,.68,3.02,2.3,.74,3.92,d?'#334155':'#f8fafc',0,{b:1});
  L.hop(0.05,.74,3.32,1.65,1.42,3.38,'#0f172a');bien(L,0.10,.79,3.31,1.60,1.37,uv(1220,0,760,480),1);
  chauCay(L,-2.6,4.2,1.4);chauCay(L,2.6,4.2,1.4);
  for(const x of[-1.6,0,1.6])L.hop(x-.45,3.02,1.8,x+.45,3.08,2.1,d?'#bae6fd':'#fffdf2',6);}};

KHO.quan_cafe_chill={ten:'Quán cà phê hiện đại',kenh:'hien_dai',buoi:['chieu','sang','dem'],den:[0,2.75,2.4],sang:{dem:1.8,chieu:1.1},troi:1,nui:0,thu:['nam',-.4,2.95,.25],cam:{y:1.38,z:-1.1,hor:950},hat:{chieu:['bui'],dem:['bui']},
 anh(g){o_(g,0,0,1100,420,'#231f20');cu(g,'COFFEE & STUDIO',550,150,86,'#fde68a');cu(g,'ESPRESSO · LATTE · MATCHA',550,290,46,'#f3f4f6','T',700);},
 dung(L,b){const d=b==='dem';phongHop(L,{x:3.0,z:5.0,t:d?'#3b2a22':'#efe0ce',s:'#7c5840',sm:2,c:[-2.5,.75,-0.5,2.2]});
  bien(L,.2,1.6,4.94,2.5,2.45,uv(0,0,1100,420),1);
  L.hop(.2,0,3.6,2.8,.88,4.3,'#5c3a24',3,{b:1});L.hop(.1,.88,3.5,2.9,.95,4.4,'#d9a773',3,{b:1});
  L.hop(.8,.95,3.75,1.4,1.35,4.15,'#94a3b8',0,{b:1});
  L.hop(-1.5,.68,2.35,-.6,.73,2.95,'#b87c4b',3,{b:1});L.ong([-1.05,0,2.65],[-1.05,.68,2.65],.05,.06,'#333',0,10);
  voi(L,-1.05,.73,2.65,.05,'#fbf6ec',{h:.1});chauCay(L,-2.3,4.2,1.2);
  for(const x of[-1.2,0.2,1.6]){L.ong([x,3.1,2.4],[x,2.55,2.4],.01,.01,'#222',0,6);L.tien(x,2.35,2.4,[[.16,0],[.05,.18]],'#fbbf24',6,{n:16});}}};

KHO.san_thuong_thanh_pho={ten:'Sân thượng thành phố',kenh:'hien_dai',buoi:['dem','chieu','sang'],ngoaiTroi:1,troi:1,nui:0,thu:['nam',0,2.9,.2],cam:{y:1.45,z:-1.4,hor:930},hat:{dem:['bui'],chieu:['canh']},quang:{dem:[[-1.8,1.5,4.6,1.3,'56,189,248',.45],[1.8,1.5,4.6,1.3,'244,114,182',.45]]},
 dung(L,b){const d=b==='dem';datNen(L,d?'#1f2937':'#64748b',10,-1.8,6);
  L.hop(-5,0,4.1,5,.92,4.22,d?'#334155':'#cbd5e1',0);L.hop(-5,.92,4.08,5,1.0,4.26,'#94a3b8',0);
  for(let i=-4;i<=4;i++){const h=2.6+((i*7+13)%5)*.9,x=i*1.6;L.hop(x-.65,-2,9.5+Math.abs(i)*.4,x+.65,h,11.2+Math.abs(i)*.4,d?'#0f172a':'#64748b',0);
   if(d)for(let y=.2;y<h-.3;y+=.65)for(let dx=-.4;dx<=.4;dx+=.4)if(((i*3+(y*4|0))%3)!==0)L.hop(x+dx-.12,y,9.48+Math.abs(i)*.4,x+dx+.12,y+.28,9.50+Math.abs(i)*.4,'#fde68a',6);}
  L.hop(-2.2,0,3.2,-1.1,.45,3.7,'#475569',0,{b:1});chauCay(L,2.1,3.5,1.1);}};

KHO.bai_bien_nang={ten:'Bãi biển nhiệt đới',kenh:'hien_dai',buoi:['chieu','sang','dem'],ngoaiTroi:1,troi:1,nui:0,thu:['nam',0,2.9,-.2],cam:{y:1.4,z:-1.5,hor:960},hat:{chieu:['bui'],dem:['dom']},
 dung(L,b){const d=b==='dem';datNen(L,d?'#7f6f52':'#edd299',12,-2,4.8);datNen(L,d?'#1e3a5f':'#0ea5e9',20,4.8,24);
  for(let i=0;i<5;i++)L.hop(-10,-.01,4.8+i*.3,10,.02,4.95+i*.3,'#e0f2fe',6);
  L.ong([-2.2,0,3.6],[-2.4,2.6,3.5],.14,.09,'#78350f',0,10);for(let i=0;i<6;i++){const a=i*1.05;L.la([-2.4,2.6,3.5],[Math.cos(a),-.1,Math.sin(a)],1.2,'#16a34a',0,sr(i+10),.65);}
  L.hop(1.4,0,3.1,2.6,.22,3.7,'#f8fafc',0,{b:1});L.hop(1.6,.22,3.05,2.4,.28,3.65,'#38bdf8',0);}};

KHO.san_khau_anh_sang={ten:'Sân khấu sự kiện Keynote',kenh:'hien_dai',buoi:['nha'],den:[0,3.5,2.0],sang:1.9,troi:0,thu:['nam',0,2.85,0],cam:{y:1.4,z:-1.3,hor:960},quang:[[-1.9,3.2,3.5,1.8,'56,189,248',.55],[1.9,3.2,3.5,1.8,'251,191,36',.55]],hat:['bui'],
 anh(g){o_(g,0,0,1500,620,'#020617');o_(g,24,24,1452,572,'#0c4a6e');cu(g,'KEYNOTE 2026',750,240,148,'#f8fafc');cu(g,'TƯƠNG LAI TRONG TẦM TAY',750,420,66,'#fde047','T',700);},
 dung(L){phongHop(L,{x:3.8,z:5.4,t:'#0f172a',s:'#1e293b',sm:.3,tr_:'#020617'});
  L.hop(-3.2,.18,4.9,3.2,3.0,5.08,'#1e293b');bien(L,-3.0,.45,4.88,3.0,2.75,uv(0,0,1500,620),1);
  L.hop(-4.0,0,1.4,4.0,.20,5.2,'#0f172a',0,{b:1});for(const x of[-2.6,2.6])L.ong([x,0,2.8],[x,.25,2.8],.14,.14,'#38bdf8',6,14);}};

KHO.phong_livestream_3d={ten:'Phòng Livestream / Creator',kenh:'hien_dai',buoi:['nha'],den:[0,2.8,2.0],sang:1.8,troi:0,thu:['nam',-.15,2.9,0],cam:{y:1.38,z:-1.0,hor:950},quang:[[-1.4,1.6,3.8,1.4,'236,72,153',.5],[1.4,1.6,3.8,1.4,'56,189,248',.5]],hat:['bui'],
 anh(g){o_(g,0,0,1000,320,'#2e1065');cu(g,'LIVE STUDIO',500,160,126,'#f472b6');},
 dung(L){phongHop(L,{x:2.6,z:4.5,t:'#1e1b4b',s:'#0f172a',sm:.3,tr_:'#09090b'});
  bien(L,-1.5,1.8,4.38,1.5,2.55,uv(0,0,1000,320),1);
  L.hop(-1.3,0,2.7,1.3,.74,3.35,'#312e81',0,{b:1});L.hop(-1.35,.74,2.65,1.35,.79,3.4,'#4c1d95',0,{b:1});
  L.ong([-.8,.79,3.0],[-.8,1.35,3.0],.02,.02,'#e2e8f0',0,8);L.tien(-.8,1.38,3.0,[[.16,0],[.14,.04],[.16,.06]],'#fdf2f8',6,{n:20});
  L.hop(1.65,0,3.6,2.4,2.2,4.2,'#1e293b',0,{b:1});for(let r=0;r<3;r++)L.hop(1.75,.55+r*.58,3.55,2.3,.6+r*.58,4.15,['#ec4899','#38bdf8','#facc15'][r],6);}};

KHO.thu_vien_co_dien={ten:'Thư viện tri thức',kenh:'hien_dai',buoi:['nhaSang','nha'],den:[0,3.0,2.4],sang:1.4,troi:1,nui:0,thu:['nam',-.3,2.95,.2],cam:{y:1.4,z:-1.1,hor:950},hat:['bui'],
 dung(L){phongHop(L,{x:3.2,z:5.0,t:'#4a3326',s:'#6b4a34',sm:2,tr_:'#33221a'});
  for(const x of[-2.5,-0.9,0.7,2.3]){L.hop(x-.55,0,4.55,x+.55,2.6,4.92,'#3b2416',3,{b:1});
   for(let r=0;r<4;r++)for(let k=0;k<5;k++)L.hop(x-.48+k*.2,.28+r*.58,4.52,x-.32+k*.2,.68+r*.58,4.85,['#b91c1c','#1d4ed8','#15803d','#ca8a04','#6d28d9'][(k+r)%5],0);}
  L.hop(-1.2,0,2.4,1.2,.72,3.15,'#5c3a24',3,{b:1});L.hop(-1.3,.72,2.32,1.3,.78,3.22,'#854d0e',3,{b:1});
  for(const x of[-1.6,1.6]){L.ong([x,3.05,2.6],[x,2.5,2.6],.012,.012,'#facc15',0,6);L.mem(x,2.4,2.6,.18,.12,.18,'#fde68a',6,1);}}};

KHO.cong_vien_anh_dao={ten:'Công viên hoa anh đào',kenh:'hien_dai',buoi:['sang','chieu','dem'],ngoaiTroi:1,troi:1,lang:1,nui:1,thu:['nam',0,2.9,.15],cam:{y:1.4,z:-1.3,hor:940},hat:{sang:['canh'],chieu:['canh'],dem:['dom']},
 dung(L){datNen(L,'#6da358',12,-2,14);L.hop(-1.1,0,-2,1.1,.03,14,'#d6cfc2',.3);
  for(const x of[-2.2,2.2])for(const z of[3.6,6.4]){L.ong([x,0,z],[x,2.1,z],.18,.11,'#5c4033',0,10);L.mem(x,2.6,z,1.25,.85,1.25,'#fbcfe8',0,1.0);L.mem(x+.4,2.3,z-.2,.75,.55,.75,'#f9a8d4',0,.9);}
  L.hop(-1.9,0,2.8,-1.35,.42,3.9,'#92400e',3,{b:1});L.hop(-1.92,.42,2.8,-1.84,.88,3.9,'#78350f',3);
  thamCo(L,-6,6,0,10,2400,{tranh:(x)=>x>-1.1&&x<1.1,hoa:.06});}};

// ---- 8 cảnh 3D mở rộng đa lĩnh vực (tổng 39 cảnh WebGL2) ----
KHO.truong_quay_tin_tuc={ten:'Trường quay Tin tức / Bản tin',kenh:'hien_dai',buoi:['nha'],den:[0,3.2,2.0],sang:1.9,troi:0,thu:['nam',0,2.35,0],cam:{y:1.4,z:-1.25,hor:940},quang:[[-1.7,2.8,3.5,1.6,'56,189,248',.45],[1.7,2.8,3.5,1.6,'239,68,68',.4]],hat:['bui'],
 anh(g){o_(g,0,0,1400,520,'#0f172a');o_(g,0,0,1400,140,'#dc2626');cu(g,'BREAKING NEWS',700,70,84,'#fff');cu(g,'BẢN TIN CÔNG NGHỆ 24H',700,320,66,'#38bdf8');},
 dung(L){phongHop(L,{x:3.4,z:5.0,t:'#0f2557',s:'#0b1936',sm:.3,tr_:'#020617'});
  bien(L,-2.4,1.25,4.9,2.4,2.75,uv(0,0,1400,520),1);
  L.hop(-1.6,0,2.8,1.6,.82,3.45,'#f8fafc',0,{b:1});L.hop(-1.5,.68,2.78,1.5,.76,2.8,'#2563eb',6);}};

KHO.can_ho_penthouse_3d={ten:'Căn hộ Penthouse sang trọng',kenh:'hien_dai',buoi:['dem','chieu'],den:[0,3.0,2.2],sang:{dem:1.5,chieu:1.0},troi:1,nui:0,thu:['nam',-.4,2.6,.18],cam:{y:1.4,z:-1.2,hor:930},hat:{dem:['bui'],chieu:['bui']},
 dung(L,b){const d=b==='dem';phongHop(L,{x:3.2,z:5.2,t:d?'#1e293b':'#f1f5f9',s:d?'#334155':'#d6d3d1',sm:.3,c:[-2.6,.6,2.6,2.7]});
  for(let i=-3;i<=3;i++){const h=2.4+((i*5+9)%4)*.9;L.hop(i*1.3-.55,-1,9.0,i*1.3+.55,h,10.5,d?'#0f172a':'#64748b',0);}
  L.hop(-1.8,0,3.5,1.8,.48,4.3,'#f8fafc',0,{b:1});L.hop(-1.8,.48,4.15,1.8,.92,4.35,'#e2e8f0',0,{b:1});
  L.hop(-.9,0,2.4,.9,.34,3.0,'#92400e',3,{b:1});chauCay(L,-2.4,4.2,1.25);chauCay(L,2.4,4.2,1.25);}};

KHO.showroom_cong_nghe={ten:'Showroom Sản phẩm Công nghệ',kenh:'hien_dai',buoi:['nhaSang'],den:[0,3.4,2.2],sang:1.8,troi:0,thu:['nam',-.7,2.4,.22],cam:{y:1.4,z:-1.25,hor:940},quang:[[0,2.8,3.6,2.2,'226,232,240',.45]],hat:['bui'],
 anh(g){o_(g,0,0,1200,320,'#0f172a');cu(g,'TECH FLAGSHIP',600,160,104,'#f8fafc');},
 dung(L){phongHop(L,{x:3.5,z:5.2,t:'#f8fafc',s:'#e2e8f0',sm:.3,tr_:'#ffffff'});
  bien(L,-1.8,1.8,5.08,1.8,2.65,uv(0,0,1200,320),1);
  for(const x of[-1.2,1.2]){L.hop(x-.55,0,3.3,x+.55,.85,3.9,'#cbd5e1',0,{b:1});L.hop(x-.4,.85,3.4,x+.4,.92,3.8,'#38bdf8',6);}}};

KHO.rung_thong_da_lat={ten:'Rừng thông Đà Lạt sương mù',kenh:'hien_dai',buoi:['sang','chieu','dem'],ngoaiTroi:1,troi:1,nui:1,thu:['nam',0,2.6,.1],cam:{y:1.42,z:-1.3,hor:940},hat:{sang:['suong','bui'],chieu:['bui'],dem:['dom','suong']},
 dung(L){datNen(L,'#4d7c43',12,-2,15);L.hop(-.9,0,-2,.9,.03,14,'#a87f5a',.3);
  for(const[x,z,h]of[[-2.3,3.8,3.4],[-1.5,5.6,4.0],[1.9,4.2,3.6],[2.8,6.0,4.2],[-3.2,7.2,4.4],[.8,7.8,4.0]]){
   L.ong([x,0,z],[x,h,z],.16,.08,'#5c3a21',0,8);
   L.tien(x,h*.38,z,[[1.1,0],[.65,.9],[.85,.9],[.45,1.8],[.6,1.8],[0,2.9]],'#14532d',0,{n:14});}}};

KHO.phong_gym_3d={ten:'Phòng Gym & Fitness hiện đại',kenh:'hien_dai',buoi:['nha'],den:[0,3.2,2.0],sang:1.7,troi:0,thu:['nam',-.4,2.4,.15],cam:{y:1.4,z:-1.2,hor:940},quang:[[-1.6,2.8,3.5,1.4,'250,204,21',.35],[1.6,2.8,3.5,1.4,'56,189,248',.35]],hat:['bui'],
 anh(g){o_(g,0,0,1200,320,'#111827');cu(g,'FITNESS CLUB',600,160,112,'#facc15');},
 dung(L){phongHop(L,{x:3.2,z:5.0,t:'#1f2937',s:'#374151',sm:.3,tr_:'#111827'});
  bien(L,-1.7,1.85,4.9,1.7,2.65,uv(0,0,1200,320),1);
  L.hop(.4,0,3.2,1.6,.5,4.1,'#111827',0,{b:1});L.ong([.2,.82,3.55],[1.8,.82,3.55],.03,.03,'#e2e8f0',0,10);
  for(const x of[.28,1.72])L.ong([x-.05,.82,3.55],[x+.05,.82,3.55],.24,.24,'#dc2626',0,14);}};

KHO.nha_hang_nhat={ten:'Nhà hàng Việt ấm cúng',kenh:'hien_dai',buoi:['nha'],den:[0,2.7,2.3],sang:1.7,troi:0,thu:['nam',-.25,2.4,.2],cam:{y:1.38,z:-1.15,hor:950},hat:['bui'],
 anh(g){o_(g,0,0,900,360,'#7f1d1d');cu(g,'ẨM THỰC VIỆT',450,180,90,'#fde68a');},
 dung(L){phongHop(L,{x:3.0,z:4.8,t:'#e7d7bf',s:'#6b4a30',sm:2,tr_:'#3b2616'});
  bien(L,-1.2,1.7,4.7,1.2,2.5,uv(0,0,900,360),1);
  L.hop(-2.2,0,3.4,2.2,.82,4.15,'#b45309',3,{b:1});
  for(const x of[-1.2,0,1.2]){L.ong([x,2.95,2.5],[x,2.45,2.5],.01,.01,'#222',0,6);L.mem(x,2.3,2.5,.16,.24,.16,'#fde68a',6,1);}}};
KHO.nha_hang_viet=KHO.nha_hang_nhat;

KHO.dai_lo_tuong_lai={ten:'Đại lộ Tương lai Cyberpunk',kenh:'hien_dai',buoi:['dem'],ngoaiTroi:1,troi:1,nui:0,thu:['nam',0,2.55,.1],cam:{y:1.42,z:-1.3,hor:930},quang:[[-1.8,1.8,4.6,1.6,'56,189,248',.55],[1.8,1.8,4.6,1.6,'236,72,153',.55]],hat:['bui'],
 dung(L){datNen(L,'#0f172a',10,-2,14);L.hop(-.8,0,-2,.8,.03,14,'#1e293b',.3);
  for(const x of[-1.1,1.1])L.hop(x-.04,.03,-2,x+.04,.06,14,x<0?'#38bdf8':'#ec4899',6);
  for(let i=-3;i<=3;i++)if(i!==0){const x=i*1.9,h=3.2+(Math.abs(i)*1.1);L.hop(x-.65,0,5.2+Math.abs(i)*.8,x+.65,h,7.0+Math.abs(i)*.8,'#090d1a',0);
   L.hop(x-.7,h*.6,5.15+Math.abs(i)*.8,x+.7,h*.66,5.2+Math.abs(i)*.8,i<0?'#38bdf8':'#ec4899',6);}}};

KHO.phong_hop_vip_3d={ten:'Phòng họp Hội đồng VIP',kenh:'hien_dai',buoi:['nhaSang'],den:[0,3.1,2.2],sang:1.6,troi:1,nui:0,thu:['nam',-.55,2.35,.22],cam:{y:1.4,z:-1.2,hor:940},hat:['bui'],
 anh(g){o_(g,0,0,1200,480,'#0f172a');cu(g,'CHIẾN LƯỢC 2026',600,150,88,'#f8fafc');for(let i=0;i<5;i++){const h=80+i*46;o_(g,240+i*156,430-h,96,h,'#22c55e');}},
 dung(L){phongHop(L,{x:3.4,z:5.2,t:'#e2e8f0',s:'#475569',sm:.3,c:[-2.7,.8,-1.8,2.5],tr_:'#f8fafc'});
  bien(L,-1.5,1.25,5.08,2.1,2.6,uv(0,0,1200,480),1);
  L.hop(-1.3,0,2.9,2.1,.7,3.9,'#78350f',3,{b:1});L.hop(-1.4,.7,2.8,2.2,.76,4.0,'#92400e',3,{b:1});chauCay(L,2.6,4.4,1.3);}};
})();
