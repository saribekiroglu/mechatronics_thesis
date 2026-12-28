%% GES: yaw PID ve model destekli rota duzeltmesi
% Bagimsiz temel MATLAB scripti. Fiziksel kayma modeli/olcum sonucu degildir.
% Yaw tek basina yanal konumu gozleyemez. Dort durum bu siniri gosterir.
clearvars; close all; clc;
set(groot,'defaultAxesColor','w','defaultAxesXColor','k','defaultAxesYColor','k', ...
    'defaultTextColor','k','defaultLegendColor','w','defaultLegendTextColor','k');
outDir=fullfile(fileparts(mfilename('fullpath')),'sonuclar');
if ~exist(outDir,'dir'), mkdir(outDir); end
cfg=jsondecode(fileread(fullfile(fileparts(mfilename('fullpath')),'kilitli_sabitler.json')));
theta=cfg.locked.theta_nom_deg; v=cfg.locked.v_m_s; B=cfg.locked.B_m; Rmin=cfg.locked.R_turn_m;
dt=0.01; t=(0:dt:120)'; nt=numel(t);
% EK BENZETIM KABULLERI: deneyden tanilanmis degildir.
alpha=0.08; alphaHat=0.08; tauYaw=0.25;
slipY=0.010*sind(theta)/sind(15); % 15 derecede 10 mm/s varsayimi
Kp=2.0; Ki=0.45; Kd=0.08;
Ky=1.2; Kiy=0.04; Kdy=0.35;
uMax=v/Rmin; psiMax=25*pi/180;
names={'Kontrol yok','Yalniz IMU yaw PID', ...
    'Yaw PID + ideal kayma modeli','Yaw PID + yuzde 10 model hatasi'};
y=zeros(nt,4); yHat=y; psi=y; psiRef=y; yawRate=y; u=y; x=y;
vl=y; vr=y;
for c=1:4
    intPsi=0; intY=0;
    if c==3, slipHat=slipY; elseif c==4, slipHat=0.90*slipY; else, slipHat=0; end
    for k=1:nt-1
        measuredYaw=psi(k,c); % IMUPLUS: goreli yaw; bu deneyde bias=0
        measuredYawRate=yawRate(k,c);
        vEff=v*(1-alpha); vHat=v*(1-alphaHat);
        yHatDot=vHat*sin(measuredYaw)+slipHat;
        if c>=3
            % Gercek y kontrolcuye verilmez. Yalniz modelden uretilen yHat kullanilir.
            intY=min(max(intY+yHat(k,c)*dt,-0.5),0.5);
            feedforward=-asin(min(max(slipHat/vHat,-0.9),0.9));
            ref=feedforward-Ky*yHat(k,c)-Kiy*intY-Kdy*yHatDot;
            ref=min(max(ref,-psiMax),psiMax);
        else
            ref=0;
        end
        psiRef(k,c)=ref;
        error=atan2(sin(ref-measuredYaw),cos(ref-measuredYaw));
        if c==1
            cmd=0;
        else
            unsat=Kp*error+Ki*intPsi-Kd*measuredYawRate;
            cmd=min(max(unsat,-uMax),uMax);
            % Kosullu integral: cikis doyumunu buyuten integral birikmez.
            if abs(unsat)<=uMax || error*(unsat-cmd)<0
                intPsi=min(max(intPsi+error*dt,-0.4),0.4);
            end
        end
        u(k,c)=cmd;
        % Teker/palet hizlarinin ikisi de >=0: geri ve pivot yok.
        vl(k,c)=v-B*cmd/2; vr(k,c)=v+B*cmd/2;
        dYaw=0.015*double(t(k)>=20 && t(k)<40); % ek yon bozucusu rad/s
        yawRate(k+1,c)=yawRate(k,c)+dt*(cmd+dYaw-yawRate(k,c))/tauYaw;
        psi(k+1,c)=psi(k,c)+dt*yawRate(k,c);
        y(k+1,c)=y(k,c)+dt*(vEff*sin(psi(k,c))+slipY);
        x(k+1,c)=x(k,c)+dt*vEff*cos(psi(k,c));
        yHat(k+1,c)=yHat(k,c)+dt*yHatDot;
    end
    psiRef(end,c)=psiRef(end-1,c); u(end,c)=u(end-1,c);
    vl(end,c)=vl(end-1,c); vr(end,c)=vr(end-1,c);
end
ePsi=atan2(sin(psiRef-psi),cos(psiRef-psi))*180/pi;
assert(all(vl(:)>=0) && all(vr(:)>=0),'Geri manevra olustu.');
assert(max(abs(u(:)))<=uMax+eps,'R min siniri asildi.');
assert(abs(y(end,3))<0.01 && abs(ePsi(end,3))<0.5,'Ideal model PID oturmadi.');
assert(abs(y(end,2))>0.5,'Yaw-only kontrolun gozlenebilirlik siniri gosterilmeli.');
assert(abs(y(end,4)-yHat(end,4))>0.10,'Model hatasi gorunur olmali.');
f=figure('Color','w','Position',[80 70 1150 750]);
if isprop(f,'Theme'), f.Theme='light'; end
subplot(2,2,1); plot(t,ePsi,'LineWidth',1.5); grid on;
xlabel('Zaman (s)'); ylabel('Yaw takip hatasi (derece)'); title('Hata = referans yaw - IMU yaw');
legend(names,'Location','best');
subplot(2,2,2); plot(t,y*1000,'LineWidth',1.5); grid on;
xlabel('Zaman (s)'); ylabel('Gercek yanal hata (mm)'); title('Benzetim gercegi; kontrolcuye dogrudan verilmez');
subplot(2,2,3); plot(x,y,'LineWidth',1.5); hold on; yline(0,':k'); grid on;
xlabel('Serit boyunca x (m)'); ylabel('Yanal y (m)'); title('120 saniyelik ornek serit; panel boyu kabul edilmez');
subplot(2,2,4); plot(t,[yHat(:,3),y(:,3),yHat(:,4),y(:,4)]*1000,'LineWidth',1.5); grid on;
xlabel('Zaman (s)'); ylabel('Yanal konum (mm)'); title('Model hatasi varsa tahmin gercekle ayni degil');
legend('Ideal: tahmin','Ideal: gercek','Hatali model: tahmin','Hatali model: gercek','Location','best');
exportgraphics(f,fullfile(outDir,'02_imu_pid_kayma.png'),'Resolution',180);
exportgraphics(f,fullfile(outDir,'02_imu_pid_kayma.pdf'),'ContentType','vector');
summary=table(names',y(end,:)'*1000,yHat(end,:)'*1000,ePsi(end,:)', ...
    'VariableNames',{'Durum','Gercek_y_mm','Tahmin_y_mm','Yaw_hatasi_deg'});
disp(summary); writetable(summary,fullfile(outDir,'02_pid_ozet.csv'));
data=table(t,y(:,2),y(:,3),y(:,4),yHat(:,4),ePsi(:,3), ...
    'VariableNames',{'t_s','yaw_only_y_m','ideal_y_m','mismatch_y_m','mismatch_est_y_m','ideal_yaw_error_deg'});
writetable(data,fullfile(outDir,'02_pid_zaman_serisi.csv'));
fprintf('IMUPLUS mutlak baslik veya yanal konum olcmez.\n');
fprintf('Kayma hizi %.1f mm/s ve PID kazanclari benzetim kabuludur, saha sonucu degildir.\n',1000*slipY);
fprintf('Script 2: oturma, ileri hiz ve model hatasi kontrolleri gecti.\n');
