function W = returnContext(W,enter)
%RETURNCONTEXT Share physical extraction work while keeping recalls separate.
if enter
    W.requests = W.edit.work;
    W.request = W.edit.byBox;
else
    W.edit.work = W.requests;
    W.edit.byBox = W.request;
    W.requests = W.edit.work(W.edit.public);
    W.request(:) = 0;
    if ~isempty(W.requests)
        [~,ids] = ismember([W.requests.boxId],W.ids);
        W.request(ids) = 1:numel(ids);
    end
end
end
