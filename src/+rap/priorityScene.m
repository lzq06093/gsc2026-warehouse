function row = priorityScene(log,ids,t)
%PRIORITYSCENE Only sample decisions already recorded at the frame time.
row = struct('classes',log.classes,'levels',zeros(1,numel(log.classes)),'waiting',strings(1,0));
ix = find(log.history(:,1)<=t,1,'last');
if ~isempty(ix)
    row.levels = log.history(ix,2:1+numel(row.classes));
    if isfield(log,'classHistory')
        row.classes = log.classHistory(ix,:);
    end
    head = log.history(ix,end-4:end);
    row.waiting = ids(head(head>0));
end
end
