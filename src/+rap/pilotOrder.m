function [order,rank] = pilotOrder(name)
%PILOTORDER Restrict this release to the original fixed tuning group.
if ~isstring(name) || ~isscalar(name) || ~ismember(name,compose("o%03d",1:50))
    error('rap:FinalLocked','Expected a tuning checkpoint.');
end
rank = str2double(extractAfter(name,1));
persistent source
if isempty(source)
    root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
    file = fullfile(root,'out','pilot_tuning.json');
    if ~isfile(file)
        error('rap:PilotInput','Use the tuning-only launcher to stage authenticated orders.');
    end
    raw = fileread(file,Encoding="UTF-8");
    if rap.gate4Hash(raw)~="0db69266a5478cefa91c632895a8700d3cbc92e8f69671f8ae22e1560f2a99f9"
        error('rap:PilotInput','Pilot rows changed.');
    end
    data = jsondecode(raw);
    assert(strcmp(data.label,'pilot') && strcmp(data.group,'tuning') && isequal([data.orders.rank],1:50));
    source = data.orders;
end
order = rap.pilotBoxes(source(rank).boxes,rank);
end
