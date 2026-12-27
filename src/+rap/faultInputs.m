function opts = faultInputs(opts,row)
%FAULTINPUTS Decode synthetic incident scripts, with -1 representing infinity.
opts.outages = struct('unit',{},'startS',{},'lengthS',{});
opts.closures = struct('cells',{},'startS',{},'lengthS',{});
for j = 1:numel(row.outages)
    a = row.outages(j);
    len = a.lengthS;
    if len==-1
        len = Inf;
    end
    opts.outages(j) = struct('unit',string(a.unit),'startS',a.startS,'lengthS',len);
end
for j = 1:numel(row.closures)
    a = row.closures(j);
    opts.closures(j) = struct('cells',reshape(a.cells,[],2),'startS',a.startS,'lengthS',a.lengthS);
end
if ~isempty(row.approach)
    opts.approach = reshape(row.approach,1,2);
end
end
