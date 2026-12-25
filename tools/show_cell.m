function folder = show_cell()
%SHOW_CELL Export a fresh model and synthetic H timing diagrams without a desktop.
root = fileparts(fileparts(mfilename('fullpath')));
previous = path;
reset = onCleanup(@() path(previous));
addpath(fullfile(root,'src'));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',['cell-' char(stamp) '-JST']);
assert(~isfolder(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
file = rap.buildCell(folder);
model = 'pallet_cell';
load_system(file);
closeModel = onCleanup(@() close_system(model,0));
T = rap.cellTable(rap.recallStation(),"H");
[log,info] = rap.simCell(T,struct('folder',folder));
ref = rap.cellLoop(T);
assert(isequal(log(:,[1 2 22]),ref(:,[1 2 22])) && max(abs(log(:,10:15)-ref(:,10:15)),[],'all') <= 1e-9);
disp(info);
summary = rap.cellReport(T,log);
disp(summary);
print(['-s' model],'-dpng','-r160',fullfile(folder,'model.png'));
print(['-s' model '/Joint servo'],'-dpng','-r160',fullfile(folder,'servo.png'));
fig = figure('Visible','off','Color','white','Units','pixels','Position',[40 40 1800 1050], ...
    'PaperUnits','inches','PaperSize',[18 10.5],'PaperPosition',[0 0 18 10.5]);
cleanup = onCleanup(@() close(fig));
p = rap.cellTiming();
time = (0:size(log,1)-1).'*p.stepS;
colors = [0.04 0.36 0.62;0.79 0.27 0.05;0.04 0.52 0.44; ...
    0.52 0.28 0.72;0.18 0.24 0.33;0.75 0.50 0.01];
layout = tiledlayout(fig,3,1,'Padding','loose','TileSpacing','compact');
title(layout,sprintf('UR20   /   Synthetic case H     |     Pallet exchange     |     %.3f s',summary.timeS), ...
    'FontName','Arial','FontSize',21,'Color',[0.07 0.18 0.30]);
phase = nexttile(layout);
stairs(phase,time,log(:,2),'Color',colors(1,:),'LineWidth',1.7);
yticks(phase,1:5);
yticklabels(phase,{'Motion','Settle','Grip','Release','Done'});
ylim(phase,[0.7 5.3]);
title(phase,'Controller phase','HorizontalAlignment','center');
angles = nexttile(layout);
colororder(angles,colors);
plot(angles,time,log(:,10:15),'LineWidth',1.8);
ylabel(angles,'Angle (deg)');
title(angles,'Measured joint angles in simulation');
legend(angles,{'J1','J2','J3','J4','J5','J6'},'Location','northoutside','Orientation','horizontal','Box','off');
vac = nexttile(layout);
stairs(vac,time,log(:,23),'Color',colors(2,:),'LineWidth',2);
hold(vac,'on');
stairs(vac,time,log(:,22),'Color',colors(3,:),'LineWidth',2,'LineStyle','--');
yticks(vac,[0 1]);
yticklabels(vac,{'Off','On'});
ylim(vac,[-0.18 1.28]);
legend(vac,{'Command','Vacuum confirmed'},'Location','northoutside','Orientation','horizontal','Box','off');
title(vac,'Vacuum pickup and release');
xlabel(vac,'Simulated time (s)');
for ax = [phase angles vac]
    ax.FontName = 'Arial';
    ax.FontSize = 13;
    ax.XLim = [0 time(end)];
    ax.Box = 'off';
    ax.GridAlpha = 0.13;
    grid(ax,'on');
end
print(fig,fullfile(folder,'run_H.png'),'-dpng','-r100');
end
