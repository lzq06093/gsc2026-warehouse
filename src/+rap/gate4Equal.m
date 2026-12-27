function ok = gate4Equal(a,b,field)
%GATE4EQUAL Compare normalized JSON. Ignore scalar versus singleton wrapping.
if nargin<3
    field = "";
end
if isempty(a) && isempty(b)
    ok = true;
    return
end
if iscell(a) && isscalar(a)
    a = a{1};
end
if iscell(b) && isscalar(b)
    b = b{1};
end
ok = false;
if isstruct(a) && isstruct(b)
    names = sort(fieldnames(a));
    if ~isequal(names,sort(fieldnames(b))) || numel(a)~=numel(b)
        return
    end
    for k = 1:numel(a)
        for j = 1:numel(names)
            name = names{j};
            if ~rap.gate4Equal(a(k).(name),b(k).(name),string(name))
                return
            end
        end
    end
    ok = true;
elseif iscell(a) && iscell(b) && numel(a)==numel(b)
    if iscellstr(a) && iscellstr(b)
        ok = isequal(a(:),b(:));
        return
    end
    for k = 1:numel(a)
        if ~rap.gate4Equal(a{k},b{k},field)
            return
        end
    end
    ok = true;
elseif isnumeric(a) && isnumeric(b) && ...
        (isequal(size(a),size(b)) || (isvector(a) && isvector(b) && numel(a)==numel(b)))
    if ismember(field,["qDeg" "yawDeg" "finalDeg"])
        ok = all(abs(a(:)-b(:))<=1e-6);
    elseif field=="legs" && size(a,2)==10
        cols = [1:8 10];
        ok = isequal(a(:,cols),b(:,cols)) && all(abs(a(:,9)-b(:,9))<=1e-10);
    else
        ok = isequaln(a(:),b(:));
    end
else
    ok = isequaln(a,b);
end
end
