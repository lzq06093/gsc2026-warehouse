"""Address-independent delay stream for island handling jobs."""
from itertools import islice
import reference_orders as orders


class ServiceDelays:
    def __init__(self, specification, identities):
        if (not isinstance(specification,dict) or set(specification)!={"seed","maxS"} or
                any(type(v) is not int for v in specification.values()) or
                not 1<=specification["seed"]<=4294944442 or not 0<=specification["maxS"]<=2**53-1):
            raise ValueError("rap:WarehouseInput")
        words = orders.words(specification["seed"])
        samples = islice(words,1000,1000+8*len(identities))
        self.schedule = {}
        for i,b in enumerate(identities,1):
            for j,k in enumerate(("Store","Supply","Return","Reject"),1):
                for phase,op in enumerate(("Pick","Drop"),1):
                    seconds = int(next(samples)/4294967088*(specification["maxS"]+1))
                    self.schedule[b,k,op] = (i,j,phase,seconds,len(self.schedule)+1)
        self.waiting = set()
        self.receipts = []

    def overrun(self,fleet,task,op,clock,push):
        category,robot,box,_,_,assigned = task[:6]
        if robot in self.waiting:
            self.waiting.remove(robot)
            fleet.changed = True
            return False
        i,role,phase,extra,number = self.schedule[box,category,op]
        self.receipts.append([i,role,phase,robot,assigned,clock,extra,number])
        if extra:
            self.waiting.add(robot)
            fleet.changed = True
            task[5+phase] = clock+extra
            if phase==1:
                task[7] = None
            push(clock+extra,op,box)
        return bool(extra)
