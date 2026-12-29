classdef FigurePage < handle
    %FIGUREPAGE Use the same page coordinates for MATLAB print and editable SVG.
    %   Inputs - Analysis mode, interval choice and drawing coordinates.
    %   Outputs - Handle holding parallel printed and editable drawings.
    %   Units - page points and pixels.
    %   Errors - Local identifiers include rap:FigureOutput, rap:FigureType.
    properties (Constant)
        ink = "#142C3D"
        muted = "#496071"
        blue = "#006EA8"
        red = "#BD4B12"
        green = "#007961"
        plum = "#7A4B91"
        light = "#EEF4F7"
        lineColor = "#D2DEE5"
        faint = "#F6F9FA"
        white = "#FFFFFF"
        palette = ["#496071" "#006EA8" "#007961" "#BD4B12" "#7A4B91"]
        symbols = ["s" "o" "^" "d" "v"]
        width = 720
        height = 456
    end
    properties
        fig
        ax
        elements
        boxes
        labels
        mode
        interval
    end
    methods
        function p = FigurePage(mode,interval)
            p.mode = string(mode);
            p.interval = string(interval);
            p.fig = figure('Visible','off','MenuBar','none','ToolBar','none','Color','w', ...
                'Units','points','Position',[30 30 p.width p.height], ...
                'PaperUnits','points','PaperSize',[p.width p.height], ...
                'PaperPositionMode','manual','PaperPosition',[0 0 p.width p.height], ...
                'InvertHardcopy','off');
            p.ax = axes(p.fig,'Units','normalized','Position',[0 0 1 1], ...
                'XLim',[0 p.width],'YLim',[0 p.height],'YDir','reverse','Visible','off','NextPlot','add');
            p.elements = [
                "<?xml version=""1.0"" encoding=""UTF-8""?>"
                "<svg xmlns=""http://www.w3.org/2000/svg"" width=""720pt"" height=""456pt"" viewBox=""0 0 720 456"">"
                "<rect width=""720"" height=""456"" fill=""#fff""/>"
                "<g font-family=""Arial, sans-serif"" xml:space=""preserve"">"];
            p.boxes = zeros(0,4);
            p.labels = strings(1,0);
        end

        function delete(p)
            if ~isempty(p.fig) && isgraphics(p.fig)
                close(p.fig);
            end
        end

        function header(p,index,series,title,sub,kind)
            if nargin<6
                kind = "exploratory";
            end
            p.rect(30,16,16,5,p.blue);
            p.t(54,19,compose("%02d",index)+"    /    "+upper(series),9.4,p.blue,true);
            p.t(690,19,upper(p.mode)+"    /    "+kind,9.4,p.muted,true,"right");
            p.t(30,49,title,22,p.ink,true);
            p.t(31,74,sub,10.6,p.muted);
            p.seg([30 690],[91 91],p.lineColor,.85);
        end

        function footer(p,info,detail)
            p.seg([30 690],[407 407],p.lineColor,.8);
            p.t(31,423,info,9,p.muted,true);
            p.t(31,440,detail,8.8,p.muted);
        end

        function t(p,x,y,label,size,color,bold,align)
            if nargin<5
                size = 10;
            end
            if nargin<6
                color = p.ink;
            end
            if nargin<7
                bold = false;
            end
            if nargin<8
                align = "left";
            end
            label = string(label);
            assert(isscalar(label) && ~ismissing(label) && size>=8,'rap:FigureType','Bad text.');
            style = "normal";
            if bold
                style = "bold";
            end
            h = text(p.ax,x,y,label,'Units','data','FontName','Arial','FontSize',size, ...
                'Color',color,'FontWeight',style,'VerticalAlignment','middle', ...
                'HorizontalAlignment',align,'Interpreter','none','Clipping','off');
            slot = find(["left" "center" "right"]==align,1);
            anchor = ["start" "middle" "end"];
            w = h.Extent(3);
            start = x-.5*(slot-1)*w;
            hit = [start y-.5*size start+w y+.5*size];
            if min(hit(1:2))<0 || any(hit(3:4)>[p.width p.height])
                fprintf('Bounds %.2f %.2f %.2f %.2f %s\n',hit,label);
            end
            if ~isempty(p.boxes)
                overlap = min(p.boxes(:,3:4),hit(3:4))-max(p.boxes(:,1:2),hit(1:2));
                found = find(all(overlap>.75,2));
                for j = reshape(found,1,[])
                    fprintf('Overlap at %.1f %.1f [%s] and [%s]\n',x,y,p.labels(j),label);
                end
            end
            p.boxes(end+1,:) = hit;
            p.labels(end+1) = label;
            safe = replace(label,["&" "<" ">"],["&amp;" "&lt;" "&gt;"]);
            p.elements(end+1,1) = string(sprintf( ...
                '<text x="%.3f" y="%.3f" text-anchor="%s" font-size="%g" font-weight="%s" fill="%s">%s</text>', ...
                x,y+.345*size,anchor(slot),size,style,color,safe));
        end

        function seg(p,x,y,c,w,dash)
            if nargin<5
                w = 1;
            end
            if nargin<6
                dash = "-";
            end
            assert(all(isfinite([x(:);y(:)])) && numel(x)==numel(y));
            line(p.ax,x,y,'Color',c,'LineWidth',w,'LineStyle',dash,'Clipping','off');
            spec = "";
            if dash=="--"
                spec = " stroke-dasharray=""5 3""";
            elseif dash==":"
                spec = " stroke-dasharray=""1.5 2.5""";
            end
            coords = strtrim(sprintf('%.3f,%.3f ',[x(:) y(:)].'));
            p.elements(end+1,1) = string(sprintf( ...
                '<polyline points="%s" fill="none" stroke="%s" stroke-width="%g"%s/>',coords,c,w,spec));
        end

        function poly(p,x,y,c)
            patch(p.ax,x,y,'w','EdgeColor','none','FaceColor',c,'Clipping','off');
            xy = strtrim(sprintf('%.3f,%.3f ',[x(:) y(:)].'));
            p.elements(end+1,1) = string(sprintf('<polygon points="%s" fill="%s"/>',xy,c));
        end

        function rect(p,x,y,w,h,c)
            assert(all(isfinite([x y w h])) && w>=0 && h>=0);
            if w==0 || h==0
                return
            end
            patch(p.ax,x+[0 w w 0],y+[0 0 h h],'w','EdgeColor','none','FaceColor',c,'Clipping','off');
            p.elements(end+1,1) = string(sprintf( ...
                '<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s"/>',x,y,w,h,c));
        end

        function mark(p,x,y,c,shape,sz,filled)
            if nargin<6
                sz = 5;
            end
            if nargin<7
                filled = true;
            end
            if isempty(x)
                return
            end
            assert(numel(x)==numel(y) && all(isfinite([x(:);y(:)])));
            face = c;
            if ~filled
                face = p.white;
            end
            line(p.ax,x,y,'LineStyle','none','Marker',shape,'MarkerSize',sz,'LineWidth',.85, ...
                'MarkerEdgeColor',c,'MarkerFaceColor',face,'Clipping','off');
            parts = strings(numel(x),1);
            r = sz/2;
            p.elements(end+1,1) = string(sprintf('<g stroke="%s" stroke-width=".85" fill="%s">',c,face));
            for j = 1:numel(x)
                a = x(j);
                b = y(j);
                if shape=="o"
                    parts(j) = string(sprintf('<circle cx="%.3f" cy="%.3f" r="%.2f"/>',a,b,r));
                elseif shape=="s"
                    parts(j) = string(sprintf('<rect x="%.3f" y="%.3f" width="%g" height="%g"/>',a-r,b-r,sz,sz));
                else
                    if shape=="d"
                        u = [0 1 0 -1];
                        v = [-1 0 1 0];
                    else
                        u = [-1 1 0];
                        v = [.85 .85 -1.15]*(1-2*(shape=="v"));
                    end
                    xy = strtrim(sprintf('%.3f,%.3f ',[a+r*u;b+r*v]));
                    parts(j) = string(sprintf('<polygon points="%s"/>',xy));
                end
            end
            p.elements = [p.elements;parts;"</g>"];
        end

        function key(p,x,y,c,shape,name)
            p.mark(x,y,c,shape,5.4);
            p.t(x+9,y,name,9.2,p.ink,true);
        end

        function saveFiles(p,stem)
            png = stem+".png";
            svg = stem+".svg";
            assert(~isfile(png) && ~isfile(svg),'rap:FigureOutput','Output exists.');
            drawnow
            temporary = string(tempname(fileparts(stem)))+".png";
            print(p.fig,temporary,'-dpng','-r300','-vector');
            discard = onCleanup(@()delete(temporary));
            rap.figureRaster(imread(temporary),png);
            clear discard
            meta = imfinfo(png);
            assert(meta.Width==3000 && meta.Height==1900 && meta.XResolution==11811 && meta.YResolution==11811, ...
                'rap:FigureOutput','Wrong raster size or density.');
            f = fopen(svg,'wb');
            assert(f>=0);
            guard = onCleanup(@()fclose(f));
            fprintf(f,'%s\n',[p.elements;"</g>";"</svg>"]);
        end
    end
end
