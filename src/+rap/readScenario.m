function value = readScenario(file,index)
%READSCENARIO Validate an individual E6 JSON object or a numbered frozen panel row.
text = fileread(file,Encoding="UTF-8");
if nargin>1
    lines = splitlines(string(text));
    if numel(lines)~=63 || lines(1)~="[" || lines(62)~="]" || lines(63)~="" || ...
            ~isscalar(index) || index~=fix(index) || index<1 || index>60
        error('rap:WeakRoster','Malformed proposal file.');
    end
    text = char(regexprep(lines(index+1),',$',''));
end
try
    raw = jsondecode(text);
    % Distinguish nulls, duplicate keys, nested records and scalar arrays
    % before MATLAB collapses their shapes. Exclude quoted prose from numbers.
    clean = regexprep(text,'"(?:\\.|[^"\\])*"','""');
    fields = regexp(text,'"([A-Za-z0-9]+)"\s*:','tokens');
    bad = ~startsWith(strtrim(text),'{') || ~isempty(regexp(clean,'null|true|false|[\d][.eE]','once'));
    % Array nesting and numeric tokens are part of the interchange contract.
    for key = ["seed" "fleet" "chargePct" "gapS"]
        bad = bad || isempty(regexp(text,'"'+key+'"\s*:\s*-?\d+\s*[,}]','once'));
    end
    for key = ["boxes" "sizeMm" "urgent"]
        bad = bad || isempty(regexp(text,'"'+key+'"\s*:\s*\[[\d,\s-]*\]','once'));
    end
    for key = ["failures" "changes"]
        bad = bad || isempty(regexp(text,'"'+key+'"\s*:\s*\[\s*(?:\{|\])','once'));
    end
    bad = bad || ~isempty(regexp(text,'"(?:order|startS|lengthS|timeS|value)"\s*:\s*\[','once'));
    must = ["boxes" "sizeMm" "recalls" "unreadable" "stops" "failures" "closures" "urgent" "changes" "heavy" "oversize"];
    for key = must
        bad = bad || isempty(regexp(text,'"'+key+'"\s*:\s*\[','once'));
    end
    for key = ["recalls" "unreadable" "stops" "closures" "heavy" "oversize"]
        bad = bad || isempty(regexp(text,'"'+key+'"\s*:\s*\[\s*(?:\[[\d\s,-]+\]\s*,?\s*)*\]','once'));
    end
    bad = bad || numel(fields)~=numel(fieldnames(raw))+3*numel(raw.failures)+4*numel(raw.changes);
    if bad
        error('rap:ScenarioFormat','format');
    end
    value = rap.validateScenario(raw);
catch ex
    if strcmp(ex.identifier,'rap:ScenarioFormat')
        rethrow(ex);
    end
    error('rap:ScenarioFormat','format');
end
end
