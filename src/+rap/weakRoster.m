function names = weakRoster()
%WEAKROSTER One slot per source in each of sixty rounds. Invalid slots remain.
sources = ["random" "rule" "ai"];
names = reshape(sources.'+compose("%02d",1:60),1,[]);
end
