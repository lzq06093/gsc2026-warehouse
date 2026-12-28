function output = reduce_weak(inputs,mode)
%REDUCE_WEAK Minimize original observations or replay the exact reduced cases.
assert(ismember(mode,["reduce" "replay"]));
root = fileparts(fileparts(mfilename('fullpath')));
stamp = char(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
output = fullfile(root,'out',sprintf('e6-%s-%s-JST',mode,stamp));
assert(~isfolder(output));
mkdir(output);
fprintf('Output: %s\n',output);
text = strip(splitlines(string(fileread(inputs))));
for line = reshape(text(text~=""),1,[])
    q = jsondecode(line);
    job = string(q.name);
    [s,reason,~,number] = rap.scenarioPanel(job);
    assert(reason=="");
    s = rap.weakFreeze(s,number);
    started = tic;
    if mode=="reduce"
        predicate = @(x) hit(x,number,q);
        [s,path,last,attempts] = rap.weakReduce(s,predicate);
    else
        path = reshape(q.path,1,[]);
        for index = path
            list = rap.weakChildren(s);
            s = list{index};
        end
        last = q.last;
        attempts = q.attempts;
    end
    actual = rap.weakCase(s,number);
    f = struct('name',job,'key',q.key,'path',path,'last',last,'attempts',attempts, ...
        'boxes',s.boxes,'ranks',s.fixed.ranks,'physical',s.fixed.rows,'result',actual,'seconds',toc(started));
    target = fullfile(output,job+".json");
    assert(~isfile(target));
    fid = fopen(target,'wb');
    assert(fid>=0);
    guard = onCleanup(@()fclose(fid));
    fprintf(fid,'%s\n',jsonencode(f));
    clear guard
    fprintf('Reduction %s level=%d boxes=%d attempts=%d took=%.3f\n',job,actual.grade.level, ...
        sum(s.boxes),attempts,toc(started));
end
end

function flag = hit(s,k,q)
x = rap.weakCase(s,k);
flag = x.grade.level==q.level && x.grade.key==string(q.key);
end
