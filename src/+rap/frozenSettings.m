function [tuned, configs] = frozenSettings(file)
%FROZENSETTINGS Read the approved catalog subset in the original file order.
if nargin == 0
    root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
    file = fullfile(root,'config','frozen_p1.json');
end
try
    data = jsondecode(fileread(file,Encoding="UTF-8"));
    [tuned,configs] = decodeSettings(data);
catch
    error('rap:FrozenSettings','Cannot read a valid frozen_p1/1 selection.');
end
end

function [tuned,configs] = decodeSettings(data)
fields = {'schema';'codeVersion';'codeZipSha256';'computeVersion';'matlabVersion'; ...
    'platform';'resultBundleSha256';'dataSha256';'orderCount';'orderIdsSha256'; ...
    'meanRecallRate';'recallLabel';'palletLimit';'simpleRule';'methods'};
assert(isstruct(data) && isscalar(data) && isequal(fieldnames(data),fields));
assert(isequal(data.schema,'frozen_p1/1') && isequal(data.orderCount,50) && ...
    isequal(data.meanRecallRate,0.03) && isequal(data.recallLabel,'synthetic recall probabilities') && ...
    isequal(data.palletLimit,'B0 pallets + 1') && ...
    (isequal(data.simpleRule,'B1') || isequal(data.simpleRule,'B2')));
names = ["B1" "B2" "M1" "M1R"];
selections = data.methods;
assert(isstruct(selections) && isvector(selections) && numel(selections) == 4 && ...
    isequal(fieldnames(selections),{'method';'configIds';'meanErc';'tiedCount'}));
catalog = rap.methodConfigs();
choices = repmat(struct('method',"",'configIds',strings(1,4)),1,4);
columns = ones(1,17);
for i = 1:4
    m = selections(i);
    assert(isequal(m.method,char(names(i))) && iscellstr(m.configIds) && ...
        isvector(m.configIds) && numel(m.configIds) == 4);
    ids = reshape(string(m.configIds),1,4);
    [found,index] = ismember(ids,[catalog.configId]);
    assert(all(found) && all(diff(index) > 0) && all([catalog(index).method] == names(i)));
    choices(i).method = names(i);
    choices(i).configIds = ids;
    columns(1+4*(i-1)+(1:4)) = index;
end
configs = catalog(columns);
tuned = struct('simpleRule',string(data.simpleRule),'choices',choices);
end
