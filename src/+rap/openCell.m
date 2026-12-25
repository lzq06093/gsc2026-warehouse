function c = openCell(station,ledger)
%OPENCELL Begin automatic handling at home with no load or side stock.
if nargin ~= 2 || ~isequal(station,rap.recallStation()) || ...
        ~isempty(rap.validateLedger(ledger)) || ~isempty(ledger.bufferIds) || ...
        any([ledger.boxes.state] == "InTransit")
    error('rap:CellInput','Expected a station and an audited ledger with empty buffers and tool.');
end
c.ledger = ledger;
c.qDeg = station.homeDeg;
c.stored = repmat(struct('boxId',"",'boxMm',zeros(1,6)),1,0);
c.home = repmat(struct('boxId',"",'boxMm',zeros(1,6),'rotationDeg',0),1,0);
c.banned = c.stored;
c.agenda = repmat(struct('kind',"",'boxId',"",'boxMm',zeros(1,6),'rotationDeg',0),1,0);
c.failures = 0;
c.fillOnly = false;
c.added = 0;
c.status = "ready";
end
