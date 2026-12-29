function [seconds,chapter] = demoClock(scene,frame)
%DEMOCLOCK Map a zero-based 30 fps frame to the synthetic B20 event clock.
%   Inputs - Shot name and zero-based frame vector.
%   Outputs - Model times and one-based chapter numbers.
%   Units - 30 fps and model seconds.
%   Errors - Local identifiers include demo:Clock.
assert(isstring(scene) && isscalar(scene) && ismember(scene,["overview","aisle","cart"]), ...
    'demo:Clock','Unknown shot.');
switch scene
    case "overview"
        cut = [0 12 21 26 32 34 36 41 47 52 57 65 73 78 83 88 93 96 99 101 103 105 109 112 113 115 119];
        time = [0 70 129 160 200 208 212 242 272 306 332 392 459 512 572 632 732 812 932 1200 1260 1320 1500 1800 3000 3060 3600];
    case "aisle"
        cut = [0 2 5 10 12 14 17 19 22 23];
        time = [60 69 99 118 129 148 178 183 213 231];
    case "cart"
        cut = [0 2 4 6 8 10 12 15 17 22 23];
        time = [130 140 160 180 200 212 224 242 272 306 332];
end
assert(isa(frame,'double') && isreal(frame) && isvector(frame) && ~isempty(frame) && ...
    all(frame>=0 & frame<30*(cut(end)+1) & frame==fix(frame)),'demo:Clock','Frame outside this shot.');
% Keep both cut selection and the time numerator integral. Converting a
% frame to floating seconds first can select the tick just before a handoff.
starts = 30*cut;
at = min(frame(:).',starts(end));
chapter = sum(at>=starts.',1);
k = min(chapter,numel(starts)-1);
width = starts(k+1)-starts(k);
numerator = time(k).*width + (at-starts(k)).*(time(k+1)-time(k));
seconds = reshape(numerator./width,size(frame));
chapter = reshape(chapter,size(frame));
end
