function imageFile = ci_display()
%CI_DISPLAY Check the same Simulink diagram export used by the first S17 case.
%   Inputs - None. On a hosted runner the virtual screen must already be set.
%   Outputs - A fresh PNG path in a separate folder under out.
%   Units - Pixels at 115 dots per inch.
%   Errors - test:DisplayContext, test:DisplayModel or test:DisplayImage.
if strcmp(getenv('GITHUB_ACTIONS'),'true')
    assert(strcmp(getenv('DISPLAY'),':99'),'test:DisplayContext','Expected display :99.');
end
root = fileparts(fileparts(mfilename('fullpath')));
stamp = datetime('now','TimeZone','Asia/Tokyo','Format','yyyyMMdd-HHmmss-SSS');
folder = fullfile(root,'out',"display-"+string(stamp)+"-JST");
assert(~isfolder(folder) && ~isfile(folder),'test:DisplayImage','Expected a new output folder.');
mkdir(folder);
fprintf('Output: %s\n',folder);
imageFile = fullfile(folder,'diagram.png');
name = 'warehouse_display_check';
assert(~bdIsLoaded(name),'test:DisplayModel','Model name already in use.');
new_system(name);
cleanup = onCleanup(@() close_system(name,0));
add_block('built-in/Constant',[name '/Input'],'Position',[30 30 80 70]);
add_block('built-in/Gain',[name '/Scale'],'Gain','2','Position',[205 110 275 160]);
add_block('built-in/Terminator',[name '/Output'],'Position',[420 220 450 250]);
add_line(name,'Input/1','Scale/1','autorouting','on');
add_line(name,'Scale/1','Output/1','autorouting','on');
print(['-s' name],'-dpng','-r115',char(imageFile));
assert(isfile(imageFile),'test:DisplayImage','Diagram export missing.');
info = imfinfo(imageFile);
assert(strcmpi(info.Format,'png') && info.Width>=160 && info.Height>=80 && ...
    info.Width<=8192 && info.Height<=8192,'test:DisplayImage','Unexpected diagram format or size.');
[pixels,map] = imread(imageFile);
if ~isempty(map)
    pixels = ind2rgb(pixels,map);
end
assert(any(pixels~=pixels(1,1,:),'all'),'test:DisplayImage','Diagram is blank.');
fprintf('Simulink diagram export passed: %d x %d pixels.\n',info.Width,info.Height);
end
