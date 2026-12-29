function counts = recallCounts(ledger)
%RECALLCOUNTS Count unique requests, outcomes and completed actions.
%   Inputs - Recovery ledger and event history.
%   Outputs - Unique request, outcome and completed-action totals.
%   Units - counts.
%   Errors - No named project error is declared here.
log = ledger.events;
kinds = string({log.kind});
actors = string({log.actor});
types = string({log.type});
outcomes = string({log.outcome});
done = types == "TaskCompletion" & outcomes == "done";
returned = done & kinds == "Return";
handed = [ledger.boxes.recallState] == "HandedToHuman";
shipped = ismember([ledger.boxes.state],["Loaded" "Shipped"]);
counts = struct('requested',numel(ledger.requestIds), ...
    'completedBySystem',nnz(returned & actors == "system"), ...
    'completedByHuman',nnz(returned & actors == "human"), ...
    'shippedWithRequest',nnz(handed & shipped),'waitingHuman',nnz(handed & ~shipped), ...
    'bufferMoves',nnz(done & kinds == "Buffer"), ...
    'gateRejections',nnz(types == "SafetyGateRejection"), ...
    'duplicates',nnz(outcomes == "duplicate"), ...
    'newPallets',nnz(done & kinds == "NewPallet"));
end
