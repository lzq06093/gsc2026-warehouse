function passed = executionCycles(count,links)
%EXECUTIONCYCLES Compare graph traversal with independent in-degree elimination.
assert(size(links,2)>=2 && all(links(:,1:2)>=1 & links(:,1:2)<=count & ...
    fix(links(:,1:2))==links(:,1:2),'all'),'rap:ExecutionInput','Invalid dependency endpoint.');
pairs = unique(links(:,1:2),'rows');
a = pairs(:,1);
b = pairs(:,2);
traversal = isdag(digraph(a,b,[],count));
n = accumarray(b,1,[count 1]);
ptr = [0;cumsum(accumarray(a,1,[count 1]))];
ready = zeros(count,1);
tail = nnz(n==0);
ready(1:tail) = find(n==0);
head = 1;
while head<=tail
    i = ready(head);
    head = head+1;
    for k = ptr(i)+1:ptr(i+1)
        j = b(k);
        n(j) = n(j)-1;
        if n(j)==0
            tail = tail+1;
            ready(tail) = j;
        end
    end
end
passed = logical([traversal tail==count]);
end
