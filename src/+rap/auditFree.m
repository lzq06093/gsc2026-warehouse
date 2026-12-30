function summary = auditFree(s,boxes,ids,p)
%AUDITFREE Replay the exposed lifts and B0 prerequisites from a flexible rebuild receipt.
%   Inputs - The initial station, boxes in load order, request indices and action evidence.
%   Outputs - Rebuilt metrics after checking custody, trial order, timing and completion.
%   Units - mm, degrees, seconds and transfers. No motion or placement planner is run.
%   Errors - rap:FreeCovered, rap:FreeSupport, rap:FreeTrials, rap:FreeLayout, rap:FreeStop
%            or rap:FreeCount for inconsistent replay evidence.
n = numel(boxes);
A = p.trace;
T = p.trials;
G = p.targets;
assert(size(A,2)==8 && ~isempty(A) && size(G,2)==9 && size(T,2)==7 && ~isempty(T) && ...
    all(isfinite(G),'all') && all(isfinite(T) & T==fix(T),'all') && ...
    all(T(:,1)>=1 & T(:,1)<=size(A,1)) && issorted(T(:,1)) && ...
    all(T(:,4)>=1 & T(:,4)<=n) && all(T(:,7)>=0 & T(:,7)<=8), ...
    'rap:FreeTrials','Missing or invalid trials.');
assert(numel(unique(ids))==numel(ids) && all(ismember(ids,1:n)) && ~isempty(ids), ...
    'rap:FreeLayout','Invalid initial requests.');
start = zeros(n,6);
for i = 1:n
    b = boxes(i);
    dims = [b.lengthMm b.widthMm b.heightMm];
    if b.rotationDeg==90
        dims = dims([2 1 3]);
    end
    start(i,:) = [b.positionMm dims];
end
if p.stage=="unload"
    assert(isempty(G),'rap:FreeLayout','Refill before an incomplete unload.');
else
    assert(isequal(sort(G(:,2)).',reshape(setdiff(1:n,ids),1,[])) && ...
        issorted(G(:,1)) && (isempty(G) || isequal(unique(G(:,1)).',1:max(G(:,1)))), ...
        'rap:FreeLayout','Wrong B0 roster.');
    for i = 1:size(G,1)
        b = boxes(G(i,2));
        dims = [b.lengthMm b.widthMm b.heightMm];
        if G(i,9)==90
            dims = dims([2 1 3]);
        end
        assert(ismember(G(i,9),b.allowedRotationsDeg) && isequal(G(i,6:8),dims), ...
            'rap:FreeLayout','Target dimensions.');
    end
end
reasons = ["ok" "heavy" "pick" "approach" "reach" "covered" "place" "carry" "buffer"];
active = 1;
onDeck = true(n,1);
pending = true(size(G,1),1);
last = "none";
stage = "none";
for k = 1:size(A,1)
    code = A(k,1);
    rows = T(T(:,1)==k,:);
    assert(ismember(code,[1 4 5 6 7 8 9]),'rap:FreeTrials','Unexpected action.');
    if ~any(onDeck) && ~any(pending & G(:,1)==active)
        assert(isempty(rows) && code>=6,'rap:FreeTrials','Unexpected attempt at a boundary.');
        if code==7
            assert(any(pending),'rap:FreeLayout','Empty exchange.');
            active = active+1;
        elseif code==8
            assert(~any(pending) && k==size(A,1),'rap:FreeCount','Early closure.');
        elseif code==9
            stage = "close";
            if any(pending)
                stage = "exchange";
            end
            last = "home";
        end
        continue
    end
    if any(onDeck)
        phase = 1;
        current = flipud(find(onDeck));
        poses = start(current,:);
        ready = current(~any(precedes(poses),1).');
    else
        phase = 2;
        current = find(pending & G(:,1)==active);
        poses = G(current,3:8);
        ready = G(current(~any(precedes(poses),2)),2);
    end
    assert(~isempty(rows) && ~isempty(ready) && all(rows(:,2)==phase & rows(:,3)==active), ...
        'rap:FreeTrials','Missing attempt on an active pallet.');
    % Check every attempt, including one appended after all eligible refusals.
    if phase==1
        assert(all(ismember(rows(:,4),ready)),'rap:FreeCovered','Covered unload attempt.');
    else
        assert(all(ismember(rows(:,4),ready)),'rap:FreeSupport','Unplaced lower overlap.');
    end
    j = 1;
    for i = ready.'
        assert(j<=size(rows,1),'rap:FreeTrials','Untried eligible carton.');
        trial = rows(j,:);
        assert(i==trial(4),'rap:FreeTrials','Wrong eligible order.');
        width = trial(6);
        if phase==2 || ismember(i,ids)
            assert(width==1,'rap:FreeTrials','Only one target.');
        end
        assert(width>=0 && width<=8,'rap:FreeTrials','Port search exceeded.');
        for slot = 1:max(1,width)
            assert(j<=size(rows,1),'rap:FreeTrials','Missing port attempt.');
            t = rows(j,:);
            assert(t(4)==i && t(6)==width && t(5)==slot*(width>0) && (t(7)==8)==(width==0), ...
                'rap:FreeTrials','Wrong table sequence.');
            last = reasons(t(7)+1);
            j = j+1;
            if ismember(t(7),[0 1 2 3])
                assert(j>size(rows,1) || rows(j,4)~=i,'rap:FreeTrials','Retry after terminal port response.');
                break
            end
        end
        if last=="ok"
            break
        end
    end
    assert(j==size(rows,1)+1,'rap:FreeTrials','Extra attempts after a decision or exhausted pass.');
    if last~="ok"
        assert(code==9,'rap:FreeStop','Continued after an exhausted pass.');
        stage = "unload";
        if phase==2
            stage = "refill";
        end
    else
        assert(A(k,2)==i,'rap:FreeTrials','Accepted a different carton.');
        if phase==1
            assert(code==1+3*ismember(i,ids),'rap:FreeTrials','Wrong unload destination.');
            onDeck(i) = false;
        else
            loc = find(G(:,2)==i);
            assert(code==5 && isequal(A(k,4:7),G(loc,[3:5 9])), ...
                'rap:FreeLayout','Changed B0 destination.');
            pending(loc) = false;
        end
        last = "none";
    end
end
assert(p.stage==stage && p.reason==last && (stage=="none")==all(A(:,1)~=9), ...
    'rap:FreeStop','Wrong stop point or last refusal.');
summary = rap.auditRepair(s,boxes,ids,A,p.segments,"rebuildFree",0);
assert(summary.manual || (~any(onDeck) && ~any(pending) && summary.moves==n+(n-numel(ids))), ...
    'rap:FreeCount','Expected one unload per carton and one refill per survivor.');
end

function relation = precedes(rows)
% Entry (i,j) is true if i needs the lower target j.
x = rows(:,1);
y = rows(:,2);
relation = rows(:,3)>rows(:,3).' & x<(x+rows(:,4)).' & x+rows(:,4)>x.' & ...
    y<(y+rows(:,5)).' & y+rows(:,5)>y.';
end
