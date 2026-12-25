function rows = flowDeck(W,p)
%FLOWDECK Current plan in global box indices, in placement order.
ids = W.sequence{p}(:);
rows = [ids W.xyz(ids,:) reshape(W.rotation(ids),[],1)];
end
