function report = demo_warehouse()
%DEMO_WAREHOUSE Follow a synthetic recall while one carrier is unavailable.
% No inputs. The return value includes the event count, model seconds,
% shipped and returned counts and a PNG path. A replay mismatch stops the run.
timer = tic;
root = fileparts(fileparts(mfilename('fullpath')));
pathBefore = path;
restore = onCleanup(@() path(pathBefore));
addpath(fullfile(root,'src'));
[folder,x] = rap.demoFolder("warehouse");
[d,w] = rap.changeSynthetic(x.fixed);
summary = rap.demoAudit(d,x.fixed);
at = d.requests.timeS;
scene = rap.warehouseScene(w,at);
assert(ismember(d.requests.boxId,scene.pending) && any(scene.faults.down), ...
    'demo:Clock','The recall must be visible during the outage.');
h = rap.drawWarehouse(w.map,[w.orders.orderId],scene);
finish = onCleanup(@() close(h.figure));
file = fullfile(folder,'warehouse.png');
print(h.figure,char(file),'-dpng','-r100');
report = struct('events',numel(d.events),'outages',numel(x.fixed.outages),'askedS',at, ...
    'endedS',summary.returnS,'shipped',summary.sent,'returned',summary.back, ...
    'image',file,'elapsedS',toc(timer));
fprintf('Synthetic warehouse | R1 offline | request %.0f s | returned %.0f s\n',at,summary.returnS);
fprintf('%d sent, %d returned. The image shows the request time.\n%s\n',summary.sent,summary.back,file);
if nargout==0 && usejava('desktop')
    open(char(file));
end
end
