%% GES robotu Rev5: 10 / 12 / 12.14 / 13 / 17 kg, 0-25 derece duyarlilik
% Bagimsiz script. Yalniz temel MATLAB; ek toolbox gerekmez.
% Firca + hortum + ivme iceren cikis, uygulanacak guvenli rota degildir.
clearvars; close all; clc;
set(groot,'defaultAxesColor','w','defaultAxesXColor','k','defaultAxesYColor','k', ...
    'defaultTextColor','k','defaultLegendColor','w','defaultLegendTextColor','k');
outDir = fullfile(fileparts(mfilename('fullpath')), 'sonuclar');
if ~exist(outDir,'dir'), mkdir(outDir); end
cfg=jsondecode(fileread(fullfile(fileparts(mfilename('fullpath')),'kilitli_sabitler.json')));
p=cfg.locked;
g=p.g_m_s2; masses=p.m_comparison_kg(:)'; thetaDeg=0:0.05:25;
Fn=10; cr=0.03; mu_b=0.40; H=5; a=0.20;
r=p.r_m; eta_t=p.eta_t; S_t=p.S_t; v=p.v_m_s; L=p.L_m; B=p.B_m;
Fb=mu_b*Fn; F=zeros(numel(masses),numel(thetaDeg)); T=F; muReq=F;
rows=zeros(numel(masses),10);
for k=1:numel(masses)
    m=masses(k); W=m*g;
    G=W*sind(thetaDeg); N0=W*cosd(thetaDeg); N=N0-Fn;
    assert(all(N>0),'Palet normal kuvveti pozitif olmali.');
    Fr=cr*N;
    F(k,:)=G+Fr+Fb+H+m*a;
    T(k,:)=S_t*F(k,:)*r/(2*eta_t);
    muReq(k,:)=F(k,:)./N;
    [~,i15]=min(abs(thetaDeg-15));
    rows(k,:)=[m W G(i15) N0(i15) N(i15) Fr(i15) ...
        F(k,i15) T(k,i15)/S_t T(k,i15) muReq(k,i15)];
end
nominal=array2table(rows,'VariableNames', ...
    {'m_kg','W_N','G_N','N0_N','N_N','Fr_N','F_cikis_N', ...
     'T_cikis_Nm_motor','T_tasarim_Nm_motor','mu_gerekli'});
disp(nominal);
% Referanslar kullanicinin yuvarlanmis sayilari; hesap degerleri ezilmez.
expected12=[117.72 30.47 113.71 103.71 3.11 44.98 .85 1.69 0.434];
tolerances=[0.005*ones(1,8) 0.0005];
assert(all(abs(rows(2,2:10)-expected12)<=tolerances),'12 kg kontrolu basarisiz.');
assert(all(abs(rows(:,9)-[1.465708;1.693344;1.709278;1.807162;2.262433])<1e-6),'Rev5 tork tablosu uyusmuyor.');
assert(all(abs(rows(:,10)-[0.459345;0.433709;0.432261;0.424110;0.397756])<1e-6),'Tutunma tablosu uyusmuyor.');
omega=v/r; n=omega*60/(2*pi);
Tb=Fb*0.045; Pb=Tb*(120*2*pi/60);
muBare=tand(15); Kbare=0.40/muBare;
assert(abs(n-23.87)<0.005 && abs(omega-2.50)<1e-12);
assert(abs(Tb-0.180)<1e-12 && abs(Pb-2.26)<0.005);
assert(abs(muBare-0.268)<0.0005 && abs(Kbare-1.493)<0.0005);
% Ek fren kabuludur; hareket ivmesi a=0.20 degistirilmez.
td=0.15; aBrake=0.85;
sStop=v*td+v^2/(2*aBrake);
sUsingMotionAccel=v*td+v^2/(2*a);
assert(abs(sStop*1000-15.764706)<1e-5);
fprintf('omega=%.2f rad/s; n=%.2f rpm; Tb=%.3f Nm; 2Tb=%.3f Nm; Pb=%.2f W\n',omega,n,Tb,2*Tb,Pb);
fprintf('Yalin: mu=%.6f; K=%.6f. Fren kabuluyla durus=%.2f mm.\n',muBare,Kbare,1000*sStop);
fprintf('Rev5: 21 mm tarihsel rapor referansi; yeni hizla hesap %.2f mm. Fren a=0.20 ise %.1f mm.\n',1000*sStop,1000*sUsingMotionAccel);
fprintf('L=%.3f m, B=%.3f m. Pivot yasagi rota kuralidir; bu 1B model pivotu kanitlamaz.\n',L,B);
colors=lines(numel(masses)); labels={'10 kg hedef','12 kg nominal','12.14 kg Rev5 ara toplam','13 kg eski sinir','17 kg ust sinir'};
f=figure('Color','w','Position',[80 80 1250 430]);
if isprop(f,'Theme'), f.Theme='light'; end
subplot(1,3,1); hold on;
for k=1:numel(masses), plot(thetaDeg,F(k,:),'LineWidth',1.8,'Color',colors(k,:)); end
xline(15,':k','15 deg','LabelVerticalAlignment','bottom','HandleVisibility','off'); xline(20,'--k','HandleVisibility','off'); grid on;
xlabel('Egim (derece)'); ylabel('F_{cikis} (N)'); title('Tam yukte yukari cekis'); legend(labels,'Location','northwest');
subplot(1,3,2); hold on;
for k=1:numel(masses), plot(thetaDeg,T(k,:),'LineWidth',1.8,'Color',colors(k,:)); end
xline(15,':k','HandleVisibility','off'); grid on;
xline(20,'--k','HandleVisibility','off');
xlabel('Egim (derece)'); ylabel('T_{tasarim} (N m / motor)'); title('S_t=2 ile motor secim torku');
subplot(1,3,3); hold on;
for k=1:numel(masses), plot(thetaDeg,muReq(k,:),'LineWidth',1.8,'Color',colors(k,:)); end
yline(0.40,'--r','mu_s=0.40','HandleVisibility','off');
yline(0.60,'--k','mu_s=0.60','HandleVisibility','off');
xline(15,':k','HandleVisibility','off'); grid on;
xline(20,'--k','HandleVisibility','off');
xlabel('Egim (derece)'); ylabel('mu_{gerekli}'); title('Temizlik + hortum + ivme');
sgtitle('Rev5: 15 deg nominal / 20 deg tasarim siniri; 0-25 deg yalniz duyarlilik');
exportgraphics(f,fullfile(outDir,'01_kuvvet_tork_tutunma.png'),'Resolution',180);
exportgraphics(f,fullfile(outDir,'01_kuvvet_tork_tutunma.pdf'),'ContentType','vector');
% Hortum cekisi icin istenen 5 N / 15 N duyarlilik.
f2=figure('Color','w','Position',[100 100 1000 420]);
if isprop(f2,'Theme'), f2.Theme='light'; end
N12=12*g*cosd(thetaDeg)-Fn;
FH15=F(2,:)+10;
subplot(1,2,1); plot(thetaDeg,[F(2,:);FH15]','LineWidth',1.8); grid on;
xlabel('Egim (derece)'); ylabel('F_{cikis} (N)'); legend('H=5 N','H=15 N','Location','northwest'); title('12 kg hortum duyarliligi');
subplot(1,2,2); plot(thetaDeg,[muReq(2,:);FH15./N12]','LineWidth',1.8); hold on;
yline(0.40,'--r','mu_s=0.40'); yline(0.60,'--k','mu_s=0.60'); grid on;
xlabel('Egim (derece)'); ylabel('mu_{gerekli}'); title('Ek hortum yuku tutunmayi zorlastirir');
exportgraphics(f2,fullfile(outDir,'01_hortum_duyarlilik.png'),'Resolution',180);
writetable(nominal,fullfile(outDir,'01_nominal_dogrulama.csv'));
sweep=table(repmat(masses(:),numel(thetaDeg),1),repelem(thetaDeg(:),numel(masses)), ...
    F(:),T(:),muReq(:),'VariableNames',{'m_kg','theta_deg','F_N','Tdesign_Nm','mu_required'});
writetable(sweep,fullfile(outDir,'01_egim_taramasi.csv'));
assert(FH15(i15)>F(2,i15) && all(diff(F,1,2)>0,'all'));
fprintf('Script 1: tum sayisal kontroller gecti.\n');
% CoG yalniz statik destek eksenleri modeli; firca momenti/dinamik yok.
ang=[0;15;20]; h=.075; xcg=-.005;
front_up=L/2-(xcg-h*tand(ang)); rear_up=L/2+(xcg-h*tand(ang));
front_down=L/2-(xcg+h*tand(ang)); rear_down=L/2+(xcg+h*tand(ang));
assert(abs(rear_up(3)*1000-167.702232)<1e-5);
cg=table(ang,front_up*1000,rear_up*1000,front_down*1000,rear_down*1000, ...
    'VariableNames',{'theta_deg','on_yukari_mm','arka_yukari_mm','on_asagi_mm','arka_asagi_mm'});
writetable(cg,fullfile(outDir,'01_rev5_cog_dogrulama.csv'));
fprintf('Rev5 kapasite: %.2f m2/h (yuzde70 varsayimi); B=%.3f m turetilmis, r=%.3f m gecici.\n',.45*v*3600*.7,B,r);
