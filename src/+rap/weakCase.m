function result = weakCase(s,i)
%WEAKCASE Execute the exception-free reference and its one scheduled challenge.
baseline = rap.weakRun(s,i,true);
challenge = rap.weakRun(s,i,false);
g = rap.weakGrade(challenge.metrics,baseline.metrics,s);
result = struct('baseline',baseline,'challenge',challenge,'grade',g);
end
