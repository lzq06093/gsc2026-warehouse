function record = probeS18(name,~)
%PROBES18 Preserve even an adverse observation. A scheduler failure is distinct.
timer = tic;
[s,why,source,i] = rap.scenarioPanel(name);
details = struct('name',name,'source',source,'attempt',i,'valid',why=="",'rejection',why,'outcome',struct());
if details.valid
    details.outcome = rap.weakCase(s,i);
    g = details.outcome.grade;
    fprintf('E6 %s level=%d %s\n',name,g.level,g.key);
else
    fprintf('E6 %s rejected %s\n',name,why);
end
record = struct('name',name,'status',"passed",'diagnostic',"",'details',details,'seconds',toc(timer));
end
