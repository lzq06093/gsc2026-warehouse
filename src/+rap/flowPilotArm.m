function reply = flowPilotArm(boxes,wanted)
%FLOWPILOTARM Audit the actual UR20 steps once and keep them in the receipt.
[reply,proof] = rap.warehouseArm(boxes,wanted);
reply.proof = proof;
end
