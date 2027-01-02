function runs = searchExperiment(order,rank,steps)
%SEARCHEXPERIMENT Alternate method order by rank within each requested cap.
%   Inputs - One prepared order, its shuffled rank and a trial count.
%   Outputs - Four timed walks, ordered by cap and execution order.
%   Units - One-based ranks, seconds, millimetres, expected moves and pallets.
%   Errors - rap:SearchDominance if a returned plan exceeds a reference or cap.
walkOrder = ["M1RS" "B1B2S"];
if mod(rank,2)==0
    walkOrder = fliplr(walkOrder);
end
results = cell(1,4);
for extra = 0:1
    for slot = 1:2
        run = rap.packSearch(order,rank,extra,walkOrder(slot),steps);
        ceiling = run.fallback.erc;
        for answer = run.answers
            chosen = answer.selected;
            assert(chosen.erc<=ceiling+1e-9 && chosen.erc<=run.fallback.erc+1e-9 && ...
                chosen.pallets<=run.bound && abs(rap.planErc(order,chosen.plan)-chosen.erc)<=1e-9, ...
                'rap:SearchDominance','Selected placement failed a bound or cost check.');
            ceiling = chosen.erc;
        end
        results{2*extra+slot} = run;
    end
end
runs = [results{:}];
end
