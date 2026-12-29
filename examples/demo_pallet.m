function report = demo_pallet()
%DEMO_PALLET Pack two synthetic cartons and recall the one underneath.
% No inputs. Return the nominal expected rehandles, movement sequence and
% full PNG path. Distances are mm and weights kg. A failed geometric check
% or disagreement with the independent example stops the demonstration.
timer = tic;
root = fileparts(fileparts(mfilename('fullpath')));
pathBefore = path;
restore = onCleanup(@() path(pathBefore));
addpath(fullfile(root,'src'));
[folder,x] = rap.demoFolder("pallet");
sample = x.pallet;
order = rap.gate4Order(sample.boxes,1);
plan = rap.packOrder(order,1:numel(order.boxes));
assert(isempty(rap.checkPlan(order,plan)) && isscalar(plan.pallets),'demo:Pack','Expected one safe stack.');
value = rap.planErc(order,plan);
decks = rap.pilotDecks(order,plan);
assert(isequal(decks{1}(:,2:7),sample.rows(:,1:6)) && abs(value-sample.erc)<1e-12 && ...
    max(abs([order.boxes.recallProbability]-sample.probability(:).'))<1e-12,'demo:Erc','Stack or cost changed.');
initial = rap.makeLedger(order,plan);
request = struct('eventId',"ev-000001",'timeS',0,'type',"RecallRequest", ...
    'payload',struct('boxId',order.boxes(1).boxId));
before = rap.applyEvent(initial,request);
station = rap.recallStation();
[after,steps] = rap.runRecall(station,before);
[audit,issues] = rap.auditRecall(station,before,steps,after.ledger);
assert(isempty(issues) && isempty(rap.validateLedger(after.ledger)) && audit.poses>0, ...
    'demo:Motion','A move or ledger entry failed the independent audit.');
moves = steps(~ismissing([steps.boxId]));
kinds = [steps.kind];
assert(isequal(kinds(:),string(sample.actions(:))) && ...
    isequal([moves.boxId],[order.boxes(sample.lifts).boxId]) && ...
    isequal(vertcat(moves.toMm),sample.targets),'demo:Trace','Transfer order or location changed.');
last = after.ledger.boxes;
assert(last(1).recallState=="Completed" && last(1).state=="Returned" && ...
    last(2).state=="OnPallet" && last(2).positionMm(3)==0,'demo:Recall','Unexpected final inventory.');
file = fullfile(folder,'pallet.png');
rap.drawWalkthrough(file,decks{1}(:,2:7),moves(end).toMm,value);
report = struct('erc',value,'motions',kinds,'returned',1,'restored',2,'poses',audit.poses, ...
    'image',file,'elapsedS',toc(timer));
fprintf('One pallet | planned ERC %.6f moves | %s\n',value,join(kinds," > "));
fprintf('Carton 1 returned. Carton 2 placed back. %d poses checked.\n%s\n',audit.poses,file);
if nargout==0 && usejava('desktop')
    open(char(file));
end
end
