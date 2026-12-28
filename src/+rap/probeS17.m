function record = probeS17(name,folder)
%PROBES17 Run both execution hosts. Preserve sampled clearance evidence in each job.
started = tic;
record = struct('name',name,'status',"failed",'diagnostic',"",'details',struct());
try
    root = fileparts(fileparts(fileparts(folder)));
    [W,ordinal] = rap.warehouseInput(name,fullfile(root,'warehouse-input'));
    G = rap.executionOrder(W);
    d = struct('name',name,'segments',size(G.rows,1),'links',size(G.edges,1), ...
        'nodeSha',rap.executionHash(G.rows),'edgeSha',rap.executionHash(G.edges), ...
        'eventSha',rap.gate4Hash(join(G.source.events,newline)+newline), ...
        'proof',G.check,'label',"synthetic",'seed',G.timing.seed+ordinal);
    if ordinal>4
        d.label = "archived S9";
    end
    store = fullfile(folder,'samples');
    plant = fullfile(folder,'plant');
    if ~isfolder(store)
        mkdir(store);
    end
    if ~isfolder(plant)
        mkdir(plant);
    end
    imageFile = "";
    if ordinal==1
        imageFile = fullfile(plant,'warehouse_flow.png');
    end
    for j = 1:2
        z = rap.executionProgram(G,ordinal,j==2);
        timer = tic;
        [A,diagram] = rap.simWarehouse(z,plant,imageFile);
        simS = toc(timer);
        imageFile = "";
        [B,loopS] = rap.warehouseLoop(z);
        err = rap.compareWarehouseTrace(A,B,z.timing);
        clear B
        [result,close,~,pose] = rap.auditWarehouseRun(G,z,A);
        clear A
        result.simS = simS;
        result.loopS = loopS;
        result.slow = z.slow;
        result.errorM = err;
        result.discreteMatch = true;
        result.poseSha = saveTrace(store,pose);
        result.close = close;
        d.variants(j) = result;
        clear pose
        fprintf('E7 %s slow=%d rows=%d gap_mm=%.8f below_100=%d error_m=%.4g\n', ...
            name,z.slow,result.samples,result.closest(4),result.under100,err);
    end
    d.diagram = diagram;
    d.matched = d.variants(1).whereSha==d.variants(2).whereSha && ...
        isequal(d.variants(1).armActions,d.variants(2).armActions);
    assert(d.matched,'rap:ExecutionCustody','Different terminal sets under perturbation.');
    record.details = d;
    record.status = "passed";
catch ex
    record.diagnostic = "Execution replay failed ("+string(ex.identifier)+").";
    fprintf(2,'%s\n',getReport(ex,'extended','hyperlinks','off'));
end
record.seconds = toc(started);
end

function h = saveTrace(folder,pose)
% Little-endian float64, consecutive rows of seven x/y/yaw triples.
[~,~,endian] = computer;
if endian~='L'
    pose = swapbytes(pose);
end
bytes = typecast(reshape(pose.',[],1),'int8');
engine = java.security.MessageDigest.getInstance('SHA-256');
digest = typecast(engine.digest(bytes),'uint8');
h = string(lower(reshape(dec2hex(digest,2).',1,[])));
file = fullfile(folder,h+".bin");
if ~isfile(file)
    fid = fopen(file,'wb');
    assert(fid>=0,'rap:WarehouseSignal','Cannot save the positional trace.');
    guard = onCleanup(@()fclose(fid));
    assert(fwrite(fid,bytes,'int8')==numel(bytes),'rap:WarehouseSignal','Truncated trace.');
    clear guard
end
fid = fopen(file,'rb');
assert(fid>=0,'rap:WarehouseSignal','Cannot reopen the positional trace.');
guard = onCleanup(@()fclose(fid));
assert(isequal(fread(fid,Inf,'*int8'),bytes),'rap:WarehouseSignal','Stored trace mismatch.');
end
