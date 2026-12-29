"""Preserve both pre-refactor replay checks and the complete released sources."""
from hashlib import sha256


DIGESTS = {
    "src/+rap/auditWarehouse.m": "a887bf7a15a8bc4facc24da031428514d05460fd0ae1347fec4d9010db859079",
    "src/+rap/auditTwoArms.m": "1e935fd0f30208db8b4216aeb449b8df9230b371613bd7cadb17456bf6c23ff5",
}


def previous(path, raw):
    """Reverse only the two exact extractions. Callers check the older digest."""
    if path not in DIGESTS or sha256(raw).hexdigest() != DIGESTS[path]:
        raise ValueError("Changed release replay source")
    lines = raw.decode("ascii").splitlines()

    def part(first, last, indent=0):
        # Inclusive, one-based locations in the authenticated release file.
        block = lines[first-1:last]
        if indent < 0 and any(x and not x.startswith(" "*(-indent)) for x in block):
            raise ValueError("Unexpected indentation")
        return "".join((" "*indent + x[max(0, -indent):] if x else "")+"\n" for x in block)

    # Remove the four new help lines, then put each extracted block back.
    header = part(1, 2)
    if path.endswith("auditTwoArms.m"):
        text = (header + part(7, 213) + part(222, 332, 8) + part(215, 218) + part(335, 672))
        return text.replace("deckIndex", "d").replace("isscalar(lost)", "numel(lost)==1").encode("ascii")

    collect = """boxes = struct([]);
owner = [];
times = [];
for m = 1:n
    group = reshape(orders(m).boxes,1,[]);
    boxes = [boxes group];
    owner = [owner repmat(m,1,numel(group))];
    times = [times double(inbound(m).arrivalS)];
end
"""
    initial = (header + part(7, 22) + collect + part(28, 41).replace("carton", "i")
               + part(289, 307).replace("for m = 1:numel(orders)", "for m = 1:n")
               + part(43, 43) + part(311, 323))
    events = (part(45, 107) + part(132, 181, 8) + part(186, 216) + part(222, 260).replace("rankIndex", "m")
              + part(113, 121) + part(265, 284, -4) + part(123, 129).replace("deck", "p"))
    return (initial + events + part(286, 287) + part(326, 330)).encode("ascii")
