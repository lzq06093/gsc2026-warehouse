function s = gate4Spec(name,series)
%GATE4SPEC Rank schedule only. No source orders are read here.
if isnumeric(name)
    validateattributes(name,{'numeric'},{'scalar','integer','>=',1,'<=',20});
    name = compose("b%02d",name);
end
if ~isscalar(name) || ~isstring(name) || ~ismember(name,rap.gate4Jobs()) || ...
        ~isscalar(series) || ~isstring(series) || ~ismember(series,["rehearsal" "practice" "gate" "repeat"])
    error('rap:Gate4Input','Unknown trial or series.');
end
s.name = name;
s.a = startsWith(name,"a");
s.index = str2double(extractBetween(name,2,3));
s.method = "fixed";
if s.a
    s.method = extractAfter(name,"_");
elseif s.index==20
    s.method = "twoway";
end
s.series = series;
s.stock = s.a && mod(s.index,2)==1;
s.prefix = 202710+10*ismember(series,["repeat" "practice"])+~s.a;
s.seed = s.prefix*10000+100*s.index;
s.count = 200;
stride = 4+4*s.a;
first = 121;
if ismember(series,["rehearsal" "practice"])
    s.count = 50;
    stride = 5;
    first = 1;
end
s.ranks = first+mod(stride*(s.index-1)+(0:4),s.count-first+1);
end
