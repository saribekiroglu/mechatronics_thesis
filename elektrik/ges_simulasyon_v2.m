function sonuc = ges_simulasyon(varargin)
% GES Panel Temizleme Robotu - izlenebilir gorev simulasyonu
%
%   ges_simulasyon                      animasyonu acar (F5 ile de calisir)
%   ges_simulasyon('HIZ', 50)           50 kat hizli oynatir
%   ges_simulasyon('HATA', 0)           kusursuz robot
%   ges_simulasyon('KAYIT', 1)          animasyonu video dosyasina da yazar
%   s = ges_simulasyon('CIZIM', 0)      cizmeden hesaplar, sonucu s'ye yazar
%
% Tarama: robot sol alt koseden burnu saga bakarak baslar, yatay satirlari alttan uste
% sulu temizler. Her satir sonunda su ve firca kapali 6 adimlik manevra yapar:
%   GERI ADIM - 45 DONUS-1 - CAPRAZ CIKIS - 45 DONUS-2 - DIK CIKIS - 90 DONUS
% Donus yonu (turnDir) her satirda ters cevrilir: sag kenarda +1 (sola), sol kenarda -1 (saga).
%
% Yon acisi seyirciye gore: 0 = saga, 90 = yukari, 180 = sola. x saga, y yukari (panel boyunca).
% DIKKAT: ges_otonom.ino hala eski dikey serit mantigindadir, bu dosyayla ayni hareketi yapmaz.
% Ek toolbox gerekmez. MATLAB R2020a veya sonrasi.

% ================================================================ AYARLAR
% --- Panel [VARSAYIM]: standart 144 hucreli modul 2278 x 1134 mm, dikey, 2 sira
A.MODUL_BOY  = 2.278;    % m, egim yonunde
A.MODUL_EN   = 1.134;    % m
A.BOSLUK     = 0.020;    % m, moduller arasi
A.SIRA       = 2;        % egim yonunde modul sayisi
A.SUTUN      = 3;        % yan yana modul sayisi
A.EGIM       = 20;       % derece
% --- Tutunma [VARSAYIM]: palet testinden sonra olculen degeri yaz
A.MU_KURU    = 0.80;
A.MU_ISLAK   = 0.60;     % OLCULMEDI. 20 derecede 0,50'nin altinda palet satir degistirirken kayar
A.KUTLE      = 12;       % kg
A.EK_KUVVET  = 16.5;     % N, hortum + kalkis + pay. Toplam gereken surtunme 0,54 eder
% --- Kusurlar: 0 = kusursuz, 1 = gercekci (hiz %5, yon 0,5 derece, baslangic 2 derece)
A.HATA       = 1;
A.TOHUM      = 1;        % baska sayi = baska rastgele robot
% --- Oynatma
A.HIZ        = 20;       % kac kat hizli
A.CIZIM      = 1;        % 0 = yalnizca hesap
A.KAYIT      = 0;        % 1 = ges_simulasyon.avi dosyasina yaz
A.ACIL_STOP  = Inf;      % sn, bu anda Acil Stop'a basilmis say (butonla da olur)
A.AKU_BITIS  = Inf;      % sn, bu anda aku 21,6V altina inmis say (butonla da olur)
A.KARE_KLASOR = '';      % doluysa kareler bu klasore png yazilir
% --- Hareket ayarlari (metre, saniye)
d = pi / 180;
A.BASLA_X    = 0.30;     % baslangicta robot merkezinin sol kenara uzakligi
A.BASLA_Y    = 0.28;     % baslangicta robot merkezinin alt kenara uzakligi
A.FIRCA_M    = 0.40;     % firca genisligi
A.BINDIRME   = 0.125;    % satirlar arasi bindirme orani (%10-15)
A.GERI_M     = 0.15;     % 1. adim, govde boyunun %30'u
A.CAPRAZ_M   = 0.09;     % 3. adim, 45 derecede alinan yol
A.USTTE_GERI = 0.09;     % ust kenar gorulunce donebilmek icin asagi cekilme
A.ROBOT_LEN_M = 0.50;  A.SW_FWD_M = 0.25;  A.SW_LAT_M = 0.20;  A.TRACK_GAP_M = 0.30;
A.V_MAX = 0.125;  A.V_RUN = 0.10;  A.V_SLOW = 0.06;
A.BEKLE = 0.3;           % adimlar arasinda durma
A.STAND = 1.0;           % yeni satira baslamadan yonu yercekiminden duzeltme
A.HEADING_FAULT = 15 * d;  A.TRIM_ANGLE = 4 * d;  A.TURN_TOL = 0.7 * d;
A.TRACK_ACCEL = 0.30;  A.YAW_KP = 2.0;  A.YAW_MAX = 0.40;
% ================================================================ AYARLAR SONU

for i = 1:2:numel(varargin)
  if i == numel(varargin) || ~isfield(A, varargin{i})
    error('Ayar bulunamadi: %s. Isimler dosyanin basindaki AYARLAR bolumundedir.', char(varargin{i}));
  end
  A.(varargin{i}) = varargin{i + 1};
end
A.DT = 0.02;
A.H = A.SIRA * A.MODUL_BOY + (A.SIRA - 1) * A.BOSLUK;
A.X = A.SUTUN * A.MODUL_EN + (A.SUTUN - 1) * A.BOSLUK;
A.SERIT_M = A.FIRCA_M * (1 - A.BINDIRME);                  % 1 satir yukselme
A.DIK_M = A.SERIT_M - A.CAPRAZ_M * sin(pi / 4);            % 5. adim: kalan yukselme
if A.GERI_M <= A.CAPRAZ_M * cos(pi / 4) + 0.07 || A.DIK_M < 0
  error('GERI_M, CAPRAZ_M cos(45) + 7 cm''den buyuk olmali; yoksa robotun kosesi yan kenardan tasar.');
end

ekran = [];
tekrar = true;
while tekrar
  tekrar = false;
  [R, P] = baslat(A);
  gunluk = zeros(200000, 8);
  n = 0;
  olaylar = {};
  sonOlay = '';
  if A.CIZIM
    ekran = ekranKur(ekran, A, P);
  end
  adim = 0;
  borc = 0;
  gecen = 0;
  sabitKare = A.KAYIT || ~isempty(A.KARE_KLASOR);
  saat = tic;
  while true
    % ---- bir karede kac adim ilerlenecek
    if A.CIZIM
      k = getappdata(ekran.fig, 'komut');
      if k.bastan
        k.bastan = false;
        setappdata(ekran.fig, 'komut', k);
        tekrar = true;
        break
      end
      if k.dur
        pause(0.05);
        if ~ishandle(ekran.fig), break, end
        saat = tic;
        continue
      end
      borc = borc + gecen * k.hiz / A.DT;
      adet = floor(borc);
      borc = borc - adet;
      if k.acil, A.ACIL_STOP = min(A.ACIL_STOP, R.now); end
      if k.aku, A.AKU_BITIS = min(A.AKU_BITIS, R.now); end
    else
      adet = 1000;
    end

    for i = 1:adet
      R = guvenlikAdimi(R, A);                     % yazilim
      P = panelAdimi(P, A, R, mod(adim, 5) == 0);  % gercek dunya
      R = sensorOku(R, P, A);
      if mod(adim, 5) == 0                         % 10 Hz kayit
        n = n + 1;
        gunluk(n, :) = [R.now, P.x, P.y, P.th, R.state, R.brushOn, R.valveOn, R.lanes];
      end
      if ~strcmp(sonOlay, R.event)
        sonOlay = R.event;
        olaylar(end + 1, :) = {R.now, durumAdi(R.state), R.event}; %#ok<AGROW>
        fprintf('%7.1f sn  %-14s %6.1f°  %s\n', R.now, durumAdi(R.state), R.theta * 180 / pi, R.event);
      end
      adim = adim + 1;
      if R.state >= 8, break, end
    end

    if A.CIZIM
      if ~ishandle(ekran.fig), break, end
      ekran = ekranCiz(ekran, A, R, P, gunluk, n);
      pause(max(0.001, 1 / 25 - toc(saat)));
      gecen = min(0.25, toc(saat));
      if sabitKare, gecen = 1 / 25; end
      saat = tic;
      if ~ishandle(ekran.fig), break, end
    end
    if R.state >= 8 || R.now > 7200, break, end
  end

  if n == 0 || gunluk(n, 5) ~= R.state             % son durumu da yaz
    n = n + 1;
    gunluk(n, :) = [R.now, P.x, P.y, P.th, R.state, 0, 0, R.lanes];
  end
  if A.CIZIM && ~tekrar && ~isempty(ekran.video)
    close(ekran.video);
    ekran.video = [];
    A.KAYIT = 0;
    fprintf('Video: %s\n', fullfile(pwd, 'ges_simulasyon.avi'));
  end

  % gorev bitti: pencere acik kalsin, "Bastan" calissin
  if A.CIZIM && ~tekrar && ishandle(ekran.fig)
    set(ekran.fig, 'Name', 'GES Robotu - gorev bitti. Bastan izle veya pencereyi kapat');
    if isempty(A.KARE_KLASOR) && nargout == 0
      while ishandle(ekran.fig)
        k = getappdata(ekran.fig, 'komut');
        if k.bastan
          k.bastan = false;
          k.acil = false;
          k.aku = false;
          setappdata(ekran.fig, 'komut', k);
          tekrar = true;
          break
        end
        pause(0.1);
      end
    end
  end
  if tekrar
    A.ACIL_STOP = Inf;
    A.AKU_BITIS = Inf;
  end
end

s.sonuc = R.event;
if R.state < 8, s.sonuc = 'Pencere kapatıldı, görev yarıda kaldı'; end
s.durum = durumAdi(R.state);
s.sure_dk = R.now / 60;
s.serit = R.lanes;
[s.firca, s.su] = oranlar(P);
s.kose_kenar_cm = P.minKose * 100;
s.kayma_sn = P.slip;
s.su_acik_dk = P.valveTime / 60;
s.gunluk = gunluk(1:n, :);   % sutunlar: sure, x, y, yon(rad), durum, firca, su, satir
s.olaylar = olaylar;
fprintf('\nSONUC: %s\n', s.sonuc);
fprintf('  Sure %.1f dk, %d satir, su %.1f dk acik kaldi\n', s.sure_dk, s.serit, s.su_acik_dk);
fprintf('  Fircalanan alan %%%.0f, suyla fircalanan %%%.0f\n', 100 * s.firca, 100 * s.su);
fprintf('  Robotun koselerinin panel kenarina en yakin oldugu an: %.1f cm (eksi = tasti)\n', s.kose_kenar_cm);
if nargout > 0, sonuc = s; end
end

% ================================================================ BASLANGIC
function [R, P] = baslat(A)
P.N = rastgele(A.TOHUM, 6000);
P.k = 6;
h = A.HATA;
% ---- gercek dunya
k = 1 + h * 0.05 * P.N(1);                % motor hizi beklenenden farkli
P.kL = k * (1 + h * 0.01 * P.N(2));       % iki motor da birbirinden farkli
P.kR = k * (1 + h * 0.01 * P.N(3));
P.sysErr = h * 0.5 * P.N(4) * pi / 180;   % yon sensoru biraz egri takili
P.x = A.BASLA_X;                          % sol alt kose, burnu saga
P.y = A.BASLA_Y;
P.th = h * 2 * P.N(5) * pi / 180;         % yon acisi: 0 = saga, 90 derece = yukari
P.w = 0;
P.r = 0.02;                               % harita karesi, m
P.nx = ceil(A.X / P.r);
P.ny = ceil(A.H / P.r);
P.firca = false(P.ny, P.nx);
P.su = false(P.ny, P.nx);
P.topWet = -ones(1, P.nx);                % her sutunda islak bolgenin ust siniri (su asagi akar)
P.muL = A.MU_KURU;
P.muR = A.MU_KURU;
P.minKose = 9;
P.slip = 0;
P.valveTime = 0;
P.kayiyor = false;
% ---- yazilim
R.now = 0;  R.state = 1;  R.stateT = 0;  R.moved = 0;  R.lanes = 1;
R.event = 'Satır 1: sağa doğru sulu temizlik';
R.heading = 0;           % bu satirin yonu: 0 = saga, pi = sola
R.turnDir = 1;           % +1 = sola (saat yonunun tersi), -1 = saga. Her satirda isaret degistirir
R.laneLen = A.X - A.BASLA_X - A.SW_FWD_M;   % ilk satir icin tahmin [VARSAYIM], sonra olculur
R.lastLane = false;  R.topBack = false;
R.vSet = 0;  R.thSet = 0;  R.vL = 0;  R.vR = 0;  R.pivot = false;
R.brushOn = false;  R.valveOn = false;  R.zeroing = false;
R.trimUntil = 0;  R.trimAngle = 0;  R.sideTries = 0;
R.devSince = 0;  R.liftSince = 0;
R.theta = P.th + P.sysErr;  R.headTrim = 0;
R = sensorOku(R, P, A);
end

% Her bilgisayarda ayni cikan normal dagilimli rastgele sayilar
function N = rastgele(tohum, n)
u = zeros(1, n);
t = mod(48271 * (tohum + 100), 2147483647);
for i = 1:n
  t = mod(16807 * t, 2147483647);
  u(i) = t / 2147483647;
end
N = sqrt(-2 * log(u)) .* cos(2 * pi * u([2:n, 1]));
end

% ================================================================ GERCEK DUNYA
function P = panelAdimi(P, A, R, damga)
dt = A.DT;
b = A.EGIM * pi / 180;
a1 = R.vL * P.kL;
a2 = R.vR * P.kR;
v = (a1 + a2) / 2;
w = (a2 - a1) / A.TRACK_GAP_M / 1.6;      % paletli donuste yana surtunme payi [VARSAYIM]
if damga
  P.muL = tutunma(P, A, 0.15);
  P.muR = tutunma(P, A, -0.15);
end
m = (P.muL + P.muR) / 2;
P.kayiyor = false;
if abs(v) > 0.002                         % yokus + yana kayma + ek kuvvet: yeterince tutunuyor mu?
  boyuna = sign(v) * sin(b) * sin(P.th) + 0.03 * cos(b) + A.EK_KUVVET / (A.KUTLE * 9.81);
  yanal = sin(b) * cos(P.th);
  need = sqrt(boyuna ^ 2 + yanal ^ 2) / cos(b);
  if m < need
    v = 0;
    P.kayiyor = true;
    P.slip = P.slip + dt;
  end
end
if m < tan(b)
  P.y = P.y - 0.03 * dt;                  % hic tutunamiyor, asagi kayiyor
end
P.x = P.x + v * cos(P.th) * dt;
P.y = P.y + v * sin(P.th) * dt;
P.th = P.th + w * dt;
P.w = w;
P.k = P.k + 3;                            % siradaki olcum gurultusu
if P.k > 5990, P.k = 6; end
if R.valveOn, P.valveTime = P.valveTime + dt; end
if damga
  if R.brushOn
    l = -0.195:0.01:0.2;
    for f = [0.245 0.235]
      [px, py] = nokta(P, f, l);
      i = floor(px / P.r) + 1;
      j = floor(py / P.r) + 1;
      ok = i >= 1 & i <= P.nx & j >= 1 & j <= P.ny;
      q = j(ok) + (i(ok) - 1) * P.ny;
      P.firca(q) = true;
      if R.valveOn
        P.su(q) = true;
        P.topWet(i(ok)) = max(P.topWet(i(ok)), py(ok));
      end
    end
  end
  f = [0.245 0.245 -0.15 -0.15 -0.20 -0.20];            % firca uclari, palet arkasi, govde arkasi
  l = [-0.20 0.20 -0.175 0.175 -0.115 0.115];
  [px, py] = nokta(P, f, l);
  P.minKose = min([P.minKose, px, A.X - px, py, A.H - py]);
end
end

% Bir paletin altindaki ortalama surtunme: kuru ve islak bolgelere gore
function m = tutunma(P, A, l)
[F, L] = meshgrid([-0.14 0 0.14], l + [-0.02 0 0.02]);
[px, py] = nokta(P, F, L);
i = floor(px / P.r) + 1;
ok = i >= 1 & i <= P.nx;
if ~any(ok(:))
  m = A.MU_KURU;
  return
end
iok = i(ok);
islak = P.topWet(iok(:)) >= reshape(py(ok), 1, []);
m = A.MU_KURU + (A.MU_ISLAK - A.MU_KURU) * mean(islak);
end

function R = sensorOku(R, P, A)
[lx, ly] = nokta(P, A.SW_FWD_M, A.SW_LAT_M);
[rx, ry] = nokta(P, A.SW_FWD_M, -A.SW_LAT_M);
[bx, by] = nokta(P, -A.ROBOT_LEN_M / 2, 0);
R.edgeL = lx < 0 || lx > A.X || ly < 0 || ly > A.H;
R.edgeR = rx < 0 || rx > A.X || ry < 0 || ry > A.H;
R.rear = bx < 0 || bx > A.X || by < 0 || by > A.H ...
  || mod(bx, A.MODUL_EN + A.BOSLUK) > A.MODUL_EN || mod(by, A.MODUL_BOY + A.BOSLUK) > A.MODUL_BOY;
% BNO055: jiroskop hizli degisimi, yercekimi mutlak yonu verir
g = 9.81 * sin(A.EGIM * pi / 180);
t = P.th + P.sysErr;
left = -g * cos(t) + A.HATA * 0.0255 * P.N(P.k);
fwd = -g * sin(t) + A.HATA * 0.0255 * P.N(P.k + 1);
rate = P.w + A.HATA * 0.002 * P.N(P.k + 2);
th = R.theta + rate * A.DT;
if sqrt(left ^ 2 + fwd ^ 2) > 0.8
  e = atan2(-fwd, -left) - R.headTrim - th;
  e = atan2(sin(e), cos(e));
  if R.zeroing, tau = 0.3; else, tau = 5; end
  th = th + e * min(1, A.DT / tau);
end
R.theta = th;
end

% Robot uzerindeki nokta (f ileri, l sola) panelin neresinde?
function [px, py] = nokta(P, f, l)
px = P.x + f * cos(P.th) - l * sin(P.th);
py = P.y + f * sin(P.th) + l * cos(P.th);
end

% ================================================================ YAZILIM: DURUM MAKINESI
% 1 TEMIZLIK   2 BACKUP   3 TURN_45_A   4 CLIMB_DIAG   5 TURN_45_B   6 CLIMB_UP   7 TURN_90   8 BITTI   9 HATA
function R = guvenlikAdimi(R, A)
R.now = R.now + A.DT;
if R.now >= A.ACIL_STOP                   % K1 birakir, butun cikislar aninda kesilir
  R = allOff(R);
  R = enter(R, 9, 'DURDU: Acil Stop. Kendiliğinden devam etmez');
  return
end
R = missionStep(R, A);
if R.state < 8, R = driveStep(R, A); else, R = allOff(R); end
end

function [held, since] = heldFor(cond, since, now, dur)
if ~cond, since = now; end
held = cond && now - since >= dur - 1e-9;
end

function v = approach(v, target, step)
if v < target, v = min(v + step, target); else, v = max(v - step, target); end
end

function R = allOff(R)
R = hardStop(R);
R.brushOn = false;  R.valveOn = false;  R.zeroing = false;
end

function R = hardStop(R)
R.vSet = 0;  R.vL = 0;  R.vR = 0;  R.pivot = false;
end

function R = enter(R, st, event)
R.state = st;  R.stateT = R.now;  R.moved = 0;  R.trimUntil = R.now;  R.sideTries = 0;
R.event = event;
end

function R = fault(R, reason)
R = allOff(R);
R = enter(R, 9, reason);
end

% Istenen hiz ve yonu iki palete dagitir
function R = driveStep(R, A)
v = R.vSet;
df = 0;
if R.vSet ~= 0 || R.pivot
  w = max(-A.YAW_MAX, min(A.YAW_MAX, A.YAW_KP * (R.thSet - R.theta)));
  df = w * A.TRACK_GAP_M / 2;
  room = A.V_MAX - abs(df);
  v = max(-room, min(room, v));
end
R.vL = approach(R.vL, v - df, A.TRACK_ACCEL * A.DT);
R.vR = approach(R.vR, v + df, A.TRACK_ACCEL * A.DT);
R.moved = R.moved + abs(R.vL + R.vR) / 2 * A.DT;
end

% Verilen yonde, verilen mesafe kadar git (v eksi ise geri)
function [R, bitti] = moveBy(R, v, mesafe, yon)
R.vSet = v;
R.thSet = yon;
bitti = R.moved >= mesafe;
if bitti, R = hardStop(R); end
end

% Oldugu yerde verilen yone don
function [R, bitti] = turnTo(R, A, yon)
R.vSet = 0;
R.pivot = true;
R.thSet = yon;
bitti = abs(R.theta - yon) < A.TURN_TOL;
if bitti, R = hardStop(R); end
end

function ad = yonAdi(R)
if R.turnDir > 0, ad = 'sola'; else, ad = 'sağa'; end
end

% ---- 1: yatay satiri sulu temizle, kenarda dur
function R = stepClean(R, A)
R.brushOn = true;
R.valveOn = true;
l = R.edgeL;
r = R.edgeR;
R.vSet = A.V_RUN;
R.thSet = R.heading;
if R.trimUntil > R.now, R.thSet = R.heading + R.trimAngle; end
if ~l && ~r, return, end
if (l && r) || R.moved > R.laneLen - 0.30            % satir sonu: sag veya sol kenar
  R = allOff(R);
  R.laneLen = R.moved;
  if R.lastLane
    R = enter(R, 8, 'Görev tamamlandı: en üst satır bitti');
  else
    R = enter(R, 2, sprintf('Satır %d bitti: su ve fırça kapandı, geri adım', R.lanes));
  end
elseif R.trimUntil <= R.now                          % alt veya ust kenara kaymis: 4 derece iceri yonel
  if r, sg = 1; else, sg = -1; end
  R.trimAngle = sg * A.TRIM_ANGLE;
  R.trimUntil = R.now + 6;
  R.sideTries = R.sideTries + 1;
  lim = 3 * pi / 180;                                % yon sensorunun montaj hatasini ogren
  R.headTrim = max(-lim, min(lim, R.headTrim + sg * pi / 180));
  R.event = 'Yan kenar: içeri yöneliyor';
  if R.sideTries > 5, R = fault(R, 'HATA: yan kenardan uzaklaşamıyor'); end
end
end

% ---- 2..7: satir degistirme manevrasi (su ve firca kapali)
function R = stepManeuver(R, A)
R.brushOn = false;
R.valveOn = false;
d45 = R.heading + R.turnDir * pi / 4;                % sag kenarda 45, sol kenarda 135 derece
up = pi / 2;                                         % tam dik yukari
if R.now - R.stateT < A.BEKLE                        % adimlar arasinda kisa durus
  R.vSet = 0;
  return
end
kenar = R.edgeL || R.edgeR;
if kenar && R.state >= 3 && R.state <= 5             % kalan yer 1 satir etmiyor
  R = allOff(R);
  R = enter(R, 8, 'Görev tamamlandı: üst kenara ulaşıldı');
  return
end
switch R.state
  case 2                                             % BACKUP
    [R, bitti] = moveBy(R, -A.V_SLOW, A.GERI_M, R.heading);
    if bitti, R = enter(R, 3, sprintf('45° %s dönüyor (1.)', yonAdi(R))); end
  case 3                                             % TURN_45_A
    [R, bitti] = turnTo(R, A, d45);
    if bitti, R = enter(R, 4, 'Kısa çapraz çıkış'); end
  case 4                                             % CLIMB_DIAG
    [R, bitti] = moveBy(R, A.V_SLOW, A.CAPRAZ_M, d45);
    if bitti, R = enter(R, 5, sprintf('45° %s dönüyor (2.)', yonAdi(R))); end
  case 5                                             % TURN_45_B
    [R, bitti] = turnTo(R, A, up);
    if bitti, R = enter(R, 6, 'Kısa dik çıkış'); end
  case 6                                             % CLIMB_UP
    if R.topBack                                     % ust kenar goruldu: donecek kadar asagi cekil
      [R, bitti] = moveBy(R, -A.V_SLOW, A.USTTE_GERI, up);
    else
      [R, bitti] = moveBy(R, A.V_SLOW, A.DIK_M, up);
      if kenar
        R = hardStop(R);
        R = enter(R, 6, 'Üst kenar görüldü: son satır');
        R.topBack = true;
        R.lastLane = true;
        return
      end
    end
    if bitti
      R.topBack = false;
      R = enter(R, 7, sprintf('90° %s dönüyor, yeni satıra oturuyor', yonAdi(R)));
    end
  case 7                                             % TURN_90
    if kenar && ~R.lastLane                          % kose ust kenara degdi: dik konuma don, biraz in
      [R, ~] = turnTo(R, A, up);
      R.topBack = true;
      R.lastLane = true;
      return
    end
    if R.topBack
      [R, bitti] = turnTo(R, A, up);
      if bitti, R = enter(R, 6, 'Üst kenar görüldü: son satır'); end
      return
    end
    if ~R.zeroing
      [R, bitti] = turnTo(R, A, pi - R.heading);
      if bitti
        R.zeroing = true;                            % dur, yonu yercekiminden duzelt
        R.stateT = R.now;
      end
    else
      R.vSet = 0;
      if R.now - R.stateT >= A.STAND
        R.zeroing = false;
        R.heading = pi - R.heading;                  % ters yone bakiyor
        R.turnDir = -R.turnDir;                      % bir sonraki donus ters yone
        R.lanes = R.lanes + 1;
        if R.heading == 0, yon = 'sağa'; else, yon = 'sola'; end
        R = enter(R, 1, sprintf('Satır %d: %s doğru sulu temizlik', R.lanes, yon));
      end
    end
end
end

function R = missionStep(R, A)
limits = [R.laneLen / A.V_RUN * 1.3 + 20, 15, 20, 15, 20, 20, 30];
if R.now - R.stateT > limits(R.state)
  R = fault(R, 'HATA: süre aşıldı (palet kayıyor veya sensör görmüyor)');
  return
end
[held, R.liftSince] = heldFor(R.edgeL && R.edgeR && R.rear && R.moved < R.laneLen - 0.5, R.liftSince, R.now, 0.3);
if held
  R = fault(R, 'HATA: üç kenar sensörü de açık (robot kaldırıldı)');
  return
end
[held, R.devSince] = heldFor(R.vSet ~= 0 && abs(R.theta - R.thSet) > A.HEADING_FAULT, R.devSince, R.now, 0.7);
if held
  R = fault(R, 'HATA: yön 15° saptı (palet kayıyor)');
  return
end
if R.now >= A.AKU_BITIS
  R = allOff(R);
  R = enter(R, 8, 'GÖREV SONU: akü 21,6V altı, olduğu yerde durdu');
  return
end
if R.state == 1, R = stepClean(R, A); else, R = stepManeuver(R, A); end
end

function ad = durumAdi(k)
adlar = {'TEMİZLİK', 'GERİ ADIM', '45° DÖNÜŞ-1', 'ÇAPRAZ ÇIKIŞ', '45° DÖNÜŞ-2', 'DİK ÇIKIŞ', '90° DÖNÜŞ', 'BİTTİ', 'HATA'};
ad = adlar{k};
end

function [firca, su] = oranlar(P)
firca = mean(P.firca(:));
su = mean(P.su(:));
end

% ================================================================ EKRAN
function E = ekranKur(E, A, P)
zemin = [0.96 0.965 0.97];
yazi = [0.10 0.13 0.16];
if isempty(E) || ~ishandle(E.fig)
  E.fig = figure('Name', 'GES Robotu - otonom gorev simulasyonu', 'NumberTitle', 'off', ...
    'Color', zemin, 'MenuBar', 'none', 'ToolBar', 'none', 'WindowStyle', 'normal', 'Units', 'pixels', 'Position', ekranYeri());
  E.video = [];
else
  clf(E.fig);
  set(E.fig, 'Name', 'GES Robotu - otonom gorev simulasyonu');
end
k = struct('dur', false, 'bastan', false, 'acil', false, 'aku', false, 'hiz', A.HIZ);
if isappdata(E.fig, 'komut')
  eski = getappdata(E.fig, 'komut');
  k.hiz = eski.hiz;
end
setappdata(E.fig, 'komut', k);

% ---- panel
E.ax = axes('Parent', E.fig, 'Units', 'normalized', 'Position', [0.05 0.07 0.55 0.86]);
hold(E.ax, 'on');
E.harita = image('Parent', E.ax, 'XData', [P.r / 2, P.nx * P.r - P.r / 2], ...
  'YData', [P.r / 2, P.ny * P.r - P.r / 2], 'CData', haritaRengi(P));
for i = 1:A.SUTUN - 1
  x0 = i * (A.MODUL_EN + A.BOSLUK) - A.BOSLUK;
  patch(E.ax, x0 + [0 1 1 0] * A.BOSLUK, [0 0 1 1] * A.H, [0.93 0.94 0.95], 'EdgeColor', 'none');
end
for i = 1:A.SIRA - 1
  y0 = i * (A.MODUL_BOY + A.BOSLUK) - A.BOSLUK;
  patch(E.ax, [0 1 1 0] * A.X, y0 + [0 0 1 1] * A.BOSLUK, [0.93 0.94 0.95], 'EdgeColor', 'none');
end
plot(E.ax, [0 A.X A.X 0 0], [0 0 A.H A.H 0], '-', 'Color', [0.45 0.50 0.55], 'LineWidth', 2);
E.izTirman = plot(E.ax, NaN, NaN, '--', 'Color', [1 0.72 0.20], 'LineWidth', 1.2);
E.izIn = plot(E.ax, NaN, NaN, '-', 'Color', [1 1 1], 'LineWidth', 1.2);
E.spray = patch(E.ax, NaN(1, 4), NaN(1, 4), [0.55 0.85 1], 'EdgeColor', 'none', 'FaceAlpha', 0.75);
E.paletL = patch(E.ax, NaN(1, 4), NaN(1, 4), [0.13 0.14 0.16], 'EdgeColor', [0.8 0.8 0.8]);
E.paletR = patch(E.ax, NaN(1, 4), NaN(1, 4), [0.13 0.14 0.16], 'EdgeColor', [0.8 0.8 0.8]);
E.govde = patch(E.ax, NaN(1, 4), NaN(1, 4), [0.92 0.45 0.12], 'EdgeColor', [0.35 0.15 0]);
E.ok = patch(E.ax, NaN(1, 3), NaN(1, 3), [1 1 1], 'EdgeColor', 'none');
E.fircaP = patch(E.ax, NaN(1, 4), NaN(1, 4), [0.75 0.78 0.80], 'EdgeColor', [0.2 0.2 0.2]);
E.sens = zeros(1, 3);
for i = 1:3
  E.sens(i) = double(plot(E.ax, NaN, NaN, 'o', 'MarkerSize', 7, 'MarkerFaceColor', [0.1 0.75 0.3], 'MarkerEdgeColor', [0 0 0]));
end
axis(E.ax, 'equal');
set(E.ax, 'XLim', [-0.25 A.X + 0.25], 'YLim', [-0.25 A.H + 0.25], 'YDir', 'normal', 'Color', zemin, ...
  'XColor', [0.35 0.38 0.42], 'YColor', [0.35 0.38 0.42], 'FontSize', 10, 'Box', 'off');
title(E.ax, strrep(sprintf('Panel %.2f x %.2f m, eğim %d°, üst kenar yukarıda', A.X, A.H, round(A.EGIM)), '.', ','), ...
  'FontSize', 11, 'FontWeight', 'normal', 'Color', yazi);
xlabel(E.ax, 'Alt kenar (m)');

% ---- sag taraf: durum, cikislar, sensorler
E.sag = axes('Parent', E.fig, 'Units', 'normalized', 'Position', [0.63 0.16 0.35 0.82], 'Visible', 'off', ...
  'XLim', [0 1], 'YLim', [0 1]);
hold(E.sag, 'on');
isler = {'su ve fırça açık', 'su kapalı, geri çekil', 'üst satıra doğru', '45° ile yukarı', 'burun tam yukarı', 'dik yukarı', 'yeni satıra hizalan'};
for i = 1:7
  y1 = 0.985 - i * 0.0557;
  E.kutu(i) = patch(E.sag, [0 1 1 0], y1 + [0 0 1 1] * 0.049, [1 1 1], 'EdgeColor', [0.80 0.83 0.86]);
  E.kutuYazi(i) = text(0.03, y1 + 0.0245, durumAdi(i), 'Parent', E.sag, 'FontSize', 11, 'FontWeight', 'bold', 'Color', yazi);
  E.kutuIs(i) = text(0.45, y1 + 0.0245, isler{i}, 'Parent', E.sag, 'FontSize', 10, 'Color', yazi);
end
E.olay = text(0, 0.560, '', 'Parent', E.sag, 'FontSize', 11, 'FontWeight', 'bold', 'Color', [0.11 0.33 0.65]);
sol = {'Görev süresi', 'Satır', 'Yön açısı', 'Fırçalanan alan', 'Suyla fırçalanan'};
for i = 1:5
  y1 = 0.560 - i * 0.047;
  text(0, y1, sol{i}, 'Parent', E.sag, 'FontSize', 10, 'Color', [0.35 0.38 0.42]);
  E.deger(i) = text(0.47, y1, '', 'Parent', E.sag, 'FontSize', 12, 'FontWeight', 'bold', 'Color', yazi);
end
lamba = {'Paletler', 'Fırça', 'Su valfi', 'Ön sol switch', 'Ön sağ switch', 'Arka sensör'};
for i = 1:6
  c = 0.53 * (i > 3);
  y1 = 0.217 - 0.045 * mod(i - 1, 3);
  E.lamba(i) = plot(E.sag, c + 0.02, y1, 'o', 'MarkerSize', 11, 'MarkerFaceColor', [0.85 0.87 0.89], 'MarkerEdgeColor', [0.4 0.4 0.4]);
  text(c + 0.065, y1, lamba{i}, 'Parent', E.sag, 'FontSize', 10, 'Color', yazi);
end
text(0, 0.264, 'Çıkışlar', 'Parent', E.sag, 'FontSize', 10, 'FontWeight', 'bold', 'Color', yazi);
text(0.53, 0.264, 'Sensörler (kırmızı: boşluk)', 'Parent', E.sag, 'FontSize', 10, 'FontWeight', 'bold', 'Color', yazi);
renkler = {[0.60 0.52 0.38], [0.24 0.45 0.62], [0.05 0.20 0.42]};
adlar = {'kirli', 'yalnız fırçalandı', 'suyla fırçalandı'};
xs = [0 0.20 0.57];
for i = 1:3
  patch(E.sag, xs(i) + [0 1 1 0] * 0.04, 0.052 + [0 0 1 1] * 0.028, renkler{i}, 'EdgeColor', [0.4 0.4 0.4]);
  text(xs(i) + 0.055, 0.066, adlar{i}, 'Parent', E.sag, 'FontSize', 10, 'Color', yazi);
end
plot(E.sag, [0 0.07], [0.012 0.012], '--', 'Color', [0.90 0.58 0.05], 'LineWidth', 1.8);
text(0.09, 0.012, 'manevra izi (kuru)', 'Parent', E.sag, 'FontSize', 10, 'Color', yazi);
text(0.45, 0.012, 'beyaz çizgi: temizlik izi', 'Parent', E.sag, 'FontSize', 10, 'Color', yazi);
set(E.sag, 'XLim', [0 1], 'YLim', [0 1], 'Visible', 'off');

% ---- dugmeler
hizlar = [1 5 10 20 50 100];
[~, sec] = min(abs(hizlar - k.hiz));
dugme = @(x, w, metin, renk, f) uicontrol('Parent', E.fig, 'Style', 'pushbutton', 'Units', 'normalized', ...
  'Position', [x 0.085 w 0.055], 'String', metin, 'FontSize', 10, 'BackgroundColor', renk, 'Callback', f);
E.bDur = dugme(0.63, 0.082, 'Duraklat', [0.90 0.92 0.94], @(o, e) komutVer(o, 'dur'));
dugme(0.717, 0.075, 'Baştan', [0.90 0.92 0.94], @(o, e) komutVer(o, 'bastan'));
uicontrol('Parent', E.fig, 'Style', 'popupmenu', 'Units', 'normalized', 'Position', [0.797 0.083 0.085 0.055], ...
  'String', {'1x', '5x', '10x', '20x', '50x', '100x'}, 'Value', sec, 'FontSize', 10, 'Callback', @(o, e) hizSec(o, hizlar));
b = dugme(0.63, 0.165, 'ACİL STOP', [0.78 0.12 0.08], @(o, e) komutVer(o, 'acil'));
set(b, 'ForegroundColor', [1 1 1], 'FontWeight', 'bold', 'Position', [0.63 0.02 0.165 0.055]);
b = dugme(0.80, 0.165, 'Akü 21,6 V altı', [0.98 0.86 0.55], @(o, e) komutVer(o, 'aku'));
set(b, 'Position', [0.80 0.02 0.165 0.055]);

E.kare = 0;
E.ayBas = 1;
if A.KAYIT && isempty(E.video)
  if exist('VideoWriter', 'class') == 8
    E.video = VideoWriter('ges_simulasyon.avi', 'Motion JPEG AVI');
    E.video.FrameRate = 25;
    set(E.fig, 'Resize', 'off');          % kare boyu degismesin
    open(E.video);
  else
    fprintf('Bu surumde VideoWriter yok, kayit yapilmayacak.\n');
  end
end
end

function p = ekranYeri()
s = get(0, 'ScreenSize');
g = min(1180, max(900, s(3) - 80));
y = min(780, max(600, s(4) - 120));
p = [max(1, (s(3) - g) / 2), max(1, (s(4) - y) / 2), g, y];
end

function komutVer(o, ad)
f = ancestor(o, 'figure');
k = getappdata(f, 'komut');
if strcmp(ad, 'dur')
  k.dur = ~k.dur;
  if k.dur, set(o, 'String', 'Devam'); else, set(o, 'String', 'Duraklat'); end
else
  k.(ad) = true;
  if strcmp(ad, 'bastan'), k.dur = false; end
end
setappdata(f, 'komut', k);
end

function hizSec(o, hizlar)
f = ancestor(o, 'figure');
k = getappdata(f, 'komut');
k.hiz = hizlar(get(o, 'Value'));
setappdata(f, 'komut', k);
end

function C = haritaRengi(P)
kirli = [0.60 0.52 0.38];
kuru = [0.24 0.45 0.62];
temiz = [0.05 0.20 0.42];
C = zeros(P.ny, P.nx, 3);
for i = 1:3
  C(:, :, i) = kirli(i) + (kuru(i) - kirli(i)) * P.firca + (temiz(i) - kuru(i)) * P.su;
end
end

function yerlestir(h, P, f, l)
[px, py] = nokta(P, f, l);
set(h, 'XData', px, 'YData', py);
end

function E = ekranCiz(E, A, R, P, G, n)
set(E.harita, 'CData', haritaRengi(P));
yerlestir(E.paletL, P, [-0.15 0.15 0.15 -0.15], [0.125 0.125 0.175 0.175]);
yerlestir(E.paletR, P, [-0.15 0.15 0.15 -0.15], [-0.175 -0.175 -0.125 -0.125]);
yerlestir(E.govde, P, [-0.20 0.19 0.19 -0.20], [-0.115 -0.115 0.115 0.115]);
yerlestir(E.ok, P, [0.13 0.02 0.02], [0 -0.06 0.06]);
yerlestir(E.fircaP, P, [0.205 0.245 0.245 0.205], [-0.20 -0.20 0.20 0.20]);
if R.brushOn, set(E.fircaP, 'FaceColor', [0.20 0.85 0.45]); else, set(E.fircaP, 'FaceColor', [0.75 0.78 0.80]); end
if R.valveOn, yerlestir(E.spray, P, [0.25 0.34 0.34 0.25], [-0.19 -0.23 0.23 0.19]);
else, set(E.spray, 'XData', NaN(1, 4), 'YData', NaN(1, 4)); end
durumlar = [R.edgeL, R.edgeR, R.rear];
f = [A.SW_FWD_M, A.SW_FWD_M, -A.ROBOT_LEN_M / 2];
l = [A.SW_LAT_M, -A.SW_LAT_M, 0];
for i = 1:3
  renk = [0.1 0.75 0.3];
  if durumlar(i), renk = [0.9 0.1 0.1]; end
  yerlestir(E.sens(i), P, f(i), l(i));
  set(E.sens(i), 'MarkerFaceColor', renk);
  set(E.lamba(3 + i), 'MarkerFaceColor', renk);
end
if n > 0
  px = G(1:n, 2);
  py = G(1:n, 3);
  c = G(1:n, 5) >= 2 & G(1:n, 5) <= 7;
  a = px;
  a(~c) = NaN;
  set(E.izTirman, 'XData', a, 'YData', py);
  px(c) = NaN;
  set(E.izIn, 'XData', px, 'YData', py);
end
for i = 1:7
  if R.state == i
    set(E.kutu(i), 'FaceColor', [0.11 0.33 0.65]);
    set([E.kutuYazi(i), E.kutuIs(i)], 'Color', [1 1 1]);
  else
    set(E.kutu(i), 'FaceColor', [1 1 1]);
    set([E.kutuYazi(i), E.kutuIs(i)], 'Color', [0.10 0.13 0.16]);
  end
end
renk = [0.11 0.33 0.65];
if R.state == 8, renk = [0.04 0.48 0.17]; elseif R.state == 9, renk = [0.70 0.15 0.12]; end
olay = R.event;
if P.kayiyor, olay = 'PALET KAYIYOR'; renk = [0.70 0.15 0.12]; end
set(E.olay, 'String', olay, 'Color', renk);
[firca, su] = oranlar(P);
set(E.deger(1), 'String', sprintf('%d dk %02d sn', floor(R.now / 60), floor(mod(R.now, 60))));
set(E.deger(2), 'String', sprintf('%d', R.lanes));
aci = round(R.theta * 1800 / pi) / 10 + 0;
yonler = {'sağa', 'sağ-yukarı', 'yukarı', 'sol-yukarı', 'sola'};
set(E.deger(3), 'String', strrep(sprintf('%.1f°  %s', aci, yonler{max(1, min(5, round(aci / 45) + 1))}), '.', ','));
set(E.deger(4), 'String', sprintf('%%%.0f', 100 * firca));
set(E.deger(5), 'String', sprintf('%%%.0f', 100 * su));
cikis = [R.vL ~= 0 || R.vR ~= 0, R.brushOn, R.valveOn];
acik = [0.95 0.65 0.10; 0.20 0.85 0.45; 0.25 0.65 0.95];
for i = 1:3
  renk = [0.85 0.87 0.89];
  if cikis(i), renk = acik(i, :); end
  set(E.lamba(i), 'MarkerFaceColor', renk);
end
drawnow;
E.kare = E.kare + 1;
if ~isempty(E.video), writeVideo(E.video, getframe(E.fig)); end
if ~isempty(A.KARE_KLASOR)
  print(E.fig, fullfile(A.KARE_KLASOR, sprintf('kare_%05d.png', E.kare)), '-dpng', '-r80');
end
end
