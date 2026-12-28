%% GES: 2 x 12 V 7 Ah seri kuru aku, 168 Wh nominal
% Bagimsiz temel MATLAB scripti. 2.3 saat bir kullanilabilir enerji senaryosu.
clearvars; close all; clc;
set(groot,'defaultAxesColor','w','defaultAxesXColor','k','defaultAxesYColor','k', ...
    'defaultTextColor','k','defaultLegendColor','w','defaultLegendTextColor','k');
outDir=fullfile(fileparts(mfilename('fullpath')),'sonuclar');
if ~exist(outDir,'dir'), mkdir(outDir); end
V=24; Ah=7; Enom=V*Ah; assert(Enom==168);
% Rev5 mekanigi guc olcumunu saglamaz; 40 W profili onceki acik kabul kalir.
% EK KABULLER: gorev gucleri olculmus degildir, INA226 ile dogrulanacak.
duration=[60 360 120 60]; % kuru tirmanma / temizlik / gecis / bekleme [s]
power=[50 44 35 16]; % bataryadan cekilen toplam elektriksel guc [W]
stage={'Kuru tirmanma';'Yatay temizlik';'Donus ve satir gecisi';'Bekleme'};
period=sum(duration); Pavg=sum(duration.*power)/period;
assert(abs(Pavg-40)<1e-12);
% Kullanici 2.3 saat hedefini fiziksel olarak mumkun kilan acik kabul:
% nominal enerjinin %55'i goreve ayrilir. Rezerv, desarj hizi, aku durumu,
% sicaklik ve kayiplar icin birlesik konservatif butce; Peukert modeli DEGIL.
kUsable=0.55; Euse=Enom*kUsable; Ereserve=Enom-Euse;
dt=1; t=(0:dt:6*3600)'; P=zeros(size(t)); phase=mod(t,period);
limits=[0 cumsum(duration)];
for j=1:4, P(phase>=limits(j)&phase<limits(j+1))=power(j); end
% P(k), [t(k),t(k+1)) araliginda sabittir. Sol toplam ile tam enerji.
spent=[0;cumsum(P(1:end-1).*diff(t))/3600];
idx=find(spent>=Euse,1);
assert(~isempty(idx));
tStop=t(idx-1)+(Euse-spent(idx-1))*3600/P(idx-1);
tt=[t(1:idx-1);tStop]; pp=[P(1:idx-1);P(idx-1)];
used=[spent(1:idx-1);Euse]; remain=max(Euse-used,0);
nominalBookkeeping=Enom-used;
tIdeal=Enom/Pavg; tAverage=Euse/Pavg;
assert(abs(tStop/3600-2.3)<0.02);
assert(tStop/3600>=2 && abs(remain(end))<1e-10);
assert(all(diff(remain)<=1e-12));
fprintf('Nominal: %.0f V x %.0f Ah = %.0f Wh. Seri baglantida kapasite 7 Ah kalir.\n',V,Ah,Enom);
fprintf('Ortalama %.2f W, ortalama nominal akim %.3f A.\n',Pavg,Pavg/V);
fprintf('Ideal tam kullanim %.2f saat; goreve ayrilan %.2f Wh (%%%.0f).\n',tIdeal,Euse,100*kUsable);
fprintf('Ortalama yaklasim %.3f saat; gorev profili integrali %.3f saat.\n',tAverage,tStop/3600);
fprintf('Bu sure deneysel garanti degil; 2 saat hedefini SENARYODA saglar.\n');
f=figure('Color','w','Position',[80 70 1150 750]);
if isprop(f,'Theme'), f.Theme='light'; end
subplot(2,2,1); stairs(tt/3600,pp,'LineWidth',1.2); grid on;
xlabel('Zaman (saat)'); ylabel('Batarya gucu (W)'); title('Tekrarlanan gorev profili'); yline(Pavg,'--k','Ortalama 40 W');
subplot(2,2,2); plot(tt/3600,remain,'LineWidth',1.8); hold on;
plot(tt/3600,nominalBookkeeping,'--','LineWidth',1.2); yline(Ereserve,':k','Rezerv esigi'); grid on;
xlabel('Zaman (saat)'); ylabel('Enerji (Wh)'); legend('Kullanilabilir kalan','Nominalden tuketim cikarimi','Location','best');
title(sprintf('Gorev bitisi %.2f saat',tStop/3600));
subplot(2,2,3); plot(tt/3600,remain/Euse*100,'LineWidth',1.8); grid on;
xlabel('Zaman (saat)'); ylabel('Kalan gorev butcesi (%)'); title('Gercek aku SOC olcumu degildir');
subplot(2,2,4); fractions=[0.45 0.55 0.65 0.80 1];
plot(100*fractions,Enom*fractions/Pavg,'o-','LineWidth',1.6); hold on;
yline(2,'--r','2 saat hedef'); plot(55,tStop/3600,'ks','MarkerFaceColor','k'); grid on;
xlabel('Kullanilabilir nominal enerji (%)'); ylabel('Sure (saat)'); title('40 W ortalamada enerji payi duyarliligi');
exportgraphics(f,fullfile(outDir,'03_gorev_enerji.png'),'Resolution',180);
exportgraphics(f,fullfile(outDir,'03_gorev_enerji.pdf'),'ContentType','vector');
profile=table(stage,duration',power','VariableNames',{'Durum','Sure_s','Guc_W'});
writetable(profile,fullfile(outDir,'03_gorev_profili.csv'));
writetable(table(tt,pp,remain,nominalBookkeeping,'VariableNames', ...
    {'t_s','P_W','kalan_gorev_Wh','nominal_eksi_tuketim_Wh'}),fullfile(outDir,'03_enerji_zaman_serisi.csv'));
summary=table(V,Ah,Enom,kUsable,Euse,Pavg,tStop/3600,tIdeal,'VariableNames', ...
    {'V','Ah','Enom_Wh','k_usable','Euse_Wh','Pavg_W','t_gorev_h','t_ideal_h'});
disp(summary); writetable(summary,fullfile(outDir,'03_enerji_ozet.csv'));
fprintf('Script 3: kapasite, enerji integrali ve sure kontrolleri gecti.\n');
