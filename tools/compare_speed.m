function folder = compare_speed(file,offset,baseline)
%COMPARE_SPEED Compare the archived and current replay against external synthetic runs.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
[ok,where] = fileattrib(baseline);
assert(ok && where.directory,'scene:BenchmarkSource','Missing comparison folder.');
addpath(fullfile(root,'src'),fullfile(root,'tests'),where.Name);
scene_baseline(where.Name);
bank = jsondecode(fileread(file,Encoding="UTF-8"));
assert(isscalar(offset) && ismember(offset,[0 512]) && ...
    numel(bank.cases)==512+16*(offset~=0),'scene:Corpus','Unexpected bank size.');
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"speed-"+string(offset)+"-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
h = fopen(fullfile(folder,'replay.jsonl'),'wt','n','UTF-8');
assert(h>=0);
close = onCleanup(@() fclose(h));
map = rap.warehouseMap("islands");
started = tic;
total = 0;
for k = 1:numel(bank.cases)
    if iscell(bank.cases)
        row = bank.cases{k};
    else
        row = bank.cases(k);
    end
    [in,opts] = twoArmTest.decodeCase(row);
    W = rap.runWarehouse(map,in,opts);
    assert(W.timeS==row.report.endS && W.timeS>0);
    x = rap.seededOrder(1000,2027590000+offset+k);
    clock = unique([W.log.timeS]);
    pivots = [mod(41*x(1:5)+x(6:10),W.timeS+1) clock(1+mod(x(11:14),numel(clock)))];
    times = unique([0 W.timeS pivots-1 pivots pivots+1]);
    times = times(times>=0 & times<=W.timeS);
    before = before59.warehouseScene(W,times);
    after = rap.warehouseScene(W,times);
    a = jsonencode(before);
    b = jsonencode(after);
    assert(isequaln(before,after) && isequal(unicode2native(a,'UTF-8'),unicode2native(b,'UTF-8')), ...
        'scene:BenchmarkMismatch','History %d changed.',offset+k);
    header = struct('index',offset+k,'name',string(row.name),'times',times, ...
        'bytes',numel(unicode2native(a,'UTF-8')),'before',rap.gate4Hash(a),'after',rap.gate4Hash(b));
    fprintf(h,'%s\n',jsonencode(header));
    fprintf(h,'%s\n',b);
    total = total+numel(times);
    if mod(k,50)==0 || k==numel(bank.cases)
        fprintf('Replay %d / %d samples %d elapsed %.3f\n',k,numel(bank.cases),total,toc(started));
    end
end
end
