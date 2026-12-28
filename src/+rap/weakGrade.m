function g = weakGrade(a,b,s)
%WEAKGRADE Evidence only. Within each severity the first check has priority.
g = struct('level',0,'test',"",'place',"",'incidents',"",'key',"",'side',"", ...
    'finishS',a.finishS,'baseS',b.finishS,'quietS',a.quietS,'held',a.held,'allowed',a.allowed, ...
    'triple',b.finishS>0 && a.finishS>=3*b.finishS);
% The reference must also be safe before its duration is usable.
for level = 4:-1:2
    for sample = 1:2
        q = a;
        if sample==2
            q = b;
        end
        if q.rank==level
            g = emit(g,level,q.test,q.place,s,q.atS,sample);
            return
        end
    end
end
if a.quietS>=1800
    g = emit(g,1,"quiet1800",a.waitPlace,s,a.startS+1800,1);
elseif b.finishS>0 && a.finishS>=2*b.finishS
    g = emit(g,1,"double",a.endPlace,s,a.finishS,1);
end
end

function g = emit(g,level,test,place,s,at,which)
g.level = level;
g.test = test;
g.place = place;
g.side = "challenge";
g.incidents = rap.weakFamilies(s,at);
if which==2
    g.side = "reference";
    g.incidents = "reference";
end
g.key = test+"|"+place+"|"+g.incidents;
end
