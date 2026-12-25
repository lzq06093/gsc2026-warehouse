function r = cellReport(T,log,expected)
%CELLREPORT Measure position errors on sampled states before the terminal tick.
p = rap.cellTiming();
k = find(ismember(log(:,2),[5 6]),1);
if isempty(k)
    error('rap:CellTimeout','No terminal observation.');
end
n = k-1;
a = log(1:n,:);
id = a(:,1);
rows = T.data(id,:);
outcome = "done";
if log(k,2) == 6
    outcome = "grip";
end
ends = NaN(1,size(T.data,1));
changed = find(diff(log(1:k,1)) ~= 0 | log(2:k,2) == 5);
ends(id(changed)) = changed-1;
sensed = diff(log(1:k,22));
q = a(:,10:15);
velocity = a(:,16:21);
s = rap.recallStation();
xyz = flange(s,q);
line = rows(:,13) == 1;
delta = rows(~line,7:12)-rows(~line,1:6);
start = rows(~line,1:6);
portion = sum((q(~line,:)-start).*delta,2)./sum(delta.^2,2);
closest = flange(s,start+max(0,min(1,portion)).*delta);
jointGap = vecnorm(xyz(~line,:)-closest,2,2);
lateral = vecnorm(xyz(line,1:2)-rows(line,20:21),2,2);
height = xyz(line,3);
below = min(rows(line,22:23),[],2)-height;
above = height-max(rows(line,22:23),[],2);
verticalGap = hypot(lateral,max(0,max(below,above)));
r = struct('outcome',outcome,'samples',n,'timeS',n*p.stepS,'idealS',sum(T.data(:,15)), ...
    'rowEnds',ends,'grips',nnz(sensed == 1),'releases',nnz(sensed == -1), ...
    'settleSamples',nnz(a(:,2) == 2),'gripSamples',nnz(a(:,2) == 3),'releaseSamples',nnz(a(:,2) == 4), ...
    'toolMm',max([0;jointGap;verticalGap]),'lateralMm',max([0;lateral]), ...
    'speedRatio',max(abs(velocity)./p.speedLimit,[],'all'),'finalDeg',log(k,10:15));
if nargin == 3
    checkExample(T,log,r,expected);
end
end

function checkExample(T,log,r,e)
assert(size(T.data,1) == e.rows && numel(e.table) == e.rows && r.outcome == string(e.outcome));
for i = 1:e.rows
    t = e.table{i};
    assert(T.step(i) == t{1} && T.leg(i) == string(t{2}) && T.data(i,13) == t{3} && ...
        abs(T.data(i,14)-t{4}) <= 1e-5 && abs(T.data(i,15)-t{5}) <= 1e-9 && T.data(i,16) == t{6}, ...
        'rap:CellTable','Motion table row %d differs.',i);
end
for key = ["samples" "grips" "releases" "settleSamples" "gripSamples" "releaseSamples"]
    assert(r.(key) == e.(key),'rap:CellCount','Control count differs.');
end
assert(isequaln(r.rowEnds,e.rowEnds(:).'),'rap:CellEnds','Segment completion samples differ.');
for key = ["idealS" "timeS"]
    assert(abs(r.(key)-e.(key)) <= 1e-9,'rap:CellTime','Duration differs.');
end
for key = ["toolMm" "lateralMm" "speedRatio"]
    assert(abs(r.(key)-e.(key)) <= 1e-6,'rap:CellGap','Control metric differs.');
end
assert(max(abs(r.finalDeg-e.finalDeg(:).')) <= 1e-5,'rap:CellEnd','Final pose differs.');
observed = log(e.trace(:,1)+1,:);
assert(isequal(observed(:,[1 2 22]),e.trace(:,2:4)) && ...
    max(abs(observed(:,10:15)-e.trace(:,5:10)),[],'all') <= 1e-5,'rap:CellTrace','Sample trace differs.');
end

function xyz = flange(s,q)
% Vectorized standard DH translation including wrist pitch.
d = s.arm.dMm;
a = s.arm.aMm;
q23 = q(:,2)+q(:,3);
q234 = q23+q(:,4);
radial = a(2)*cosd(q(:,2))+a(3)*cosd(q23)+d(5)*sind(q234)-d(6)*cosd(q234).*sind(q(:,5));
tangent = d(4)+d(6)*cosd(q(:,5));
z = d(1)+a(2)*sind(q(:,2))+a(3)*sind(q23)-d(5)*cosd(q234)-d(6)*sind(q234).*sind(q(:,5));
xyz = s.baseMm+[cosd(q(:,1)).*radial+sind(q(:,1)).*tangent ...
    sind(q(:,1)).*radial-cosd(q(:,1)).*tangent z];
end
