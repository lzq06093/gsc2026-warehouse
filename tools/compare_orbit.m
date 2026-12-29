function folder = compare_orbit(file,offset)
%COMPARE_ORBIT Check fractional vehicle poses from external synthetic histories.
root = fileparts(fileparts(mfilename('fullpath')));
old = path;
restore = onCleanup(@() path(old));
addpath(fullfile(root,'src'),fullfile(root,'tests'));
corpus = jsondecode(fileread(file,Encoding="UTF-8"));
assert(isscalar(offset) && ismember(offset,[0 512]) && ...
    numel(corpus.cases)==512+16*(offset~=0),'film:OrbitCases','Unexpected trial bank.');
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"orbit-cases-"+string(offset)+"-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder));
mkdir(folder);
fprintf('Output: %s\n',folder);
h = fopen(fullfile(folder,'fleet.jsonl'),'wt','n','UTF-8');
assert(h>=0);
close = onCleanup(@() fclose(h));
m = rap.warehouseMap("islands");
timer = tic;
for k = 1:numel(corpus.cases)
    if iscell(corpus.cases)
        row = corpus.cases{k};
    else
        row = corpus.cases(k);
    end
    [in,opts] = twoArmTest.decodeCase(row);
    W = rap.runWarehouse(m,in,opts);
    assert(W.timeS==row.report.endS && W.timeS>0);
    perm = rap.seededOrder(1000,2027580000+k+offset);
    tick = mod(31*perm(1)+perm(2),W.timeS);
    s = rap.warehouseScene(W,tick+(0:1));
    samples = zeros(size(s(1).robots,1)*5,4);
    for part = 0:4
        samples(1+part:5:end,:) = rap.orbitFleet(m,s(1),s(2),part/5);
    end
    proof = struct('index',k+offset,'name',string(row.name),'tick',tick,'positions',samples);
    fprintf(h,'%s\n',jsonencode(proof));
    if mod(k,50)==0 || k==numel(corpus.cases)
        fprintf('Fleet %d / %d elapsed %.3f\n',k,numel(corpus.cases),toc(timer));
    end
end
end
