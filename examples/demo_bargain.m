function report = demo_bargain()
%DEMO_BARGAIN Compare fixed and two-way supply on the same two orders.
% No inputs. The table reports simulated seconds and counts. Unequal inputs
% or an invalid negotiation raise a demonstration error.
root = fileparts(fileparts(mfilename('fullpath')));
pathBefore = path;
restore = onCleanup(@() path(pathBefore));
addpath(fullfile(root,'src'));
[folder,x] = rap.demoFolder("bargain");
[a,u,orders,left] = rap.changeSynthetic(x.fixed);
[b,v,again,right] = rap.changeSynthetic(x.twoway);
assert(isequaln(orders,again) && isequaln(rmfield(left,'supply'),rmfield(right,'supply')) && ...
    isequal(a.choices,b.choices),'demo:Pair','The two runs require the same inputs.');
one = rap.demoAudit(a,x.fixed);
two = rap.demoAudit(b,x.twoway);
assert(~isfield(u,'bargains') && ~isempty(v.bargains) && isempty(rap.auditSupply( ...
    v.map,again,v.log,v.deckLog,v.paths,v.supply,v.bargains,v.supplyTrace)), ...
    'demo:Negotiation','Invalid supply history.');
method = ["fixed";"twoway"];
returnS = [one.returnS;two.returnS];
lastSealS = [one.sealS;two.sealS];
departureS = [one.shipS;two.shipS];
rounds = [0;sum([v.bargains.rounds])];
report = table(method,returnS,lastSealS,departureS,rounds);
file = fullfile(folder,'bargain.csv');
writetable(report,file);
disp(report);
fprintf('Synthetic pair | two-way minus fixed | last seal %+.0f s | departure %+.0f s\n', ...
    diff(lastSealS),diff(departureS));
fprintf('One illustration, no inference about new orders.\n%s\n',file);
end
