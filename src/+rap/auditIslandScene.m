function issues = auditIslandScene(W,s,marked)
%AUDITISLANDSCENE Replay input records without calling the projection or dispatch.
%   Inputs - Finished warehouse, scene snapshots and marked observations.
%   Outputs - Differences in displayed occupancy, services and recall markers.
%   Units - grid cells for positions and model seconds for times.
%   Errors - Inspect the returned issues. No named project error is declared here.
issues = strings(0,1);
m = W.map;
queues = num2cell(m.queueNames(:));
doors = repmat(["idle" ""],numel(m.belts),1);
racks = repmat(["idle" "" ""],numel(m.rackIn),1);
where = strings(size(W.ids));
for e = W.log
    if ~any(e.kind==["Unload" "Shelve" "Retrieve" "Pick" "Drop"])
        continue
    end
    i = find(W.ids==e.boxId,1);
    if e.timeS>s.timeS
        arm = str2double(extractAfter(e.robotId,1));
        if e.kind=="Unload" && e.timeS<=s.timeS+m.time.handleS
            doors(arm,:) = ["unload" e.boxId];
        elseif e.timeS<=s.timeS+m.time.rackS
            if e.kind=="Shelve"
                racks(arm,:) = ["shelve" e.boxId e.place];
            elseif e.kind=="Retrieve"
                action = "retrieve";
                if where(i)==m.rackIn(arm)
                    action = "pass";
                end
                racks(arm,:) = [action e.boxId where(i)];
            end
        end
        continue
    end
    from = find(m.queueNames==where(i));
    to = find(m.queueNames==e.place);
    if ~isempty(from)
        queues{from}(queues{from}==e.boxId) = [];
    end
    if ~isempty(to)
        queues{to}(end+1) = e.boxId;
    end
    where(i) = e.place;
end
if ~isequal(s.belts,queues)
    issues(end+1) = "belt order";
end
if any((racks(:,1)=="pass")~=(s.racks(:,1)=="pass") & racks(:,2)==s.racks(:,2))
    issues(end+1) = "pass classification";
elseif ~isequal(s.doors,doors) || ~isequal(s.racks,racks)
    issues(end+1) = "handler interval or source";
end
if nargin==3
    expected = strings(numel(W.requests),1);
    count = 0;
    for r = W.requests
        if r.timeS<=s.timeS && (isnan(r.endedS) || r.endedS>s.timeS)
            i = find(W.ids==r.boxId,1);
            if any(m.queueNames==where(i))
                count = count+1;
                expected(count) = r.boxId;
            end
        end
    end
    if ~isequal(sort(expected(1:count,1)),sort(marked(:)))
        issues(end+1) = "belt recall outline";
    end
end
end
