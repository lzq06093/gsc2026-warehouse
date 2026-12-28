function assertFinalPermit(doc,count,experiment,head,todayJst)
%ASSERTFINALPERMIT Validate an approval in memory, without accessing any orders.
allowed = false;
try
    names = {'approvedJst';'commit';'experiment';'orderCount'};
    assert(isstruct(doc) && isscalar(doc) && isequal(sort(fieldnames(doc)),names));
    assert(ischar(doc.approvedJst) && isrow(doc.approvedJst) && ischar(doc.commit) && isrow(doc.commit));
    assert(ischar(doc.experiment) && isrow(doc.experiment) && isstring(experiment) && isscalar(experiment));
    assert(isstring(head) && isscalar(head) && ~isempty(regexp(head,'^[a-f0-9]{40}$','once')));
    stamp = datetime(doc.approvedJst,'InputFormat','yyyy-MM-dd','Format','yyyy-MM-dd');
    day = datetime(todayJst,'InputFormat','yyyy-MM-dd','Format','yyyy-MM-dd');
    assert(string(stamp)==string(doc.approvedJst) && stamp<=day && year(day)==2027 && month(day)==2);
    assert(ismember(experiment,["E1" "E2" "E3" "E4" "E5" "E8"]) && strcmp(doc.experiment,experiment));
    settings = rap.sampling();
    assert(isequal(count,settings.groupSizes(3)) && isequal(doc.orderCount,count));
    allowed = strcmp(doc.commit,head);
catch
    allowed = false;
end
if ~allowed
    error('rap:FinalLocked','Approval does not match this experiment.');
end
end
