function [updates,result] = auditChange(row,rows,env)
%AUDITCHANGE Derive outcomes from the input, deliveries and handler intervals.
% The timing is observed at event precedence, before this second's dispatch.
m = find(env.keys==row.orderId,1);
assert(~isempty(m) && row.timeS==env.clock,'rap:FlowAudit','Change clock or identity.');
updates = struct('timeS',{},'orderId',{},'kind',{},'value',{},'outcome',{});
if row.kind=="class" || row.kind=="due"
    if env.cancelled(m)
        verdict = "already";
    elseif env.boarding(m) || any(env.belongs==m & env.mode=="sent")
        verdict = "tooLate";
    else
        verdict = "applied";
    end
    append(string(row.value),verdict);
else
    members = env.ids(env.owner==m);
    if row.kind=="drop"
        members = row.value;
    end
    for id = members
        i = find(env.ids==id,1);
        loc = env.where(i);
        if env.asked(i) || env.keep(i) || any(env.reason(i)==["mismatch" "unreadable"]) || loc=="HOLD"
            verdict = "already";
        elseif any(ismember(env.mode(env.pids==loc),["loaded" "sent"]))
            verdict = "tooLate";
        elseif loc=="" || any(loc==env.map.names(1:numel(env.map.belts))) || ...
                any(loc==env.map.belts) || any(loc==env.map.rackIn)
            verdict = "kept";
        elseif any(loc==env.slotNames)
            taking = env.log([env.log.kind]=="Retrieve" & [env.log.timeS]>env.clock & ...
                [env.log.timeS]<env.clock+env.map.time.rackS);
            if any(string({taking.boxId})==id)
                verdict = "returned";
            else
                verdict = "kept";
            end
        elseif startsWith(loc,"R")
            robot = find(loc=="R"+string(1:numel(env.carrying)),1);
            live = env.jobs(env.carrying(robot));
            verdict = "returned";
            if live.kind=="Store"
                verdict = "kept";
            end
        else
            verdict = "returned";
        end
        append(id,verdict);
        env.keep(i) = env.keep(i) || verdict=="kept";
        env.asked(i) = env.asked(i) || verdict=="returned";
    end
end
result = join([updates.outcome],",");
assert(isequal(reshape(rows,1,[]),updates),'rap:FlowAudit','Invalid change outcome or subject.');

    function append(value,outcome)
        updates(end+1) = struct('timeS',env.clock,'orderId',row.orderId,'kind',row.kind, ...
            'value',value,'outcome',outcome);
    end
end
