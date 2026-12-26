function report = check_film(file,frames,fps,started,timer)
%CHECK_FILM Decode every frame and record actual media properties in JST.
report = struct('renderSeconds',toc(timer),'frames',0,'width',0,'height',0,'fps',0);
reader = VideoReader(file);
report.width = reader.Width;
report.height = reader.Height;
report.fps = reader.FrameRate;
assert(reader.Width==1920 && reader.Height==1080 && abs(reader.FrameRate-fps)<1e-6);
while hasFrame(reader)
    img = readFrame(reader);
    assert(isequal(size(img),[1080 1920 3]) && max(img(:))-min(img(:))>100);
    report.frames = report.frames+1;
end
assert(report.frames==frames,'film:Count','Expected %d frames and read %d.',frames,report.frames);
report.bytes = dir(file).bytes;
report.elapsedSeconds = toc(timer);
report.startedJST = string(started);
report.endedJST = string(datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS'));
fid = fopen(file+".json",'wt','n','UTF-8');
assert(fid>=0);
cleanup = onCleanup(@() fclose(fid));
fprintf(fid,'%s\n',jsonencode(report));
fprintf('%s\n',jsonencode(report));
end
