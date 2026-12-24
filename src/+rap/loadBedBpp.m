function orders = loadBedBpp(file, expectedBytes)
%LOADBEDBPP Read BED-BPP into preallocated order and box columns.
if ~isfile(file)
    error('rap:DataFile','The input file does not exist.');
end
if nargin > 1
    info = dir(file);
    if ~isscalar(info) || ~isnumeric(expectedBytes) || ~isscalar(expectedBytes) || ...
            ~isreal(expectedBytes) || expectedBytes ~= info.bytes
        error('rap:DataFile','The input byte count differs from the expected size.');
    end
end
try
    text = fileread(file,Encoding="UTF-8");
catch
    error('rap:DataFile','The input file could not be read.');
end
try
    raw = jsondecode(text);
catch
    invalid('-','-','Invalid JSON.');
end
if ~isObject(raw)
    invalid('-','-','Expected an object keyed by order ID.');
end
% Guard against aliases and singleton arrays that can lose their original
% spelling or type during decoding. Only malformed input needs a context scan.
checkTokens(text);
clear text
keys = sort(fieldnames(raw));
n = numel(keys);
orderId = strings(n,1);
destination = strings(n,1);
boxCount = zeros(n,1);
for i = 1:n
    name = keys{i};
    if isempty(regexp(name,'^x[0-9]{8}$','once'))
        invalid(regexprep(name,'^x(?=[0-9])',''),'-','Expected an eight-digit order ID.');
    end
    id = name(2:end);
    orderId(i) = string(id);
    order = raw.(name);
    if ~isObject(order) || ~isfield(order,'properties') || ...
            ~isObject(order.properties) || ~isfield(order.properties,'target') || ...
            ~isText(order.properties.target)
        invalid(id,'-','Missing or invalid target.');
    end
    if ~isfield(order,'item_sequence') || ~isObject(order.item_sequence)
        invalid(id,'-','Expected an item_sequence object.');
    end
    destination(i) = string(order.properties.target);
    boxCount(i) = numel(fieldnames(order.item_sequence));
    if boxCount(i) == 0
        invalid(id,'-','Empty item_sequence.');
    end
end

firstBox = 1+cumsum(boxCount)-boxCount;
m = sum(boxCount);
dimensionsMm = zeros(m,3);
weightKg = zeros(m,1);
article = strings(m,1);
fields = {'sequence','article','length_mm','width_mm','height_mm','weight_kg'};
expectedKeys = cellstr("x" + string((1:max([0; boxCount])).'));
for i = 1:n
    items = raw.(keys{i}).item_sequence;
    names = fieldnames(items);
    for k = 1:boxCount(i)
        key = names{k};
        item = items.(key);
        if ~isObject(item) || ~all(isfield(item,fields))
            invalid(orderId(i),boxKey(key),'Missing box field or invalid record.');
        end
        seq = item.sequence;
        if ~positive(seq) || seq ~= fix(seq) || seq > boxCount(i) || ...
                ~strcmp(key,expectedKeys{seq})
            invalid(orderId(i),boxKey(key),'Expected consecutive keys matching sequence.');
        end
        if ~isText(item.article) || ~positive(item.length_mm) || ...
                ~positive(item.width_mm) || ~positive(item.height_mm) || ~positive(item.weight_kg)
            invalid(orderId(i),boxKey(key),'Invalid article, dimensions or weight.');
        end
        % Distinct object keys and 1 <= seq <= n guarantee a complete permutation.
        row = firstBox(i)+seq-1;
        article(row) = string(item.article);
        dimensionsMm(row,:) = [item.length_mm item.width_mm item.height_mm];
        weightKg(row) = item.weight_kg;
    end
end
[articles,~,index] = unique(article,'sorted');
orders.orderId = orderId;
orders.destination = destination;
orders.boxCount = boxCount;
orders.firstBox = firstBox;
orders.articles = reshape(articles,[],1);
orders.articleIndex = reshape(double(index),[],1);
orders.dimensionsMm = dimensionsMm;
orders.weightKg = weightKg;
end

function ok = positive(value)
ok = isa(value,'double') && isscalar(value) && isreal(value) && isfinite(value) && value > 0;
end

function ok = isObject(value)
ok = isstruct(value) && isscalar(value);
end

function ok = isText(value)
ok = ischar(value) && isrow(value) && ~isempty(strtrim(value));
end

function checkTokens(text)
% A literal "x1" is not the numeric key "1". A one-element JSON array
% is not a scalar measurement, even when both decode to the same double.
badKey = '"(?:x[0-9]+|length_mm|width_mm|height_mm|weight_kg)"\s*:';
array = '"(?:[0-9]+|properties|target|item_sequence|article|sequence|length/mm|width/mm|height/mm|weight/kg)"\s*:\s*\[';
pos = regexp(text,['^\s*\[|' badKey '|' array],'once');
if isempty(pos)
    return
end
prefix = text(1:pos-1);
ids = regexp(prefix,'"([0-9]{8})"\s*:\s*\{','tokens');
boxes = regexp(prefix,'"([0-9]{1,7})"\s*:\s*\{','tokens');
id = "-";
key = "-";
if ~isempty(ids)
    id = string(ids{end}{1});
end
if ~isempty(boxes)
    key = string(boxes{end}{1});
end
alias = regexp(text(pos:end),'^"([x]?[0-9]+)"','tokens','once');
if ~isempty(alias)
    if strlength(alias{1}) >= 8
        id = string(alias{1});
        key = "-";
    else
        key = string(alias{1});
    end
end
invalid(id,key,'Unexpected field spelling or array value.');
end

function value = boxKey(key)
value = regexprep(key,'^x(?=[0-9])','');
end

function invalid(id, key, reason)
error('rap:DataFormat','Order %s, box key %s. %s',id,key,reason);
end
