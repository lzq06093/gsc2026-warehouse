function count = figureRaster(rgb,output)
%FIGURERASTER Keep the printed resolution and encode the chart as a palette PNG.
%   Inputs - RGB pixel matrix and destination path.
%   Outputs - Palette size and a lossless indexed file for the reduced palette.
%   Units - pixels and colour counts.
%   Errors - Local identifiers include rap:FigureOutput.
% Preserve source colors exactly where possible. Quantize only the color table.
assert(isa(rgb,'uint8') && size(rgb,3)==3 && ~isfile(output),'rap:FigureOutput','Bad raster target.');
[h,w,~] = size(rgb);
color = bitor(bitshift(uint32(rgb(:,:,1)),16),bitor(bitshift(uint32(rgb(:,:,2)),8),uint32(rgb(:,:,3))));
[c,~,ids] = unique(color(:));
pixels = reshape(uint32(ids),h,w);
weights = accumarray(ids,1);
shades = double([bitshift(c,-16) bitand(bitshift(c,-8),255) bitand(c,255)]);
[~,which] = max(weights);
cost = inf(size(weights));
idx = zeros(size(weights),'uint8');
book = zeros(256,3,'uint8');
for count = 1:min(256,size(shades,1))
    book(count,:) = uint8(shades(which,:));
    distance = sum((shades-shades(which,:)).^2,2);
    better = distance<cost;
    idx(better) = count-1;
    cost(better) = distance(better);
    [~,which] = max(cost.*weights.^.35);
end
% The largest table is preferred. The earlier representatives remain nested.
for target = min(count,[256 160 112 80 56 40 28 20 16])
    if target<count
        cost(:) = Inf;
        for k = 1:target
            d = sum((shades-double(book(k,:))).^2,2);
            better = d<cost;
            idx(better) = k-1;
            cost(better) = d(better);
        end
    end
    indexed = idx(pixels);
    ordered = [zeros(1,h,'uint8');indexed.'];
    compressed = deflate(ordered(:));
    payload = [uint8([137 80 78 71 13 10 26 10]) ...
        chunk('IHDR',[be(w) be(h) uint8([8 3 0 0 0])]) ...
        chunk('PLTE',reshape(book(1:target,:).',1,[])) ...
        chunk('pHYs',[be(11811) be(11811) uint8(1)]) ...
        chunk('IDAT',compressed) chunk('IEND',uint8([]))];
    if numel(payload)<=131072
        file = fopen(output,'wb');
        assert(file>=0);
        guard = onCleanup(@()fclose(file));
        assert(fwrite(file,payload,'uint8')==numel(payload));
        fprintf('Raster %d bytes, %d colors, RMS %.4g levels\n',numel(payload),target, ...
            sqrt(sum(cost.*weights)/(3*sum(weights))));
        count = target;
        return
    end
end
error('rap:FigureOutput','Cannot fit a legible indexed PNG in the release limit.');
end

function seq = be(value)
seq = uint8(bitand(bitshift(uint32(value),-[24 16 8 0]),255));
end

function packet = chunk(code,values)
raw = [uint8(code) values];
crc = java.util.zip.CRC32();
crc.update(typecast(raw,'int8'));
packet = [be(numel(values)) raw be(crc.getValue())];
end

function values = deflate(pixels)
buffer = java.io.ByteArrayOutputStream();
compressor = java.util.zip.Deflater(9);
guard = onCleanup(@()javaMethod('end',compressor));
writer = java.util.zip.DeflaterOutputStream(buffer,compressor);
writer.write(typecast(pixels,'int8'));
writer.close();
values = reshape(typecast(buffer.toByteArray(),'uint8'),1,[]);
end
