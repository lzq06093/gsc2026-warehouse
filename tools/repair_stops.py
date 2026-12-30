"""Recover the stop point of a fixed-order archive from its recorded trajectory.

The two fixed controls did not record refusal reasons. Recover the last wrist
pose from the accepted end positions and the final vertical retreat. Check
only the terminal refused move, without dispatching either historical policy.
"""
from itertools import islice
import reference_repair as repair
from audit_pilots import table
from freeze_p1 import require

arm = repair.motion
cell = repair.episode


def final_posture(initial,source,dest,retreat):
    pick = arm.angle(arm.center(source),range(-720,721,90),initial[5])
    require(pick is not None,"Archived pickup orientation")
    offset = 90 if source[3:5]!=dest[3:5] else 0
    yaw = [pick[0]+offset+k*180 for k in range(-4,5)]
    x,y,z = arm.center(dest)
    turn = arm.angle((x,y,z),yaw,pick[1][5])
    require(turn is not None and retreat>0,"Archived drop orientation")
    # The measured segment length is reconstructed from floating-point FK.
    # All approved release heights are integral mm in the original station.
    require(abs(z+retreat-round(z+retreat))<=1e-7,"Nonintegral retreat height")
    q = arm.posture((x,y,round(z+retreat)),turn[0])
    require(q is not None,"Archived retreat posture")
    return q


def terminal(rows,ids,record,remote):
    """Follow recorded destinations. Never search for a different sequence."""
    state = cell.Recall(rows,ids)
    count = 0
    filled = 0
    private = {}
    retreat = {k:length for k,line,length,action in table(record["segments"],4) if line==1 and action==0}
    trace = table(record["trace"],8)
    require(trace[-1][0]==9,"Missing terminal handoff")
    for j,(kind,i,p,x,y,z,angle,_) in enumerate(trace[:-1],1):
        if kind==6:
            state.q = arm.posture(arm.HOME,0)
            continue
        if kind==7:
            state.active = p
            state.deck = {}
            filled = 0
            continue
        require(kind in (1,3,4,5) and p==state.active and j in retreat,"Historical transfer")
        if kind==5:
            if remote:
                state.store[i] = private.pop(i)
            filled += 1
        if kind in (1,4):
            count += 1
        src = (state.deck | state.store)[i]
        a,b,h = state.size[i]
        dest = (x,y,z,b,a,h) if angle==90 else (x,y,z,a,b,h)
        state.q = final_posture(state.q,src,dest,retreat[j])
        state.preview((repair.KINDS[kind-1],i,dest,angle))
        if remote and kind==1:
            private[i] = state.store.pop(i)
    return state,private,count,filled


def refused(state,i,dest):
    src = (state.deck|state.store)[i]
    plan,_ = arm.plan(src,tuple(dest),state.mass[i],list(state.rest(i).values()),state.q)
    require(plan["reason"],"Historical handoff has a feasible next transfer")
    return plan["reason"]


def no_port(state,i,protected=None):
    cause = "buffer"
    for pose,_ in islice(state.store_options(i,protected),8):
        cause = refused(state,i,pose)
        if cause in ("heavy","pick","approach"):
            break
    return cause


def diagnose(rows,original,ids,record,*,remote):
    if not record["manual"]:
        return ("none","none")
    state,private,count,filled = terminal(rows,ids,record,remote)
    if count<len(rows):
        i = len(rows)-count
        require(i in state.deck,"Wrong fixed-order prefix")
        if i in ids:
            px,py,pz = arm.RETURN
            dims = state.deck[i][3:6]
            why = refused(state,i,(px-dims[0]/2,py-dims[1]/2,pz,*dims))
        else:
            why = no_port(state,i)
        return "unload",why
    decks = repair.restack(rows,original,ids) if len(ids)<len(rows) else []
    goal = decks[state.active-1] if decks else []
    if filled==len(goal):
        home,_ = arm.home(state.q,list(state.deck.values())+list(state.store.values()))
        require(not home,"Possible historical home")
        return ("exchange" if state.active<len(decks) else "close"),"home"
    box,pos,_ = goal[filled]
    if remote:
        state.store[box] = private[box]
    else:
        cover = cell.above(state.store,box)
        if cover:
            top = next(k for k in reversed(state.store) if k in cover and not cell.above(state.store,k))
            return "refill",no_port(state,top,box)
    return "refill",refused(state,box,pos)
