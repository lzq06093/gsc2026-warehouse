function items = oversizeInput(items,map)
%OVERSIZEINPUT Check scalar fields and stable, unique item labels.
ok = isstruct(items) && isrow(items) && all(isfield(items,cellstr(map.fields)));
if ~ok
    error('rap:OversizeInput','Expected one row of item records.');
end
for k = 1:numel(items)
    for name = map.fields(1:2)
        x = string(items(k).(name));
        if ~(isstring(items(k).(name)) || ischar(items(k).(name))) || ~isscalar(x) || ismissing(x) || ...
                (name=="itemId" && strlength(strip(x))==0)
            error('rap:OversizeInput','Invalid identifier.');
        end
        items(k).(name) = x;
    end
    for name = map.fields(3:end)
        x = items(k).(name);
        if ~isnumeric(x) || ~isscalar(x) || ~isreal(x) || ...
                (~isfinite(x) && ~(name=="recallS" && isnan(x))) || ...
                (endsWith(name,"S") && ~isnan(x) && (x~=fix(x) || x<0)) || ...
                (~endsWith(name,"S") && x<=0)
            error('rap:OversizeInput','Invalid size, load or clock.');
        end
        items(k).(name) = double(x);
    end
end
if numel(unique(string({items.itemId})))~=numel(items)
    error('rap:OversizeInput','Duplicate item ID.');
end
end
